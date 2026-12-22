"""T-531, replay the 061c contribution. Derived CSVs use S06 only.

E. Jacobs et al., Mendeley Data v2, https://doi.org/10.17632/msvscjgtfp.2
CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . See SOURCES.md.
"""
import argparse
import csv
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MINUTES = HERE / "ascent-061-minutes.csv"
MOTION = HERE / "ascent-061c-motion.csv"
PAIR = {"061b": ("061c", -383384), "061c": ("061b", 383384)}
FEATURES = "acc300 pitch300 speed300 acc60 pitch60 speed60".split()


def derive(root):
    """Recompute the pressure screen and summarize the original ascent windows."""
    import numpy as np
    from last_ascent import FLAG, records, crossing
    from ascent_transfer import ascents
    from ascent_turns import measure

    pair, motion = {}, []
    for tag, p, pitch, a, m, head in records(root, extra_fields=("M", "head")):
        if tag in PAIR:
            end = (min(len(p)//10, FLAG.get(tag, len(p)//10))-30)*10
            pair[tag] = p[:end], pitch[:end]
        for _, kind, i, values in ascents(tag, p, pitch, a):
            if tag != "061c" and (tag == "061b" or kind != "proxy"):
                continue
            cycle = [""]*4
            if tag == "061c":
                end = i+int(np.flatnonzero(p[i:] <= 10)[0])
                last_surface = np.flatnonzero(p[:i] <= 10)
                left = int(last_surface[-1]+1) if len(last_surface) else 0
                start = left+int(np.flatnonzero(p[left:i] >= 100)[0])
                next_deep = np.flatnonzero(p[end:] >= 100)
                cycle = [start, end, "", ""]
                if len(next_deep):
                    k = end+int(next_deep[0])
                    cycle[2:] = [k, p[k+1:k+101].min()]
            row = [tag, kind, i, *cycle, *values.flatten()]
            if kind == "disputed":
                w = slice(i-3000, i+1)
                gate, v = measure(a[w], m[w], head[w])
                assert gate == "pass"
                # Projection, tilt, max step, five magnetic and five heading increments, sparse total.
                supplied = np.diff(np.unwrap(head[w])[::600])/(2*np.pi)
                row.extend([*v[:3], *v[6:], *supplied, v[5]])
            else:
                row.extend([""]*14)
            motion.append(row)

    minutes = []
    for tag, (other, offset) in PAIR.items():
        p, pitch = pair[tag]
        q = pair[other][0]
        assert np.isfinite(p).all()
        for j in range(6000, len(p), 600):
            prev = p[j-300:j+1]
            if prev.max() > 10:
                continue
            angle = min(pitch[k-9:k+1].mean() for k in (j, j-250))
            rise = max(np.median(p[k-9:k+1])-np.median(p[k-59:k-49]) for k in (j, j-250))
            assert math.isfinite(angle)
            other_time = j*10+offset
            k = (other_time-500)//10
            donor = np.median(q[k-9:k+1]) if 60000 <= other_time < len(q)*10 else ""
            hits = [crossing(p, j, depth, max(0, len(p)-j-101)) for depth in (30, 100)]
            minutes.append([tag, j//10, (len(p)-j)//10, prev.min(), prev.max(),
                            angle, rise, *hits, donor])
    return minutes, motion


def get(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def verify(path, rows):
    expected = get(path)
    for r, vals in zip(expected, rows, strict=True):
        for x, y in zip(r.values(), vals, strict=True):
            if str(y) != x and not math.isclose(float(x), float(y), abs_tol=1e-9, rel_tol=1e-10):
                raise ValueError((path.name, x, y))
    print("Verified", path.name, len(rows))


def shallow(r):
    return float(r["min_pitch_deg"]) >= -5 and float(r["max_rise_m"]) < 1


def flat(r):
    return float(r["high_m"])-float(r["low_m"]) <= .25


def pressure(rows):
    for depth, horizon in ((30, 180), (100, 600)):
        eligible = [r for r in rows if r["tag"] == "061c" and shallow(r)
                    and int(r["room_s"]) > horizon+10]
        events = {}
        for r in eligible:
            k = int(r[f"next{depth}_tick"])
            if k and k <= 10*(int(r["time_s"])+horizon):
                events.setdefault(k, []).append(r)
        for k, rr in events.items():
            print(depth, "m", k/10, "warning seconds", [int(r["time_s"]) for r in rr],
                  "flat", [flat(r) for r in rr])
        print(depth, "m eligible, warnings, crossings, flat first", len(eligible),
              sum(map(len, events.values())), len(events), sum(flat(v[0]) for v in events.values()))


def motion(rows, minutes):
    cutoff, = {10*(int(r["time_s"])+int(r["room_s"])) for r in minutes if r["tag"] == "061c"}
    ascents = [r for r in rows if r["tag"] == "061c"]
    controls, case = ascents[:-1], ascents[-1]
    for r in ascents:
        assert int(r["start_tick"])+3000 <= int(r["end_tick"]) < int(r["surface_tick"])
    for r, following in zip(controls, ascents[1:]):
        assert r["next_tick"] == following["start_tick"] and r["kind"] == "control"
        assert int(r["next_tick"])+100 < cutoff and float(r["next_min_m"]) > 20
    assert not case["next_tick"] and case["kind"] == "disputed"
    for name in FEATURES:
        limit = max(float(r[name]) for r in rows if r["kind"] == "proxy")
        value = float(case[name])
        print(name, "limit", limit, "lost controls", sum(float(r[name]) <= limit for r in controls),
              "of", len(controls), "disputed", value, "flag", value <= limit)
    turns = [float(case[f"field{i}"]) for i in range(1, 6)]
    net = sum(turns)
    head = sum(float(case[f"head{i}"]) for i in range(1, 6))
    sparse = float(case["sparse"])
    passed = (float(case["projection"]) >= .2 and float(case["tilt_fraction"]) <= .01
              and float(case["step_deg"]) < 90 and abs(net) >= 10
              and min(x*math.copysign(1, net) for x in turns) >= 1
              and abs(abs(net)-abs(head)) <= .5 and abs(net-sparse) <= .1)
    print("field, heading, sparse", net, head, sparse, "passes turn check", passed)


def grid(rows, root):
    """Use the original search marks locally. No marks are stored in either CSV."""
    from ascent_grid import NS, marks, shared, window
    clicks = marks(root)
    for tag, (other, offset) in PAIR.items():
        selected = []
        for r in rows:
            if r["tag"] != tag or not shallow(r) or int(r["room_s"]) <= 190:
                continue
            if not r["other_m"] or float(r["other_m"]) < 30:
                continue
            now = int(r["time_s"])*NS
            shift = offset*10_000_000
            x = window(clicks[other], now+shift-5*NS, 20)
            if sum(NS//4 <= y-x0 <= 3*NS//2 for x0, y in zip(x, x[1:])) < 8:
                continue
            if not shared(x, window(clicks[tag], now, 60)+shift):
                selected.append(r)
        print("recipient", tag, "flat", sum(map(flat, selected)), "of", len(selected))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, help="root with 14 pinned S06 files")
    parser.add_argument("--grid", type=Path, help="root with S429C/clall.txt")
    args = parser.parse_args()
    sys.path.insert(0, str(HERE))
    if args.verify:
        for file, values in zip((MINUTES, MOTION), derive(args.verify)):
            verify(file, values)
    data = get(MINUTES)
    pressure(data)
    motion(get(MOTION), data)
    if args.grid:
        grid(data, args.grid)
