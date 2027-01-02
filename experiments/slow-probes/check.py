"""Recount paired differences from the per-lag record, standard library only."""
import sys
from collections import Counter, defaultdict
from pathlib import Path

scenes = "ref real full17 sea17 short17 full23 sea23 short23".split()
rows = defaultdict(dict)
natural = defaultdict(Counter)
for line in Path(sys.argv[1]).read_text().splitlines():
    if line.startswith("#"):
        if "natural B" in line:
            _, day, _, _, _, _, _, before, after, _, keep = line.split()
            natural[day].update(before=int(before), after=int(after), keep=int(keep))
        continue
    if line.startswith("date"):
        assert line.split()[3:] == scenes
        continue
    day, event, level, *masks = line.split()
    assert len(masks) == len(scenes)
    assert all(len(m) == 25 and set(m) <= set("01-") for m in masks)
    assert (event, level) not in rows[day]
    rows[day][event, level] = masks

effects = []
for day, data in rows.items():
    pairs = []
    events = []
    for i in range(len(data) // 2):
        for lag in zip(*data[str(i), "14"], *data[str(i), "20"]):
            if "-" in lag:
                assert set(lag) == {"-"}
                continue
            pairs.append(list(map(int, lag)))
            events.append(i)
    n = len(pairs)
    assert len(data) % 2 == 0 and n == natural[day]["keep"]
    print(day, "natural before/after", natural[day]["before"], natural[day]["after"],
          "paired", n, "excluded", len(data) // 2 * 25 - n)
    if not n:
        continue
    print("scene     weak misses (net loss pp)   strong misses (net loss pp)")
    for i, scene in enumerate(scenes):
        print(f"{scene:8}", end="")
        for j in (0, 8):
            misses = sum(1 - p[j+i] for p in pairs)
            delta = sum(p[j] - p[j+i] for p in pairs)
            print(f"     {misses:3d}/{n} ({100*delta/n:+6.2f})", end="")
        print()
    # Direct per-pair contrasts. The reference cancels.
    contrasts = []
    for i in (2, 3, 4):
        delta = sum((p[i] - p[i+3]) - (p[8+i] - p[11+i]) for p in pairs)
        contrasts.append(delta)
    full, sea, short = contrasts
    print("interaction pp (full, sea, short, full minus sea)",
          *(f"{v*100/n:+.2f}" for v in [full, sea, short, full-sea]))
    drops = []
    for omit in set(events):
        kept = [p for i, p in zip(events, pairs) if i != omit]
        if kept:
            drops.append(100 * sum(p[3]-p[6]-p[11]+p[14] for p in kept) / len(kept))
    if drops:
        print(f"omit one event, sea pp {min(drops):+.2f} to {max(drops):+.2f}")
    effects.append((n, sea))
if len(effects) != 2 or min(n for n, _ in effects) < 100:
    print("insufficient coverage")
elif all(20 * d >= n for n, d in effects):
    print("background prediction met")
else:
    print("background prediction failed")
