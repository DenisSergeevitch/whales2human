"""The same question without a model and sharing no code. recount.py clall.txt

Seconds of buzzing starts in the 300 s before each estimated leaving, against the mean over the other moments of the same rest (more than 2 min up)."""
import random
import statistics
import sys

CLOCK = {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91, "sw18_140a": 0, "sw18_140b": 2093.46, "sw21_215a": 0, "sw21_215b": 13570.05}
rows = {k: {} for k in CLOCK}
with open(sys.argv[1]) as f:
    next(f)
    for text in f:
        _, s, tag, z = text.split()
        tag = tag.strip('"')
        if tag in rows:
            rows[tag].setdefault(float(s) + CLOCK[tag], None if z == "NA" else float(z))
start, rests, span = {}, {}, {}
for k, r in rows.items():
    t = sorted(r)
    span[k] = t[0], t[-1]
    run, start[k], last = [t[0]], [], -9e9
    for a, b in zip(t, t[1:] + [9e9]):                       # buzzes: eleven clicks or more, each under 0.1 s after the one before
        if b - a < .1:
            run.append(b)
            continue
        if len(run) >= 11:
            if run[0] - last >= 1:
                start[k].append(run[0])
            last = run[-1]
        run = [b]
    slow = [b for a, b, c in zip([-9e9] + t, t, t[1:] + [9e9]) if b - a > .2 and c - b > .2]
    dive, dives = [slow[0]], []
    for a, b in zip(slow, slow[1:] + [9e9]):
        if b - a >= 480:
            deep = [r[x] for x in dive if r[x] is not None]
            if dive[-1] - dive[0] >= 600 and deep and statistics.median(deep) >= 200:
                dives.append(dive)
            dive = []
        dive.append(b)
    rests[k] = []
    for a, b in zip(dives, dives[1:]):
        z0, z1 = r[a[-1]], next((r[x] for x in t if x >= b[0] and r[x] is not None), None)
        if z0 is not None and z1 is not None:
            up, go = a[-1] + z0 / 1.2, b[0] - z1 / 1.2
            if 120 <= go - up <= 3600:
                rests[k].append((up, go))


def heard(b, at, s):
    lo, hi = span[b]
    at = lo + (at - s - lo) % (hi - lo)
    return sum(at - 300 <= x < at for x in start[b])


def total(slide):
    d = []
    for a in rests:
        for b in rests:
            if a != b and a[:8] == b[:8]:
                for up, go in rests[a]:
                    if span[b][0] + 300 <= up and go <= span[b][1]:
                        rest = [heard(b, up + 120 + 20 * i, slide[b]) for i in range(int((go - up - 120) // 20))]
                        if rest:
                            d.append(heard(b, go, slide[b]) - sum(rest) / len(rest))
    return sum(d) / len(d), len(d)


random.seed(1)
real, n = total(dict.fromkeys(rests, 0))
null = [total({b: random.uniform(1200, span[b][1] - span[b][0] - 1200) for b in rests})[0] for _ in range(999)]
print(f"{n} leavings beside a companion's record: {real:+.2f} buzzes more in the five minutes before leaving than at other moments of the rest; slid {statistics.mean(null):+.2f} (90% {sorted(null)[49]:+.2f} to {sorted(null)[949]:+.2f}), p {(1 + sum(v >= real for v in null)) / 1000:.3f}")
