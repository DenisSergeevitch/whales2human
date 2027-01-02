"""Killer-whale DTag records (Tennessen et al. 2024; SOURCES.md S1850K for the table, S-KW-DTAG for the audio headers): loader, sanity check and pair audit.

Usage:
    python3 -I experiments/kw_dtag/check.py DATA_DIR

DATA_DIR must hold 13308835/foraging_data.csv (fetch.py) and heads/<file>.head
for the .dtg files listed in PAIR_FILES (heads.py). Prints:

B. sanity check against the paper's published counts (25 tags; deep >=75 m
   dives with NLmax >= 110 dB: 6 dives by 4 whales, all but one failed capture);
A. every same-day deployment pair with tag numbers, population and the clock
   time read from the first and last .dtg header of each deployment.

The .dtg header layout is inferred, not documented by the data stewards:
bytes 0-7 'DTAG 2.0', byte 8 tag number, bytes 9-10 year (big-endian),
byte 11 month, byte 12 day, bytes 13-15 seconds of day (big-endian).
The script checks the tag byte against the table's tagID and reports the
header date beside the Julian day in the file name.
"""
import csv
import datetime as dt
import os
import sys
from collections import defaultdict

# first and last audio file of each deployment that shares its day with another
PAIR_FILES = {
    "oo09_237c": ("oo09_237c011.dtg", "oo09_237c012.dtg"),
    "oo09_237d": ("oo09_237d012.dtg", "oo09_237d021.dtg"),
    "oo10_261a": ("oo10_261a011.dtg", "oo10_261a022.dtg"),
    "oo10_261m": ("oo10_261m01.dtg", "oo10_261m06.dtg"),
    "oo10_265a": ("oo10_265a011.dtg", "oo10_265a022.dtg"),
    "oo10_265m": ("oo10_265m01.dtg", "oo10_265m14.dtg"),
    "oo11_224a": ("oo11_224a011.dtg", "oo11_224a031.dtg"),
    "oo11_224b": ("oo11_224b031.dtg", "oo11_224b033.dtg"),
    "oo11_244a": ("oo11_244a011.dtg", "oo11_244a022.dtg"),
    "oo11_244b": ("oo11_244b022.dtg", "oo11_244b024.dtg"),
    "oo11_248a": ("oo11_248a011.dtg", "oo11_248a011.dtg"),
    "oo11_248b": ("oo11_248b011.dtg", "oo11_248b023.dtg"),
}


def load_dives(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def load_prh(path):
    """Calibrated 50 Hz movement (Tennessen et al. 13308835): depth p, pitch, roll, head, Aw, Mw, TT."""
    from scipy.io import loadmat  # imported here so the audit runs without scipy
    m = loadmat(path)
    return {k: m[k] for k in ("fs", "p", "pitch", "roll", "head", "Aw", "Mw", "TT") if k in m}


def header(path):
    with open(path, "rb") as fh:
        b = fh.read(16)
    if b[:8] != b"DTAG 2.0":
        raise ValueError(f"{path}: not a DTAG 2.0 header")
    year = int.from_bytes(b[9:11], "big")
    sod = int.from_bytes(b[13:16], "big")
    t = dt.datetime(year, b[11], b[12]) + dt.timedelta(seconds=sod)
    return b[8], t


def name_date(dep):
    year, jday = 2000 + int(dep[2:4]), int(dep[5:8])
    return dt.date(year, 1, 1) + dt.timedelta(days=jday - 1)


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    data = argv[1]
    rows = load_dives(os.path.join(data, "13308835", "foraging_data.csv"))
    meta = {}
    for r in rows:
        meta.setdefault(r["deployment"], (r["tagID"], r["population"], r["sex"]))

    print("B. sanity check")
    print("  dive rows", len(rows), "deployments", len(meta),
          "NRKW", sum(v[1] == "NRKW" for v in meta.values()),
          "SRKW", sum(v[1] == "SRKW" for v in meta.values()))
    deep = [r for r in rows if float(r["maxdep"]) >= 75 and float(r["NLmax"]) >= 110]
    print("  maxdep>=75 & NLmax>=110: dives", len(deep),
          "whales", len({r["deployment"] for r in deep}),
          "kindet==0", sum(r["kindet"] == "0" for r in deep))
    deep_sc = [r for r in deep if r["sc"] == "1"]
    print("  same, with slow clicks (sc==1, the paper's 'foraging attempt'): dives", len(deep_sc),
          "whales", len({r["deployment"] for r in deep_sc}),
          "kindet==0", sum(r["kindet"] == "0" for r in deep_sc))
    for r in deep:
        print("   ", r["deployment"], r["divenum"], "maxdep", round(float(r["maxdep"]), 1),
              "NLmax", round(float(r["NLmax"]), 1), "sc", r["sc"], "kindet", r["kindet"])

    for dep in ("oo11_224b", "oo11_248a"):
        path = os.path.join(data, "13308835", dep + "prh50.mat")
        if os.path.exists(path):
            prh = load_prh(path)
            fs = float(prh["fs"].ravel()[0])
            print(f"  prh {dep}: {len(prh['p']) / fs / 3600:.2f} h at {fs:.0f} Hz, "
                  f"max depth {prh['p'].max():.1f} m, TT dives {len(prh['TT'])}, "
                  f"table dives {sum(r['deployment'] == dep for r in rows)}")

    print("A. same-day deployment pairs")
    by_day = defaultdict(list)
    for dep in meta:
        by_day[dep[:8]].append(dep)
    usable = 0
    for day, deps in sorted(by_day.items()):
        if len(deps) < 2:
            continue
        deps.sort()
        info = {}
        for dep in deps:
            tag, pop, sex = meta[dep]
            first, last = PAIR_FILES[dep]
            htag1, t1 = header(os.path.join(data, "heads", first + ".head"))
            htag2, t2 = header(os.path.join(data, "heads", last + ".head"))
            assert htag1 == htag2 == int(tag), (dep, htag1, htag2, tag)
            info[dep] = (tag, pop, t1, t2)
            print(f"  {dep} tag {tag} {pop} {sex} name-date {name_date(dep)} "
                  f"first-file {t1:%Y-%m-%d %H:%M:%S} last-file {t2:%Y-%m-%d %H:%M:%S}")
        a, b = deps[0], deps[1]
        same_tag = info[a][0] == info[b][0]
        same_pop = info[a][1] == info[b][1]
        if same_tag:
            gap = (info[b][2] - info[a][3]).total_seconds() / 60
            verdict = (f"same tag -> sequential; {b} first file starts {gap:.0f} min after "
                       f"{a} last file starts")
        elif not same_pop:
            verdict = "different tags but different populations -> not one group"
        else:
            verdict = "CANDIDATE: different tags, one population"
            usable += 1
        print("   ->", day, verdict)
    print("usable listener pairs (rules 1 and 3):", usable)


if __name__ == "__main__":
    main(sys.argv)
