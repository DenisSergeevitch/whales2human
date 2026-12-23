"""POST HOC, after independent review: separate recount of overlap_all.py (all 300 deployment pairs).

Usage:
    python3 -I experiments/kw_dtag/recount_all.py DATA_DIR

Written apart from overlap_all.py, with pandas and a cross join instead of nested loops.
Inputs: DATA_DIR/13308835/foraging_data.csv (S1850K), the 49 header fragments in
DATA_DIR/heads/ (S-KW-DTAG, fetched by overlap_all.py) and the Zenodo file lists of
records 13333019 and 13328931 (read over HTTP, names only).

Checks, in order:
  1. every deployment in the table has .dtg files and vice versa; the first and last
     file of each deployment (by name) have a local header fragment;
  2. every header: 'DTAG 2.0', tag byte equals the table's tagID, the year equals the
     file-name year, seconds of day < 86,400, month and day form a valid date;
  3. the pair counts: 300 pairs, how many share a tag, how many are different-tag
     pairs within one population;
  4. overlap of [first-file start, last-file start + D], D = the longest mean span per
     file (as in overlap_all.py), under the same three clock readings;
  5. for different-tag pairs within one population: the gap between the two intervals
     and the relative clock shift that would be needed for 10 min of overlap.
"""
import json
import struct
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

RECORDS = ("13333019", "13328931")
TEN = pd.Timedelta(minutes=10)


def read_header(path):
    raw = path.read_bytes()[:16]
    magic, tag, year, month, day, sod = struct.unpack(">8sBHBB3s", raw)
    sod = int.from_bytes(sod, "big")
    return magic, tag, year, month, day, sod


def listing():
    names = {}
    for rec in RECORDS:
        with urllib.request.urlopen(f"https://zenodo.org/api/records/{rec}") as resp:
            for f in json.load(resp)["files"]:
                if f["key"].endswith(".dtg"):
                    names.setdefault(f["key"][:9], []).append(f["key"])
    return {k: sorted(v) for k, v in names.items()}


def main(data):
    data = Path(data)
    table = pd.read_csv(data / "13308835" / "foraging_data.csv")
    deps = table.groupby("deployment").agg(tag=("tagID", "first"), pop=("population", "first"))
    files = listing()
    print("1. deployments in table", len(deps), "with audio", len(files),
          "table only", sorted(set(deps.index) - set(files)),
          "audio only", sorted(set(files) - set(deps.index)))

    rows, checked, problems = [], 0, []
    for dep, names in files.items():
        times = []
        for name in sorted({names[0], names[-1]}):
            magic, tag, year, month, day, sod = read_header(data / "heads" / f"{name}.head")
            checked += 1
            if magic != b"DTAG 2.0":
                problems.append((name, "magic"))
            if tag != deps.loc[dep, "tag"]:
                problems.append((name, "tag", tag))
            if year != 2000 + int(dep[2:4]):
                problems.append((name, "year", year))
            if not sod < 86400:
                problems.append((name, "seconds of day", sod))
            times.append(datetime(year, month, day) + timedelta(seconds=sod))
        name_day = datetime(2000 + int(dep[2:4]), 1, 1) + timedelta(days=int(dep[5:8]) - 1)
        rows.append({"dep": dep, "tag": deps.loc[dep, "tag"], "pop": deps.loc[dep, "pop"],
                     "n": len(names), "first": times[0], "last": times[-1],
                     "day_off": times[0].date() != name_day.date()})
    print("2. headers checked", checked, "problems", problems)
    d = pd.DataFrame(rows)
    assert (d["last"] >= d["first"]).all()
    multi = d[d.n > 1]
    D = ((multi["last"] - multi["first"]) / (multi.n - 1)).max()
    print("   D =", D, "; headers one day after the file-name day:", sorted(d.loc[d.day_off, "dep"]))

    pairs = d.merge(d, how="cross", suffixes=("_a", "_b"))
    pairs = pairs[pairs.dep_a < pairs.dep_b]
    diff = pairs[pairs.tag_a != pairs.tag_b]
    same_pop = diff[diff.pop_a == diff.pop_b]
    print("3. pairs", len(pairs), "same tag", int((pairs.tag_a == pairs.tag_b).sum()),
          "different tags", len(diff), "of which one population", len(same_pop))

    one_day = pd.Timedelta(days=1)
    readings = {
        "as read": lambda r: 0,
        "headers off the file-name day moved back 24 h": lambda r: one_day if r else 0,
        "only tag 244 in 2010 moved back 24 h": None,
    }
    print("4. overlap, interval = first-file start .. last-file start + D;")
    print("5. one population, different tags: gap and the relative clock shift needed for 10 min")
    for label, rule in readings.items():
        x = diff.copy()
        for s in ("a", "b"):
            if rule is None:
                hit = (x[f"tag_{s}"] == 244) & x[f"dep_{s}"].str.startswith("oo10")
                shift = hit.map({True: one_day, False: pd.Timedelta(0)})
            else:
                shift = x[f"day_off_{s}"].map(lambda r: pd.Timedelta(rule(r)))
            x[f"start_{s}"] = x[f"first_{s}"] - shift
            x[f"end_{s}"] = x[f"last_{s}"] - shift + D
        x["overlap"] = x[["end_a", "end_b"]].min(axis=1) - x[["start_a", "start_b"]].max(axis=1)
        hits = x[x.overlap > pd.Timedelta(0)]
        same = hits[(hits.pop_a == hits.pop_b) & (hits.overlap >= TEN)]
        print(f"   [{label}] 4: overlapping different-tag pairs {len(hits)}, "
              f"one population with >= 10 min {len(same)}")
        for _, h in hits.iterrows():
            print(f"     {h.dep_a} {h.dep_b} {h.pop_a} {h.pop_b} "
                  f"{h.overlap.total_seconds() / 60:.0f} min")
        if rule is None:
            continue
        sp = x[x.pop_a == x.pop_b].copy()
        sp["gap"] = -sp.overlap
        sp = sp.sort_values("gap")
        first = sp.iloc[0]
        need = first.gap + TEN
        print(f"   [{label}] 5: {len(sp)} pairs, smallest gap "
              f"{first.gap.total_seconds() / 3600:.1f} h ({first.dep_a} with {first.dep_b}), "
              f"shift needed {need.total_seconds() / 3600:.1f} h")
        for hours in (7, 8, 24):
            n = int((sp.gap + TEN <= pd.Timedelta(hours=hours)).sum())
            print(f"     pairs a shift of up to {hours} h could bring to >= 10 min: {n}")
        for _, r in sp[sp.gap + TEN <= one_day].iterrows():
            print(f"       {r.dep_a} {r.dep_b} {r.pop_a} gap {r.gap.total_seconds() / 3600:.1f} h")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
