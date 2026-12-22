"""Independent recount of the ADEON coda search, written from adeon-codas-plan.md alone.

python3 -s -E adeon_codas_check.py WORK_DIR [--out held.csv]
WORK_DIR holds files.csv and clicks/<stem>.npz. VAC is left out.
Changed after review on 22 December 2026: encounters are formed from the development dates too, and those that have
one are not scored. A run needs its quiet time inside the searched part of the file (5 s to about 0.25 s before the end).
"""
import argparse
import csv
import os
from collections import Counter, defaultdict
from datetime import date
from zipfile import BadZipFile

import numpy as np

COS8 = np.cos(np.radians(8))


def run_end(t, level):
    """Clicks in the longest coda that starts at the first click of one direction's train, or 0."""
    gaps = np.diff(t[:12])
    if len(gaps) < 5:
        return 0
    mean = gaps[:3].mean()
    if np.any(np.abs(gaps[:3] - mean) > 0.08 * mean) or gaps[:3].min() < 0.08 or gaps[:3].max() > 0.2:
        return 0
    ratio = gaps[1:] / gaps[:-1]
    good = (ratio >= 0.93) & (ratio <= 1.9) & (gaps[1:] <= 0.45) & (np.abs(np.diff(level[:12]))[1:] < 8)
    for n in range(len(gaps) + 1, 5, -1):
        alone = n == len(t) or t[n] - t[n - 1] > 0.45
        if (alone and good[:n - 2].all() and abs(level[1] - level[0]) < 8
                and gaps[n - 2] >= 1.2 * mean and level[:n].std() < 3):
            return n
    return 0


def is_copy(t, xyz, run):
    """Three quarters of the run's clicks follow a click from elsewhere by one delay (within 7 ms)."""
    lo = np.searchsorted(t, t[run[0]] - 2.6)
    before = np.arange(lo, run[-1])
    before = before[xyz[before] @ xyz[run[0]] < COS8]
    delay = t[run][:, None] - t[before][None]
    delay[(delay < 0.012) | (delay > 2.5)] = np.inf
    for d in np.unique(delay[np.isfinite(delay)]):
        if (np.abs(delay - d) <= 0.007).any(axis=1).sum() >= 0.75 * len(run):
            return True
    return False


def codas(t, level, xyz, begin, stop):
    """All codas as (start, clicks, azimuth in degrees, copy), in order of time. Searched from begin to stop."""
    found = []
    first = np.searchsorted(t, t - 0.3)
    last = np.searchsorted(t, t + 11 * 0.45 + 0.5)
    for i in range(len(t)):
        if t[i] - 0.3 < begin or last[i] - i < 6 or np.any(xyz[first[i]:i] @ xyz[i] >= COS8):
            continue
        train = i + np.flatnonzero(xyz[i:last[i]] @ xyz[i] >= COS8)
        if len(train) < 6:
            continue
        n = run_end(t[train], level[train])
        if n and t[train[n - 1]] + 0.45 <= stop:
            found.append(train[:n])
    kept, used = [], set()
    for run in sorted(found, key=lambda r: (-len(r), r[0])):
        if used.isdisjoint(run.tolist()):
            used.update(run.tolist())
            kept.append(run)
    out = []
    for run in sorted(kept, key=lambda r: r[0]):
        x, y = xyz[run].mean(axis=0)[:2]
        out.append((t[run[0]], len(run), np.degrees(np.arctan2(y, x)), is_copy(t, xyz, run)))
    return out


def apart(a, b):
    return abs((a - b + 180) % 360 - 180)


def sign_flip(diff):
    """Exact one-sided p: chance that random signs give a sum at least as large."""
    ways = {0: 1}
    for d in map(abs, diff):
        new = Counter()
        for s, w in ways.items():
            new[s + d] += w
            new[s - d] += w
        ways = new
    return sum(w for s, w in ways.items() if s >= sum(diff)) / 2 ** len(diff)


def scanned(work, r):
    stem = os.path.splitext(os.path.basename(r["path"]))[0]
    try:
        with np.load(os.path.join(work, "clicks", stem + ".npz")) as z:
            return str(z["md5"]) == r["md5"]
    except (OSError, EOFError, KeyError, ValueError, BadZipFile):
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("work")
    ap.add_argument("--out")
    ap.add_argument("--split", default="held")
    args = ap.parse_args()

    total, files, by_day, pairs, two_voices, rows, dropped = {}, Counter(), {}, [], [], [], defaultdict(set)
    with open(os.path.join(args.work, "files.csv")) as f:
        every = list(csv.DictReader(f))
    listing = [r for r in every if r["site"] != "VAC" and (r["split"] == "dev") == (args.split == "dev")
               and r["split"] != "buffer"]
    # every published file needs a click table made from that recording, or nothing is counted
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "adeon-codas-files.csv")) as f:
        published = {r["file"]: r["md5"] for r in csv.DictReader(f)
                     if r["site"] != "VAC" and (r["split"] == "dev") == (args.split == "dev")}
    if {os.path.basename(r["path"]): r["md5"] for r in listing} != published:
        raise SystemExit("files.csv differs from adeon-codas-files.csv")
    gaps = [r["path"] for r in listing if not scanned(args.work, r)]
    if gaps:
        raise SystemExit(f"{len(gaps)} of {len(listing)} files are not scanned (first: {os.path.basename(gaps[0])})")
    # dates of a site at most two days apart are one encounter, buffer dates included
    label, spoiled = {}, set()
    for site in {r["site"] for r in every}:
        first = previous = None
        for day in sorted({date.fromisoformat(r["hour"][:10]) for r in every if r["site"] == site}):
            if previous is None or (day - previous).days > 2:
                first = day
            label[site, day], previous = first, day
    if args.split != "dev":
        spoiled = {(r["site"], label[r["site"], date.fromisoformat(r["hour"][:10])]) for r in every if r["split"] == "dev"}
    for r in listing:
        stem = os.path.splitext(os.path.basename(r["path"]))[0]
        with np.load(os.path.join(args.work, "clicks", stem + ".npz")) as z:
            c, seconds = z["c"], float(z["seconds"])
        day = date.fromisoformat(r["hour"][:10])
        if (r["site"], label[r["site"], day]) in spoiled:
            dropped[r["site"]].add(label[r["site"], day])
            continue
        # the detector works in frames of 0.25 s and needs 16 ms after the last one
        stop = np.floor((seconds - 0.016) / 0.25 + 1e-6) * 0.25
        fwd = codas(c[:, 0], c[:, 1], c[:, 4:7], 5, stop)
        rev = codas(seconds - c[::-1, 0], c[::-1, 1], c[::-1, 4:7], seconds - stop, seconds - 5)
        real = [k for k in fwd if not k[3]]
        n_rev = sum(not k[3] for k in rev)
        key = r["site"] + r["dep"]
        files[key] += 1
        total[key] = total.get(key, 0) + np.array([len(real), len(fwd) - len(real), n_rev, len(rev) - n_rev])
        if r["site"] == "BLE":
            by_day[day] = by_day.get(day, 0) + np.array([len(real), n_rev])
        rows += [(stem, f"{k[0]:.3f}", k[1], "yes" if k[3] else "no") for k in fwd]
        pairs += [(key, stem, a, b) for i, a in enumerate(real) for b in real[i + 1:]
                  if b[0] - a[0] < 60 and apart(a[2], b[2]) >= 20]
        az = np.array([k[2] for k in real])
        full = [a for a in az if np.sum(apart(az, a) < 10) >= 3]
        if any(apart(a, b) >= 20 for a in full for b in full):
            two_voices.append(stem)

    print("encounters left out because of a development date:", {k: len(v) for k, v in sorted(dropped.items())})
    print("1. recorder files codas copies reversed reversed_copies")
    for key in sorted(total):
        print("  ", key, files[key], *total[key])

    encounters, previous = [], None
    for day in sorted(by_day):
        if previous is None or (day - previous).days > 2:
            encounters.append([day, day, 0])
        encounters[-1][1] = previous = day
        encounters[-1][2] = encounters[-1][2] + by_day[day]
    print(f"2. BLE encounters {len(encounters)}; those with codas or reversed codas:")
    for start, end, n in encounters:
        if n.any():
            print("  ", start, end, "codas", n[0], "reversed", n[1])
    diff = [int(n[0] - n[1]) for _, _, n in encounters]
    print(f"   sum of differences {sum(diff)}, exact one-sided sign-flip p = {sign_flip(diff):.3g}")

    print(f"3. files with two directions within 60 s: {len({p[1] for p in pairs})}")
    for key, stem, a, b in pairs:
        print(f"   {key} {stem}  {a[0]:.2f} s at {a[2]:.1f} deg, {b[0]:.2f} s at {b[2]:.1f} deg")
    print(f"4. files where two directions have three codas each: {len(two_voices)}", *two_voices)

    if args.out:
        with open(args.out, "w", newline="") as f:
            csv.writer(f).writerows([("stem", "start_s", "clicks", "copy"), *rows])


if __name__ == "__main__":
    main()
