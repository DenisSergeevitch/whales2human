"""Does a delayed cross-role peak survive matching the age of B's own cycle?"""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
from typing import NamedTuple

import numpy as np
import xlrd

S = 10**9
Q = S//4
END = 14*Q
DEV = dict(zip("106a 114b 119a 061b 078a 085a 090a".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
TEST = ("20160412", "20180520", "20180523")
DISPUTED = {"sw140b_Coda_27", "sw143a_Coda_8"}
WINDOWS = ((10*Q, END), (Q, 8*Q))


class Call(NamedTuple):
    start: int
    end: int
    b: int
    row: int


def ns(x):
    return round(float(x)*S)


def read_data(root):
    hashes = {p: h for h, p in (r.split() for r in
              Path(__file__).with_name("inputs.sha256").read_text().splitlines())}
    hashes["retagged/codas.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"

    def checked(name):
        path = root/name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected release of {name}")
        return path

    groups = defaultdict(list)
    excluded = Counter()
    for name in ("S01/sperm-whale-dialogues.csv", "retagged/codas.csv"):
        with checked(name).open(encoding="utf-8-sig", newline="") as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                rec = row["REC"]
                if "Tag" in row:
                    day = TEST[0] if row["Tag"] == "sw103a" else None
                else:
                    day = DEV.get(rec[2:6])
                if day is None:
                    continue
                start = ns(row["TsTo"])
                dur = sum(max(ns(row[f"ICI{k}"]), 0) for k in range(1, int(row["nClicks"])))
                if dur > 0:
                    groups[day, rec].append(Call(start, start+dur, int(row["Whale"]), i))
                else:
                    excluded["short call"] += 1
    for name in sorted(hashes):
        if not name.startswith("S04/"):
            continue
        rec = Path(name).stem
        day = TEST[1] if rec.startswith("sw140") else TEST[2]
        sheet = xlrd.open_workbook(str(checked(name))).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) != {0, 1}:
            excluded["nonbinary sheets"] += 1
            excluded["nonbinary marks"] += sheet.nrows-1
            continue
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            times = [ns(x) for x in row[4:] if x != ""]
            if len(times) >= 2:
                groups[day, rec].append(Call(times[0], times[-1], int(row[1]), i+1))
            else:
                excluded["short call"] += 1
    keep = {}
    for key, calls in sorted(groups.items()):
        if len({c.b for c in calls}) < 2 or max(c.end for c in calls)-min(c.start for c in calls) < 28*S:
            excluded[key[0], "recordings"] += 1
            excluded[key[0], "marks"] += len(calls)
        else:
            keep[key] = sorted(calls)
    print("excluded", dict(excluded))
    for day in (*DEV.values(), *TEST):
        sizes = [len(v) for (d, rec), v in keep.items() if d == day]
        print("included", day, len(sizes), sum(sizes))
    return keep


def counts(times, t):
    """Delayed all, delayed first, early all, early first. Left-open windows."""
    before = bisect_right(times, t)
    out = []
    for a, b in WINDOWS:
        i, j = bisect_right(times, t+a), bisect_right(times, t+b)
        out.extend([j-i, int(i == before and j > i)])
    return np.array(out)


def rotations(calls, times, ends):
    """#213 circular shifts. Integrate counts at all A ends in this recording."""
    lo = calls[0].start-S
    span = max(c.end for c in calls)+S-lo
    acc = np.zeros((len(ends), 4), dtype=int)
    for k in range(200):
        # Scale by 200 rather than rounding the shift to an integer sample.
        v = np.sort(((times-lo+5*S)*200+k*(span-10*S)) % (span*200))
        t = (ends-lo)*200
        before = v.searchsorted(t, "right")
        for j, (a, b) in enumerate(WINDOWS):
            left = v.searchsorted(t+a*200, "right")
            right = v.searchsorted(t+b*200, "right")
            acc[:, 2*j] += right-left
            acc[:, 2*j+1] += (before == left) & (left < right)
    return acc/200


def compare(calls):
    last = max(c.end for c in calls)
    for b in sorted({x.b for x in calls}):
        own = [c for c in calls if c.b == b]
        times = [c.start for c in own]
        anchors = [c for c in calls if c.b != b]
        ends = sorted(c.end for c in anchors)
        rot = rotations(calls, np.array(times), np.array([c.end for c in anchors]))
        for a, shifted in zip(anchors, rot):
            e = a.end
            j = bisect_right(times, e)-1
            obs = counts(times, e)
            phase = "none" if j < 0 else "during" if times[j] >= a.start else "before"
            why = ("no prior" if j < 0 else "last" if j+1 == len(times)
                   else "edge" if e+END > last else "")
            u = e-times[j] if j >= 0 else -1
            points = []
            if not why:
                for i, s in enumerate(times[:-1]):
                    t = s+u
                    if s != times[j] and t < times[i+1] and t+END <= last:
                        points.append(t)
                if not points:
                    why = "no match"
            controls = {}
            if points:
                controls["age"] = np.mean([counts(times, t) for t in points], axis=0)
                controls["nearest"] = counts(times, min(points, key=lambda t: (abs(t-e), t)))
                clean = [t for t in points if bisect_left(ends, t-2*Q) == bisect_right(ends, t+2*Q)]
                if clean:
                    controls["clean"] = np.mean([counts(times, t) for t in clean], axis=0)
            yield a.row, b, phase, why, len(points), obs, shifted, controls


def summary(records, control="age", key=0, verbose=False):
    total = np.zeros(8)
    for row, b, phase, why, n, y, r, estimates in records:
        ok = control in estimates
        obs, rot = y[key], r[key]
        total += [1, obs, rot, ok, obs*ok, rot*ok, estimates[control][key] if ok else 0,
                  int(obs > 0)]
    count, obs, rot, n, have, ref, own, any_hit = total
    diff = obs-rot
    share = (own-ref)/diff if diff > 0 else np.nan
    if verbose:
        print(" ".join(f"{v:.5f}" for v in [count, obs, rot, n, have, ref, own,
                                              have-own, own-ref, diff-have+ref, share, any_hit]))
    return share


def report(groups, details):
    data = {k: list(compare(v)) for k, v in groups.items()}
    if details:
        for (day, rec), block in data.items():
            for row, b, phase, why, n, y, r, preds in block:
                values = [*y, *r]
                for name in ("age", "nearest", "clean"):
                    values.extend(preds.get(name, [np.nan]*4))
                print("anchor", day, rec, row, b, phase, why.replace(" ", "-") or "ok",
                      n, *(f"{v:.8f}" for v in values))
    print("n obs rot matched obs_m rot_m clock residual clock_minus_rot unsupported share anchors_with_hits")
    for title, dates in (("dev", tuple(DEV.values())), ("transfer", TEST)):
        pool = {k: v for k, v in data.items() if k[0] in dates}
        all_rows = sum(pool.values(), [])
        print(title, "exclusions", dict(Counter(row[3] for row in all_rows)))
        for i, label in enumerate(("delayed", "first", "early", "early_first")):
            for day in dates:
                print(label, day, end=" ")
                summary([row for k in pool if k[0] == day for row in pool[k]], key=i, verbose=True)
            print(title, label, end=" ")
            summary(all_rows, key=i, verbose=True)
            for typ in ("during", "before", "none"):
                print(label, typ, end=" ")
                summary([r for r in all_rows if r[2] == typ], key=i, verbose=True)
        for ctrl in ("nearest", "clean"):
            print(title, ctrl, end=" ")
            summary(all_rows, control=ctrl, verbose=True)
        for d in dates:
            print("omit", d, end=" ")
            summary([r for k in pool if k[0] != d for r in pool[k]], verbose=True)
        print("omit disputed", end=" ")
        summary([r for k in pool if k[1] not in DISPUTED for r in pool[k]], verbose=True)
        shares = [summary([r for k in pool if k != drop for r in pool[k]]) for drop in pool]
        print("omit recordings", min(shares), max(shares), "undefined", sum(np.isnan(shares)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    report(read_data(args.root), args.details)
