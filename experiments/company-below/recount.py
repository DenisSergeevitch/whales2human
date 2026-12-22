"""Separate recount from the text of the plan and of T-1229, sharing no code with either scorer. recount.py clall.txt"""
import bisect
import collections
import random
import statistics
import sys

DAYS = [{"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}, {"sw14_119a": 0, "sw14_119b": 1870.17},
        {"sw15_061b": 0, "sw15_061c": 3833.84}, {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84, "sw15_078d": 3053.39},
        {"sw15_090a": 0, "sw15_090b": 1449.72}, {"sw15_091a": 0, "sw15_091b": 2011.47}, {"sw18_140a": 0, "sw18_140b": 2093.46},
        {"sw21_215a": 0, "sw21_215b": 13570.05}, {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
        {"pm10_222a": 44400, "pm10_222b": 45360}, {"pm10_228a": 36960, "pm10_228b": 43560}]
ALL = {t: o for d in DAYS for t, o in d.items()}
raw = collections.defaultdict(dict)
with open(sys.argv[1]) as f:
    for line in f:
        if line[-1:] and (p := line.split())[2][1:-1] in ALL and p[1] != '"tag"':
            raw[p[2][1:-1]].setdefault(float(p[1]), float("nan") if p[3] == "NA" else float(p[3]))


def twins(x, y):
    """times in x inside four gaps that y repeats to 2 ms, less than 2.5 s away"""
    out = set()
    for i in range(len(x) - 4):
        a, b = bisect.bisect_left(y, x[i] - 2.5), bisect.bisect_right(y, x[i] + 2.5)
        for j in range(a, min(b, len(y) - 4)):
            if all(abs((x[i + k + 1] - x[i + k]) - (y[j + k + 1] - y[j + k])) < .002 for k in range(4)) and abs(x[i] - y[j]) < 2.5:
                out.update(x[i:i + 5])
                break
    return sorted(out)


def together(a, b):
    """078a, b and c share a clock until 078c skips; after that c goes with d. Seconds of a's clock that are good."""
    if "sw15_078" not in a:
        return -1e9, 1e9, -1e9, 1e9
    pair = {a[-1], b[-1]}
    if "d" in pair and pair != {"c", "d"}:
        return None
    lim = (16376, 1e9) if "d" in pair else (0, 16316)
    return *(lim if a[-1] == "c" else (-1e9, 1e9)), *(lim if b[-1] == "c" else (-1e9, 1e9))


hunts, starts = {}, {}
for day in DAYS:
    click = {}
    for t in day:
        s = sorted(raw[t])
        gap = [9] + [b - a for a, b in zip(s, s[1:])] + [9]
        click[t] = [x for x, g, h in zip(s, gap, gap[1:]) if g > .2 and h > .2]
    for t in day:
        s, shared = click[t], []
        for o in day:
            if o != t and together(t, o) and t[:2] == "sw":
                shared += [x - day[t] for x in twins([x + day[t] for x in s], [x + day[o] for x in click[o]])]
        shared.sort()

        def near(x):
            k = bisect.bisect(shared, x)
            return any(abs(v - x) < 60 for v in shared[max(k - 1, 0):k + 1])
        cut = [0] + [i + 1 for i in range(len(s) - 1) if s[i + 1] - s[i] >= 480] + [len(s)]
        hunts[t], starts[t] = [], []
        for n, (a, b) in enumerate(zip(cut, cut[1:])):
            first, last = s[a], s[b - 1]
            deep = statistics.median(raw[t][x] for x in s[a:b]) >= 200
            quiet = 55200 - day[t] if t.startswith("sw02") else 0
            if deep and last - first >= 600 and (n or first >= 480) and first >= quiet and not near(first) and not near(last):
                starts[t].append(first)
                if n < len(cut) - 2:
                    hunts[t].append((first, last - first))
cases = []
for day in DAYS:
    for a in day:
        for b in day:
            lim = together(a, b)
            if a == b or not lim:
                continue
            for x in starts[b]:
                x2 = x + day[b] - day[a]
                k = [i for i, h in enumerate(hunts[a]) if h[0] <= x2]
                if k and lim[2] <= x <= lim[3] and lim[0] <= x2 <= lim[1] and x2 - hunts[a][k[-1]][0] >= 300:
                    cases.append((a, k[-1], x2 - hunts[a][k[-1]][0]))


def score(length, back=0):
    v = []
    for t, k, age in cases:
        age -= back
        rest = [x for i, x in enumerate(length[t]) if i != k and x > age + 10]
        if age >= 300 and length[t][k] > age + 10 and rest:
            v.append((length[t][k] - sum(rest) / len(rest)) / 60)
    return len(v), sum(v) / len(v)


true = {t: [h[1] for h in v] for t, v in hunts.items()}
random.seed(11)
for back in (0, 600):
    n, real = score(true, back)
    more = sum(score({t: random.sample(v, len(v)) for t, v in true.items()}, back)[1] >= real - 1e-9 for _ in range(4999))
    print(f"from {back // 60} min before the companion's start: {n} cases, {real:+.2f} min, p {(1 + more) / 5000:.3f}")


def ended(length, low, high):
    """hunts that end in a window around the companion's start, and the chance that they would"""
    seen = expected = 0
    for t, k, age in cases:
        a, b, own = max(age + low, 300), age + high, length[t][k]
        if a < b and own > a:
            seen += own <= b
            expected += sum(1 / sum(y >= x for y in length[t]) for x in length[t] if a < x <= min(b, own))
    return seen, expected


for low, high in ((-600, 0), (0, 600)):
    seen, expected = ended(true, low, high)
    print(f"{low // 60:+d} to {high // 60:+d} min: {seen} hunts ended against {expected:.1f}")
