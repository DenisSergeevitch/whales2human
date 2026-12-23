"""Independent FFmpeg coverage check for #988. Pass DIR [--sets OUTPUT.json]."""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from may_arrival_check import S, TICK, classes, energy, intervals, load, sample


def key(c):
    return f"{c.file}:{c.line}"


def decode(folder, sheet, status, collisions, scores, shifts):
    if not sheet or sheet[0].role < 0:
        return
    path = folder / "S04" / (sheet[0].file + ".flac")
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                                   "-f", "s16le", "-"])
    x = np.frombuffer(raw, dtype="<i2")
    marks = [(sample(t), c.line, i) for c in sheet for i, t in enumerate(c.times, 1)]
    for c in sheet:
        pts = list(map(sample, c.times[:3]))
        if len(pts) < 3 or pts[0] < 2400 or max(pts[-1], pts[0]+1800)+600 >= len(x):
            status[c] = "missing"
            continue
        if not all(x[t-600:t+601].any() for t in pts):
            status[c] = "zero"
            continue
        hits = [(i, line, j, y-t) for i, t in enumerate(pts, 1) for y, line, j in marks
                if (line, j) != (c.line, i) and abs(y-t) <= 1200]
        if hits:
            status[c] = "collision"
            collisions[c] = hits
            continue
        powers = np.array([energy(x, t) for t in pts])
        scale = powers.max(axis=1)
        scores[c] = powers / scale[:, None]
        for delta in (-1800, 1800):
            t = pts[0] + delta
            ctrl = np.minimum(energy(x, t)/scale[0], scores[c][1:].min(axis=0))
            near = any(abs(y-t) <= 600 for y, _, _ in marks)
            shifts.append((c, delta, float(ctrl.max()), near))


def wide(xs):
    return bool(xs) and max(xs)-min(xs) > 120


def audit(folder, output, details):
    assert not wide([0, 120]) and wide([-120, 1])
    sheets, files = load(folder)
    pairs = []
    for w, _, b in intervals(sheets, files):
        if b:
            cues = [a for a in sheets[w.file] if a.role == 0 and 0 <= b.first-a.first < S]
            if cues:
                pairs.append((cues[-1], b))
    assert len(pairs) == 53
    status, collisions, scores, shifts = {}, {}, {}, []
    for f in files:
        decode(folder, sheets[f], status, collisions, scores, shifts)
    cal = sorted(s for c, _, s, _ in shifts if c.file.startswith("sw140"))
    assert len(cal) == 604
    floor = max(.05, cal[(95*len(cal)-1)//100])
    print("floor", floor)
    assert set(status.values()) <= {"collision"}  # all three raw windows present and nonzero
    passing = {key(c): reason for c, reason in status.items()}
    best, seconds, limits, blockers = {}, {}, {}, {}
    spans, disjoint = {}, set()
    for c, power in scores.items():
        sets = [set(np.flatnonzero(z > floor).tolist()) for z in power]
        spans[c] = [int(max(z)-min(z)) for z in sets]
        if any(sets[u].isdisjoint(sets[v]) for u, v in ((0, 1), (1, 2), (0, 2))):
            disjoint.add(c)
        common = sorted(set.intersection(*sets))
        passing[key(c)] = [i-585 for i in common]
        bottleneck = power.min(axis=0)
        order = sorted(range(1171), key=lambda i: -bottleneck[i])
        i = order[0]
        j = next(k for k in order if abs(k-i) > 120)
        assert bool(common) == (i in common)
        assert (j in common) == any(abs(k-i) > 120 for k in common)
        best[c] = sample(c.first)+i-585
        seconds[c] = (float(bottleneck[j]), j-585)
        status[c] = "none" if not common else "two" if j in common else "one"
        blockers[c] = tuple(j for j, z in enumerate(sets, 1) if not wide(z))
        limits[c] = ("wide" if wide(common) else
                     "individual" if blockers[c] else "intersection")
        if status[c] == "one" and limits[c] == "wide":
            print("separated without winner", key(c), "min/best/max", common[0]-585, i-585,
                  common[-1]-585, "in target pairs", any(c in p for p in pairs))
    if output:
        output.write_text(json.dumps(passing, sort_keys=True) + "\n")
    for day in ("sw140", "sw143"):
        group = [(a, b) for a, b in pairs if a.file.startswith(day)]
        print(day, "raw / picks", Counter(status[c] for c in status if c.file.startswith(day)))
        print("all eligible", Counter((status[c], limits[c]) for c in scores if c.file.startswith(day)))
        print("decoys (near mark, accepted)",
              Counter((hit, score > floor) for c, _, score, hit in shifts if c.file.startswith(day)))
        print("maximum of minimum individual spans",
              max(min(v) for c, v in spans.items() if c.file.startswith(day)))
        print("first click blocked in", sum(any(i == 1 for c in p
              for i, *_ in collisions.get(c, [])) for p in group))
        missing = [c for p in group if not any(c in collisions for c in p)
                   for c in p if status[c] == "none"]
        print("disjoint among empty", sum(c in disjoint for c in missing), len(missing))
        print("role matrix", Counter((status[a], status[b]) for a, b in group))
        stages = ("collision", "none", "two", "one")
        print("pair partition", Counter(next(s for s in stages if s in (status[a], status[b]))
                                        for a, b in group))
        for i in (0, 1):
            print("role", i, Counter((status[p[i]], limits.get(p[i])) for p in group))
        complete = [p for p in group if all(status[c] in ("one", "two") for c in p)]
        single = [p for p in complete if all(status[c] == "one" for c in p)]
        print("complete / single / agree", len(complete), len(single), sum(
            classes((best[b]-best[a])*TICK) == classes(b.first-a.first) for a, b in complete))
        combinations = differences = 0
        for a, b in single:
            delta = sample(b.first)-sample(a.first)
            grid = np.subtract.outer(passing[key(b)], passing[key(a)]) + delta
            combinations += grid.size
            differences += sum(classes(int(v)*TICK) != classes(b.first-a.first)
                               for v in grid.flat)
        print("single pair grid / disagreements", combinations, differences)
        print("maximum joint and individual spans", max(
              max(passing[key(c)])-min(passing[key(c)]) for p in single for c in p),
              max(max(spans[c]) for p in single for c in p))
        print("single limits", Counter(limits[c] for p in single for c in p))
        print("individual blockers", Counter(blockers[c] for p in single for c in p))
        print("passing offsets across pairs",
              sum(len(passing[key(c)]) for p in group for c in p if c in scores))
        print("closest starts", min(((b.first-a.first)/S, key(a), key(b)) for a, b in group))
        print("nearest rival", max((seconds[c], key(c)) for p in single for c in p))
        if details:
            for a, b in group:
                print(key(a), key(b), *(collisions.get(c, status[c]) for c in (a, b)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--sets", type=Path)
    cli.add_argument("--rows", action="store_true")
    args = cli.parse_args()
    audit(args.folder, args.sets, args.rows)
