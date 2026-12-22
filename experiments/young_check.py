"""Second T-238 calculation from the two CSVs and pressure files, no scorer imports."""
import csv
import sys
from collections import Counter
from datetime import time
from decimal import Decimal as D
from math import degrees, dist, isclose
from pathlib import Path
from statistics import fmean, median

from scipy.io import loadmat

ENDS = {"114b": 23360, "119b": 31590, "061b": 26800, "078c": 36150,
        "078a": 35570, "085a": 34230, "090a": 36510, "133b": 16400}


def read(root, name):
    with (root / name).open(encoding="utf8", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def gaps(row, n):
    return tuple(D(row[f"ICI{k}"]) for k in range(1, n+1))


def pairs(rows, labels, tag, strict):
    # Rebuild the marks and reconstruct prior eligibility by direct comparisons.
    clicks = {}
    for i, r in rows.items():
        clicks[i] = [D(r["TsTo"])]
        for gap in gaps(r, int(r["nClicks"])-1):
            clicks[i].append(clicks[i][-1] + gap)
    refs = [v for v in labels.values() if v["Tag"][2:] == tag]
    valid = {}
    for i, ts in clicks.items():
        if len(ts) < 3 or rows[i]["Whale"] == "1":
            continue
        t, mid, end = ts[:3]
        if min(mid-t, end-mid) < D(".015") or end-t > D("1.2"):
            continue
        matches = [v for v in refs if abs(D(v["TsTo"])-t) <= D(".0001")
                   and abs(D(v["ICI1"])-(mid-t)) <= D(".0001")
                   and abs(D(v["ICI2"])-(end-mid)) <= D(".0001")]
        if len(matches) != 1:
            continue
        v = matches[0]
        if v["Whale"] == "1" or int(v["IDN"]) or v["Focal"] == "1.0":
            continue
        if strict and not all(2 < float(v[f"IPI{k}"]) <= 5 for k in (1, 2, 3)):
            continue
        neighbors = [a for j, a in clicks.items() if j != i and a[0] <= end and a[-1] >= t-1]
        if any(abs(z-u) <= D(".002") for a in neighbors for z in a if z <= end for u in ts[:3]):
            continue
        if any(len(a) >= 3 and a[2] <= end and abs(a[0]-t) <= 1
               and max(abs((a[1]-a[0])-(mid-t)), abs((a[2]-a[1])-(end-mid))) <= D(".002")
               for a in neighbors):
            continue
        valid[i] = end
    available = D(2430 if tag == "133b" else 10) + D("193.5")
    for end, i in sorted((t, i) for i, t in valid.items()):
        if not available <= end <= ENDS[tag]-D("6.5"):
            continue
        past = [(u, j) for j, u in valid.items() if 0 < clicks[i][0]-u <= 30]
        if past:
            yield i, max(past)[1], end
            available = end + 6


def recalc(sensor, times, t, span, prior):
    rate = D(str(sensor["fs"]))
    def reading(u):
        indices = range(int((u-1)*rate) + 1, int(u*rate) + 1)
        depth = median(float(sensor["p"][j]) for j in indices)
        tilt = fmean(degrees(sensor["pitch"][j]) for j in indices)
        return max(depth, 0), tilt

    def state(u):
        d, angle = reading(u)
        before, old = reading(u-6)
        earlier = reading(u-12)[0]
        counts = [sum(u-12 < v <= u for v in group) for group in times]
        return (d/10, (d-before)/3, (before-earlier)/3, angle/15, (angle-old)/15,
                counts[0]/3, counts[1]/3)

    now = state(t)
    rank = sorted(range(12, 181, 6), key=lambda lag: dist(now, state(t-lag)))
    changes = [reading(t-lag+6)[0] - reading(t-lag)[0] for lag in rank[:5]]
    hold, actual = reading(t)[0], reading(t+6)[0]
    baseline = max(0, hold + median(changes))
    trend = max(0, 2*hold - reading(t-6)[0])

    def offset(s):
        return median([-.5, 2.5*(prior-s), .5])

    cue = max(0, baseline + offset(span))
    return (1000*span, 1000*prior, hold, baseline, cue, trend,
            max(0, baseline + offset(.4)), actual, abs(actual-baseline) - abs(actual-cue))


def clocks(calls, labels):
    # Compare releases without using the starts to match a call to itself.
    def index(records):
        times = {}
        for v in records.values():
            if int(v["nClicks"]) >= 5:
                key = v["REC"], gaps(v, 4)
                times[key] = None if key in times else D(v["TsTo"])
        return times

    left, right = index(calls), index(labels)
    for tag in [*ENDS, "133a"]:
        diff = Counter(left[k] - right[k] for k in left.keys() & right.keys()
                       if k[0][2:6] == tag and None not in (left[k], right[k]))
        print(tag, "one-to-one S01 minus S19A (s)",
              [(f"{d:.4f}", diff[d]) for d in sorted(diff)])

    def start(tag):
        value, = {r["TagOnTime"] for r in labels.values() if r["Tag"] == tag}
        t = time.fromisoformat(value)
        return t.hour*3600 + t.minute*60 + t.second

    print("Tweak minus Fork TagOnTime (s)", start("sw078c")-start("sw078a"))


def links(calls, tag, used, decisions):
    # Retrospective assignment audit only. A suffix can never pick a forecast.
    support = set()
    others = {r["REC"][2:6] for r in calls.values()
              if r["REC"][2:5] == tag[:3]} - {tag}
    for other in sorted(others):
        def get(key):
            return [(i, D(r["TsTo"]), gaps(r, 4)) for i, r in calls.items()
                    if r["REC"][2:6] == key and int(r["nClicks"]) >= 5]

        left, right = get(tag), get(other)
        matches = [(round(u-t), i, j) for i, t, a in left for j, u, b in right
                   if max(abs(x-y) for x, y in zip(a, b)) <= D(".001")]
        modes = Counter(x for x, i, j in matches).most_common(2)
        if not modes or modes[0][1] < 5 or len(modes) == 2 and modes[0][1] == modes[1][1]:
            print(tag, other, "no anchor", modes)
            continue
        center = modes[0][0]
        decoys = sum(0 < abs(x-center) <= 10 for x, _, _ in matches)
        all_links = [(i, j) for x, i, j in matches if x == center]
        if len(all_links) != len(dict(all_links)) or len(all_links) != len({j for _, j in all_links}):
            raise ValueError("nonunique links")
        both = {i for i, j in all_links if calls[i]["Whale"] != "1" and calls[j]["Whale"] != "1"}
        print(tag, other, "neither wearer", sorted(both), "of", len(all_links),
              "decisions with both calls", [(i, j) for i, j in decisions if {i, j} <= both])
        by_time = sorted((D(calls[i]["TsTo"]), i) for i in both)
        for (t, i), (u, j) in zip(by_time, by_time[1:]):
            print(tag, i, j, "third to next first (s)", u-t-sum(gaps(calls[i], 2)))
        same = [(i, j) for i, j in all_links if i in used]
        opposite = [(i, j) for i, j in same if calls[j]["Whale"] == "1"]
        support.update(i for i, _ in opposite)
        print(tag, other, "mode and count", modes[0], "links", len(same),
              "decoy links", decoys, "opposite wearer", opposite)
    return support


def main(root, dev, calf):
    calls = read(root, "dialogues.csv")
    labels = read(root, "labels.csv")
    clocks(calls, labels)
    printed = [line.split() for result in (dev, calf)
               for line in result.read_text(encoding="utf-8-sig").splitlines()
               if line.startswith("case ") and not line.startswith("case tag ")]
    expected, days = {}, []
    for name in [*ENDS, "133b-strict"]:
        tag = name[:4]
        rows = {i: v for i, v in calls.items() if v["REC"][2:6] == tag}
        times = [[D(v["TsTo"]) for v in rows.values() if (v["Whale"] == "1") == own]
                 for own in (True, False)]
        path, = (root / "S06").glob(f"sw??_{tag}prh*.mat")
        sensor = loadmat(path, variable_names=["p", "pitch", "fs"], squeeze_me=True)
        used, errors = set(), {}
        for i, j, t in pairs(rows, labels, tag, name != tag):
            used.update((i, j))
            values = recalc(sensor, times, t, float(sum(gaps(rows[i], 2))), float(sum(gaps(rows[j], 2))))
            expected[name, i] = (j, t // 300, *values)
            span, prior, _, h, cue, trend, _, y, _ = values
            moved = max(0, trend + median([-.5, (prior-span)/400, .5]))
            errors[i, j] = [abs(y-p) for p in (h, cue, trend, moved)]
        losses = list(map(fmean, zip(*errors.values())))
        print(name, len(errors), f"saving {losses[0]-losses[1]:+.6f}", len(used), "distinct marks")
        if name not in ("078a", "133b-strict"):
            days.append(losses + (losses[1::2] if name in ("078c", "133b") else losses[::2]))
        if tag in ("078c", "133b") and name == tag:
            support = links(calls, tag, used, errors)
            linked = [v for (i, j), v in errors.items() if i in support and j in support]
            print(tag, "linked both", len(linked), *(f"{fmean(v):.6f}" for v in zip(*linked)))
    for r in printed:
        values = expected.pop((r[1], int(r[2])))
        if not all(isclose(float(x), float(y), rel_tol=0, abs_tol=1e-8)
                   for x, y in zip(values, r[3:14], strict=True)):
            raise ValueError(f"Mismatch for {r[1:3]}")
    if expected:
        raise ValueError(f"Missing {len(expected)} cases")
    print("Checked cases:", len(printed))
    print("Seven dates H H+cue trend trend+cue H+young trend+young",
          *(f"{fmean(v):.6f}" for v in zip(*days)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
