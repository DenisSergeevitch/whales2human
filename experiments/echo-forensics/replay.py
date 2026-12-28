"""Replay the test scores of T-3791 from the tables in inputs/. Standard library and the program in tool/ only.

    cd experiments/echo-forensics/tool && cargo build --release && cd ../../..
    python3 -I experiments/echo-forensics/replay.py experiments/echo-forensics/tool/target/release/echo-forensics"""
import collections
import csv
import random
import statistics
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent / "inputs"
TOOL = str(Path(sys.argv[1]).resolve()) if len(sys.argv) > 1 else None
BED = [1687.63, 1677.27, 1627.08, 1670.99, 1633.92]  # depth of the five Bahamas hydrophones, m


def rows(name):
    return list(csv.DictReader(open(HERE / name)))


def track(options, lines):
    r = subprocess.run([TOOL, "track", *options], input="\n".join(lines), capture_output=True, text=True, check=True)
    return [[float(v) for v in x.split()] for x in r.stdout.splitlines()[2:]]


def bahamas():
    """One hydrophone, its echo only. True depth and distance come from arrival times at all five."""
    good = [r for r in rows("bahamas.csv") if float(r["p"]) < .01]
    near = sum(abs(float(r["delay_ms"]) - float(r["expected_ms"])) < 30 for r in good)
    groups = collections.defaultdict(list)
    for r in good:
        groups[int(r["whale"]), int(r["hydrophone"])].append(r)
    by = collections.defaultdict(list)
    for (whale, h), g in groups.items():
        g.sort(key=lambda r: float(r["t_s"]))
        out = track([f"depth={BED[h] + 5:.0f}", "far=16000", f"water={HERE / 'water-autec.txt'}"], [f"{float(r['t_s']):.0f} {float(r['delay_ms']):.0f} -" for r in g])
        for r, o in zip(g, out):
            z, d = float(r["depth_m"]), float(r["distance_m"])
            by[whale].append((o[1] - 5 <= z <= o[3] + 5, o[4] - 25 <= d <= o[6] + 25))
    share = [statistics.mean(statistics.mean(x[i] for x in v) for v in by.values()) for i in (0, 1)]
    print(f"1 Bahamas: {len(good)} of {len(rows('bahamas.csv'))} pieces with an echo, {len(by)} whales; echo within 30 ms of the expected {near / len(good):.0%}; true depth in the range {share[0]:.0%}, distance {share[1]:.0%} (asked 80%)")


def landers():
    """Delay and angle of the click must predict the angle of the echo."""
    groups = collections.defaultdict(list)
    for r in rows("landers.csv"):
        groups[r["track"]].append(r)
    span, true, day, wide, alone, first, click = [], [], [], [], [], [], []
    for g in groups.values():
        a = g[0]
        o = track([f"depth={a['recorder_depth_m']}", "far=8000", f"water={HERE / ('water-' + a['site'] + '.txt')}"], [f"{r['t_s']} {r['delay_ms']} - angle={float(a['click_angle']):.2f}:2" for r in g])
        m = [statistics.median(c) for c in zip(*o)]
        b = track([f"depth={a['recorder_depth_m']}", "far=8000", f"water={HERE / ('water-' + a['site'] + '.txt')}"], [f"{r['t_s']} {r['delay_ms']} -" for r in g])
        first.append((statistics.median(x[17] for x in b) - 2, statistics.median(x[18] for x in b) + 2)); click.append(float(a["click_angle"]))
        alone.append(statistics.median(x[14] for x in b) - statistics.median(x[13] for x in b))
        span.append((m[19] - 2, m[20] + 2)); true.append(float(a["echo_angle"])); day.append(a["file"].split(".")[1][:8]); wide.append(m[14] - m[13])
    inside = [lo <= t <= hi for (lo, hi), t in zip(span, true)]
    dice = random.Random(0)
    swapped = statistics.mean(statistics.mean(lo <= t <= hi for (lo, hi), t in zip(span, dice.sample(true, len(true)))) for _ in range(300))
    one = statistics.mean(lo <= t <= hi for (lo, hi), t in zip(first, click))
    none = statistics.mean(statistics.mean(lo <= t <= hi for (lo, hi), t in zip(first, dice.sample(click, len(click)))) for _ in range(300))
    print(f"2a Landers, delay alone: click angle in the range {one:.0%} (asked 80%), angles swapped {none:.0%}")
    days = statistics.mean(statistics.mean(i for i, d in zip(inside, day) if d == k) for k in set(day))
    print(f"2b Landers: {len(true)} tracks, {len(set(day))} days; echo angle in the range {statistics.mean(inside):.0%}, days equal {days:.0%} (asked 80%), angles swapped {swapped:.0%}; depth range {statistics.median(wide):.0f} m, without the click's angle {statistics.median(alone):.0f} m")


def meter():
    """Depth from the delay against the tag's depth meter, wearer's calls."""
    r = [x for x in rows("depth-meter.csv") if x["p"] and float(x["p"]) < .01 and float(x["meter_m"]) >= 10]
    ok = [abs(float(x["delay_as_recorder_depth_m"]) - float(x["meter_m"])) <= max(.1 * float(x["meter_m"]), 5) for x in r]
    print(f"3 Depth meter: {sum(ok)} of {len(ok)} within 10% or 5 m (second look, one whale)")


def recorder():
    """The delay in the clips against the pressure record of the tag that heard them, also for calls of another whale."""
    q = [x for x in rows("recorder-depth.csv") if x["joined"] == "1"]
    for name, k in (("the wearer", "1"), ("another whale", "0")):
        v = [float(x["delay_as_recorder_depth_m"]) / float(x["record_m"]) for x in q if x["wearer_calls"] == k]
        print(f"4 Clips credited to {name}: {len(v)}; delay gives the depth of the tag within 3% in {sum(abs(a - 1) <= .03 for a in v)}, a smaller depth in {sum(a < .97 for a in v)}, a larger one in {sum(a > 1.03 for a in v)}")


meter()
recorder()
if TOOL:
    bahamas()
    landers()
else:
    print("give the path of the program to replay tests 1 and 2")
