"""Replay the pressure exclusion after the sensor skips in #429."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ascent_grid import FLAG, NS, PAIRS, crossing, marks, records, shallow, shared, window

TICK = NS//10
SEAM = {"078c": 163456, "091a": 64324}  # first pressure tick after each step


def common(tag, offset, step, clicks):
    """Return pressure origin, pressure gap endpoints and aligned click times (ns)."""
    x = clicks[tag]+offset
    if tag not in SEAM or step == 0:
        return offset, None, x
    at = offset + SEAM[tag]*TICK
    if tag == "078c":  # 091a search times already include the gap
        x[x >= at] += step
    return offset, (at-TICK, at+step), x


def touches(gap, lo, hi):
    return gap is not None and lo < gap[1] and hi > gap[0]


def select(a, b, clocks, sensors, counts):
    a0, ga, xa = clocks[a]
    b0, gb, xb = clocks[b]
    other = sensors[a][0]
    p, pitch = sensors[b]
    for j in range(6000, len(p)-1900, 600):
        if not shallow(p, pitch, j):
            continue
        counts["shallow"] += 1
        now = b0 + j*TICK
        if gb and j >= SEAM[b]:
            now += gb[1]-gb[0]-TICK
        on_b = touches(gb, now-60*NS, now+190*NS)
        counts["B across skip"] += int(on_b)
        ta = now-a0
        if ga and now >= ga[1]:
            ta -= ga[1]-ga[0]-TICK
        if not 600*NS <= ta < len(other)*TICK:
            continue
        counts["covered"] += 1
        if on_b or touches(ga, now-259*TICK, now):
            counts["abstain at skip"] += 1
            continue
        k = (ta-5*NS)//TICK
        if np.median(other[k-9:k+1]) < 30:
            continue
        x = window(xa, now-5*NS, 20)
        gaps = np.diff(x)
        if np.count_nonzero((gaps >= NS//4) & (gaps <= 3*NS//2)) < 8:
            continue
        if shared(x, window(xb, now, 60)):
            continue
        yield (b, j), (bool(np.ptp(p[j-300:j+1]) <= .25), crossing(p, j, 30, 1800))


def replay(sensors, clicks, march, april):
    result = {}
    counts = Counter()
    for a, b, shift in PAIRS:
        clocks = {tag: common(tag, origin, (march if tag == "078c" else april)*10**6, clicks)
                  for tag, origin in ((a, 0), (b, shift*10**7))}
        for left, right in [(a, b), (b, a)]:
            for key, value in select(left, right, clocks, sensors, counts):
                if key in result:
                    raise ValueError("minute reused")
                result[key] = value
    print("steps (ms)", march, april, dict(counts))
    return result


def report(rows, base, details):
    for april in (False, True):
        part = {k: v for k, v in rows.items() if k[0].startswith("091") == april}
        warnings = defaultdict(list)
        for (tag, j), (flat, hit) in sorted(part.items()):
            if hit:
                warnings[tag, int(hit)].append((j, flat))
            if details:
                print("row", tag, j, int(flat), hit)
        changed = {k: v for k, v in warnings.items() if any(flat for _, flat in v)}
        print("April" if april else "development", "minutes / flat / missing",
              len(part), sum(low for low, _ in part.values()), sum(h is None for _, h in part.values()),
              "positive / removed", sum(map(len, warnings.values())),
              sum(f for w in changed.values() for _, f in w),
              "crossings / affected / lost", len(warnings), len(changed),
              sum(all(f for _, f in w) for w in changed.values()))
        print("affected (native ticks, flat)", changed)
    for label, x, y in [("entered", rows, base), ("left", base, rows)]:
        print(label, [(k, x[k]) for k in sorted(x.keys()-y.keys())])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    sensors = {}
    for tag, p, pitch, _ in records(args.data):
        end = min(len(p)//10, FLAG.get(tag, len(p)//10))*10-300
        sensors[tag] = p[:end], pitch[:end]
    clicks = marks(args.data)
    base = replay(sensors, clicks, 0, 0)
    report(base, base, args.details)
    for march in (11230, 9000, 13000, 17000):
        for april in (11230, 11268):
            report(replay(sensors, clicks, march, april), base, args.details)
