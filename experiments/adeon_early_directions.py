"""Usage: python3 -s -E experiments/adeon_early_directions.py WORK_DIR [--choose | --run | --report | --rule]

Do ADEON's recordings of November 2017 to November 2018 at Blake Escarpment give directions? They hold four separate 8 kHz
files per start time instead of one four-channel 16 kHz file. This looks at single clicks only and does not search
that sound for codas. Files and the first block of report() were fixed before any of it was opened. The second block
("post hoc") and --rule were added after the first had failed on the files with a known answer too.

Same detector and geometry check as T-1152 (adeon-onsets/acoustic.py, calibration.py), after doubling the sample rate.
The same is done to development files of 2018 and 2019 thinned to 8 kHz, where the 16 kHz answer is known.
"""

import csv
import io
import json
import re
import sys
import urllib.parse
import zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "adeon-onsets")]
import acoustic  # noqa: E402
import adeon_codas as main  # noqa: E402
import calibration  # noqa: E402

ROOTS = {1: [f"adeon/audio/ble/adeon_ble_amar501.{c}/audio/" for c in ("1", "2tr", "3", "4")],
         2: [f"adeon/audio/ble/adeon_ble_amar508.{c}/audio/" for c in "1234"]}  # fmt: skip
FILES = Path(__file__).with_name("adeon-early-files.csv")  # every file opened
SEED, EACH, KNOWN = 20261223, 3, 12  # start times per encounter; development files with a known answer
LAST = date(2018, 11, 8)  # a week before the first marked date of #1524 and #1545, 15 November 2018
US = 1e6 / acoustic.FS  # microseconds per sample at 16 kHz


def listing(prefix):
    token, out = "", {}
    while token is not None:
        q = {"prefix": prefix, "fields": "items(name,size,md5Hash),nextPageToken", "pageToken": token}
        page = json.loads(main.get(main.API + urllib.parse.urlencode(q)))
        for x in page.get("items", []):
            if x["name"].endswith(".flac"):
                start = datetime.strptime(x["name"].split(".")[-2], "%Y%m%dT%H%M%SZ")
                out[start] = (x["name"], int(x["size"]), x["md5Hash"])
        token = page.get("nextPageToken")
    return out


def choose():
    """One encounter from the first and one from the second half of each deployment, drawn among those in which an
    analyst confirmed sperm whales, and three start times in the confirmed hours of each."""
    rng, rows = np.random.default_rng(SEED), []
    z = zipfile.ZipFile(io.BytesIO(main.get(main.FIG)))
    for dep, roots in ROOTS.items():
        name = next(n for n in z.namelist() if re.search(rf"ADEON{dep}_[\d-]+_BLE\.csv", n))
        table = list(csv.DictReader(io.StringIO(z.read(name).decode("latin1"))))
        hours = [datetime.strptime(r["Time(UTC)"], "%Y-%m-%d %H:%M") for r in table if r["ValidatedSpermWhale"] == "1"]
        have = [listing(p) for p in roots]
        both = sorted(set.intersection(*map(set, have)))
        starts = [s for s in both if s.date() <= LAST and any(h <= s < h + timedelta(hours=1) for h in hours)]
        met = main.encounters({f"{h:%Y-%m-%d}": 1 for h in hours})
        groups = {}
        for s in starts:
            groups.setdefault(met.get(f"{s:%Y-%m-%d}"), []).append(s)
        groups.pop(None, None)
        groups = [g for _, g in sorted(groups.items(), key=lambda q: q[1][0]) if len(g) >= EACH]
        half = len(groups) // 2
        print("deployment", dep, "confirmed hours", len(hours), "encounters with enough files", len(groups))
        for part in (groups[:half], groups[half:]):
            g = part[rng.integers(len(part))]
            for i in sorted(rng.choice(len(g), EACH, replace=False)):
                rows += [[f"early {dep}", c + 1, *have[c][g[i]]] for c in range(4)]
    with (Path(__file__).with_name("adeon-codas-hours.csv")).open(newline="") as f:
        sure = {r["hour"] for r in csv.DictReader(f) if (r["site"], r["why"], r["split"]) == ("BLE", "validated", "dev")}
    for dep in (3, 4):
        known = [x for x in main.listing(("BLE", dep)) if any(
            0 <= (x[0] - datetime.fromisoformat(h)).total_seconds() < 3600 for h in sure)]  # fmt: skip
        for i in sorted(rng.choice(len(known), KNOWN // 2, replace=False)):
            rows.append([f"known {dep}", "1-4", *known[i][1:]])
    with FILES.open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["set", "channel", "path", "size", "md5"])
        out.writerows(rows)


def fetch(r):
    raw = main.get(main.BUCKET + urllib.parse.quote(r["path"]))
    if main.base64.b64encode(main.hashlib.md5(raw).digest()).decode() != r["md5"]:
        raise ValueError(f"MD5 mismatch for {r['path']}")
    return sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)


def planned():
    """The channels of each start time, as listed."""
    with FILES.open(newline="") as f:
        groups = {}
        for r in csv.DictReader(f):
            groups.setdefault((r["set"], Path(r["path"]).name.split(".")[-2]), []).append(r)
    return list(groups.values())


def table(work, rows):
    return work / f"{rows[0]['set'].replace(' ', '')}_{Path(rows[0]['path']).stem.replace('.1.', '.')}.npz"


def tables(work):
    """The click tables of every start time, only if none is missing and each was made from the listed recordings."""
    out, gaps = {}, []
    for rows in planned():
        path = table(work, rows)
        try:
            with np.load(path) as z:
                out[path.name] = dict(z)
            whole = out[path.name]["md5"].tolist() == [r["md5"] for r in rows]
        except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile):
            whole = False
        if not whole:
            gaps.append(path.name)
    if gaps:
        raise SystemExit(f"{len(gaps)} of {len(planned())} start times are missing (first: {gaps[0]}); use --run again")
    return out


def job(q):
    work, rows = q
    got = [fetch(r) for r in rows]
    stem = Path(rows[0]["path"]).stem.replace(".1.", ".")
    rate, size = {fs for _, fs in got}, {x.shape for x, _ in got}
    if len(size) != 1 or len(rate) != 1:
        raise ValueError(f"{stem}: rates {rate}, sizes {size}")
    x, out = np.hstack([x for x, _ in got]), {}
    if rows[0]["set"].startswith("known"):
        out["full"] = acoustic.detect(x)
        x = resample_poly(x, 1, 2, axis=0).astype("f")
    x = resample_poly(x, 2, 1, axis=0).astype("f")
    for mode in range(3):  # 1: one channel late by 1.037 s, 2: all channels staggered
        out[str(mode)] = acoustic.detect(x, mode)
    # one channel late by one 8 kHz sample: does the centre of the ellipsoid find it?
    y = x.copy()
    y[2:, 3], y[:2, 3] = x[:-2, 3], 0
    out["late"] = acoustic.detect(y)
    np.savez(table(work, rows), seconds=len(x) / acoustic.FS, md5=[r["md5"] for r in rows], **out)
    return stem, rate, size, {k: len(v) for k, v in out.items()}


def centre(a):
    """Centre of the sphere of delay vectors (samples), radius fixed at 5.26, the published 0.5 m arms at right angles.
    Zero if the channels start together: a late channel moves it."""
    v, c = a[(a[:, 5] < 0.065) & (a[:, 6] > 0.55), 1:4], np.zeros(3)
    for _ in range(30):
        r = np.linalg.norm(v - c, axis=1)
        w = np.sqrt(1 / np.maximum(1, abs(r - 5.26) / 0.1))
        c = c + np.linalg.lstsq((c - v) / r[:, None] * w[:, None], (5.26 - r) * w, rcond=None)[0]
    return c


def repeats(a, b):
    """Share of clicks of a with a click of b from within 8 degrees 0.4 to 1.5 s earlier, the pace of hunting clicks."""
    if not len(a) or not len(b):
        return np.nan
    u, v = (q[:, 1:4] / q[:, 4:5] for q in (a, b))
    s, t = a[:, 0] / acoustic.FS, b[:, 0] / acoustic.FS
    lo, hi = np.searchsorted(t, s - 1.5), np.searchsorted(t, s - 0.4)
    return np.mean([(v[i:j] @ u[k]).max(initial=-1) > np.cos(np.radians(8)) for k, (i, j) in enumerate(zip(lo, hi))])


def step(a):
    """Degrees from each click to the nearest direction 0.4 to 1.5 s earlier, if that is below 8."""
    u, t = a[:, 1:4] / a[:, 4:5], a[:, 0] / acoustic.FS
    lo, hi = np.searchsorted(t, t - 1.5), np.searchsorted(t, t - 0.4)
    best = np.array([(u[i:j] @ u[k]).max(initial=-1) for k, (i, j) in enumerate(zip(lo, hi))])
    off = np.degrees(np.arccos(np.clip(best, -1, 1)))
    return off[off < 8]


def report(work):
    pick, got = calibration.select, tables(work)
    for name in ("early1", "early2", "known"):
        z = [got[f] for f in sorted(got) if f.startswith(name)]
        print(f"\n{name}: {len(z)} start times, {sum(q['seconds'] for q in z) / 60:.0f} min")
        for k in ("0", "full") if name == "known" else ("0",):
            a = np.vstack([q[k] for q in z])
            n, q = len(pick(a)), calibration.fit(a)
            bad = [len(pick(np.vstack([q[m] for q in z]))) for m in "12"] if k == "0" else []
            ok = (q.get("cond", 999) < 50 and q["leg_cv"] < 0.06 and all(4.6 < q[c] < 5.9 for c in "xyz")
                  and all(80 < q[c] < 100 for c in ("xy", "xz", "yz")) and sum(bad) <= 0.01 * n)  # fmt: skip
            print(f"  planned, {'16 kHz' if k == 'full' else '8 kHz'}: T-1152 limits {'passed' if ok else 'FAILED'}, "
                  f"clicks {n}, {'one channel shifted {}, all shifted {}'.format(*bad) if bad else 'shifts not run'}\n   ",
                  {c: float(v) for c, v in q.items()})  # fmt: skip
        p = [x for x in (pick(q["0"]) for q in z) if len(x)]
        own = np.average([repeats(x, x) for x in p], weights=[len(x) for x in p])
        other = np.array([(repeats(x, y), len(x)) for i, x in enumerate(p) for j, y in enumerate(p) if i != j])
        print(f"  planned: a click from within 8 degrees 0.4 to 1.5 s earlier {own:.3f}, "
              f"in another file {np.average(other[:, 0], weights=other[:, 1]):.3f}")  # fmt: skip
        for k, label in (("0", "as recorded"), ("late", "channel 4 late by 125 us"), ("full", "16 kHz")):
            if k not in z[0]:
                continue
            g = [q[k][(q[k][:, 5] < 0.16) & (q[k][:, 6] > 0.48)] for q in z]
            many = [centre(np.vstack([g[i] for i in np.random.default_rng(b).integers(len(g), size=len(g))]))
                    for b in range(60)]  # fmt: skip
            a = np.vstack(g)
            print(f"  post hoc, {label}: {np.mean(abs(a[:, 4] - 5.26) < 0.53):.3f} of {len(a)} clicks fit the array,",
                  f"channel offsets (us) {np.round(centre(a) * US, 1)} SD over files {np.round(np.std(many, axis=0) * US, 1)},",
                  f"click to click {np.median(np.concatenate([step(pick(x)) for x in g if len(pick(x))] or [[]])):.2f} deg")  # fmt: skip
        if name == "known":
            off, total = [], 0
            for q in z:
                f, h = pick(q["full"]), pick(q["0"])
                total += len(f)
                if len(h) < 2 or not len(f):
                    continue
                i = np.clip(np.searchsorted(h[:, 0], f[:, 0]), 1, len(h) - 1)
                i -= abs(h[i - 1, 0] - f[:, 0]) < abs(h[i, 0] - f[:, 0])
                near = abs(h[i, 0] - f[:, 0]) <= 16
                off.append(main.angle(f[near, 1:4] / f[near, 4:5], h[i[near], 1:4] / h[i[near], 4:5]))
            off = np.concatenate(off)
            print(f"  planned: 16 kHz clicks {total}, found at 8 kHz within 1 ms {len(off)}, directions differ by "
                  f"{np.median(off):.2f} deg (median), 95% below {np.quantile(off, 0.95):.2f}")  # fmt: skip


def rule_one(r):
    x = main.audio({"path": main.root("BLE", int(r["dep"])) + "audio/" + r["file"], "md5": r["md5"]})
    thin = resample_poly(resample_poly(x, 1, 2, axis=0), 2, 1, axis=0).astype("f")
    (c, (a, back)), (d, (b, back8)) = (
        (q := main.clicks(y), main.both_ways(q, len(x) / acoustic.FS)) for y in (x, thin))  # fmt: skip
    same = sum(any(abs(p["t0"] - q["t0"]) < 0.5 for q in b) for p in a)
    return r["file"], (len(c), len(d), len(a), len(b), same, len(back), len(back8))


def rule():
    """The coda rule of #1524, unchanged, on the 12 development files with most runs, at 16 kHz and thinned to 8 kHz."""
    here, count = Path(__file__).parent, {}
    with (here / main.PINNED).open(newline="") as f:
        files = {r["file"]: r for r in csv.DictReader(f)}
    with (here / "adeon-codas-dev.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if files[k := r["file"] + ".flac"]["site"] == "BLE" and not r["echo_s"]:
                count[k] = count.get(k, 0) + 1
    print("\npost hoc, development files: clicks at 16 and 8 kHz, runs at 16 and 8 kHz, runs found in both, "
          "backwards at 16 and 8 kHz")  # fmt: skip
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(rule_one, [files[k] for k in sorted(count, key=count.get, reverse=True)[:12]]))
    for name, x in got:
        print(" ", name, *x)
    print("  all", *np.sum([x for _, x in got], axis=0))


if __name__ == "__main__":
    work = Path(sys.argv[1])
    if "--choose" in sys.argv:
        choose()
    if "--run" in sys.argv:
        with ProcessPoolExecutor(3) as pool:
            for x in pool.map(job, [(work, g) for g in planned()]):
                print(*x, flush=True)
    if "--report" in sys.argv:
        report(work)
    if "--rule" in sys.argv:
        rule()
