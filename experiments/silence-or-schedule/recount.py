"""Second count of silence_or_schedule.py from plan.md, with plain loops and no code shared with it or with T-1229.

recount.py D    needs only rdata, to read which Norwegian minutes are baseline
"""
import random
import sys
import warnings
from bisect import bisect_left, bisect_right
from statistics import median

D = sys.argv[1]
LOCAL = {"sw02_254a": 40164, "sw02_254b": 37731, "sw02_254c": 38055}
SETS = [
    ("sw02_254", LOCAL),
    ("sw14_119", {"sw14_119a": 0, "sw14_119b": 1870.17}),
    ("sw15_061", {"sw15_061b": 0, "sw15_061c": 3833.84}),
    ("sw15_078", {"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84}),
    ("sw15_078", {"sw15_078c": 2466.84, "sw15_078d": 3053.39}),
    ("sw15_090", {"sw15_090a": 0, "sw15_090b": 1449.72}),
    ("sw15_091", {"sw15_091a": 0, "sw15_091b": 2011.47}),
    ("sw18_140", {"sw18_140a": 0, "sw18_140b": 2093.46}),
    ("sw21_215", {"sw21_215a": 0, "sw21_215b": 13570.05}),
    ("sw19_241", {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}),
    ("sw17_186", {"sw17_186a": 1499274231.0, "sw17_186b": 1499296138.0}),
]


def clicks():
    want, raw = {t for _, g in SETS for t in g}, {}
    with open(D + "/clall.txt") as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            tag = tag[1:-1]
            if tag in want:
                raw.setdefault(tag, {}).setdefault(float(t), float(z))
    return {k: sorted(v.items()) for k, v in raw.items()}


def minutes():
    import rdata
    warnings.filterwarnings("ignore")
    old = rdata.read_rda(D + "/Manuscript_mtab_etab.Rd")["mtab"]
    new = rdata.read_rda(D + "/Supplementary_data.Rdata")
    rows = {}
    for tag, t, x in zip(old["Tag_ID"], old["Start_UTC"], old["Session"]):
        rows.setdefault(str(tag), []).append((float(t), str(x) == "Baseline"))
    for tag, t, x in zip(new["mtab"]["ind"], new["mtab"]["datetime"], new["fitBool_baseline"]):
        rows.setdefault(str(tag), []).append((float(t), bool(x)))
    return rows


def dives(c):
    """Usual clicks, and complete hunting dives as (start, end)."""
    t = [x for x, _ in c]
    use = [(x, z) for k, (x, z) in enumerate(c)
           if (k == 0 or x - t[k - 1] > .2) and (k == len(c) - 1 or t[k + 1] - x > .2)]
    runs = [[use[0]]]
    for a, b in zip(use, use[1:]):
        if b[0] - a[0] >= 480:
            runs.append([])
        runs[-1].append(b)
    out = []
    for k, r in enumerate(runs):
        whole = k < len(runs) - 1 and (k > 0 or r[0][0] >= 480)
        if whole and r[-1][0] - r[0][0] >= 600 and median(z for _, z in r) >= 200:
            out.append((r[0][0], r[-1][0]))
    return [x for x, _ in use], out


def twice(x, y):
    """Times in x of five clicks in a row that y repeats: gaps within 2 ms, start within 2.5 s."""
    hits = []
    for i in range(len(x) - 4):
        for j in range(bisect_left(y, x[i] - 2.5), min(bisect_right(y, x[i] + 2.5), len(y) - 4)):
            if all(abs((x[i + q + 1] - x[i + q]) - (y[j + q + 1] - y[j + q])) < .002 for q in range(4)):
                hits += x[i:i + 5]
                break
    return sorted(set(hits))


def close(x, hits):
    k = bisect_left(hits, x)
    return any(abs(x - h) < 60 for h in hits[max(k - 1, 0):k + 1])


def span(date, group, tag, a, b):
    if tag != "sw15_078c":
        return True
    return b <= 16316 if "sw15_078a" in group else a >= 16376


raw, base = clicks(), minutes()
found = {k: dives(v) for k, v in raw.items()}
kept, sure = {}, {}  # sure: dives that do not begin beside a shared click either
for tag, (use, ds) in found.items():
    doubt = []
    for date, g in SETS:
        if tag in g and date != "sw02_254":
            for other in g:
                if other != tag:
                    shift = g[other] - g[tag]
                    hits = twice(use, [x + shift for x in found[other][0]])
                    ds = [d for d in ds if not close(d[1], hits)]
                    doubt.append(hits)
    if tag in LOCAL:
        ds = [d for d in ds if d[0] + LOCAL[tag] >= 15 * 3600 + 20 * 60]
    if tag[:4] in ("sw17", "sw19"):
        o = next(g[tag] for _, g in SETS if tag in g)
        ds = [d for d in ds if all(ok for t, ok in base[tag] if d[0] - 60 < t - o < d[1])]
    kept[tag] = ds
    sure[tag] = [d for d in ds if not any(close(d[0], hits) for hits in doubt)]


def tally(name, length, low=180, high=900):
    """length[tag][k] is the length given to dive k. Companions keep their true dives."""
    before = after = eb = ea = 0
    for date, g in SETS:
        if date not in name:
            continue
        for a in g:
            pool = length[a]
            if len(pool) < 2:
                continue
            for b in g:
                for k, (s, _) in enumerate(kept[a]):
                    for p, e in kept[b] if b != a else []:
                        lag = s + g[a] - p - g[b]
                        if not low <= lag < high or not span(date, g, a, *kept[a][k]) or not span(date, g, b, p, e):
                            continue
                        stop = e + g[b] - s - g[a]
                        for q, x in enumerate(pool):
                            if stop - 600 <= x < stop + 600:
                                share = 1 / sum(y >= x for y in pool) if pool[k] >= x else 0
                                if x < stop:
                                    before, eb = before + (q == k), eb + share
                                else:
                                    after, ea = after + (q == k), ea + share
    return before, eb, after, ea


true = {t: [b - a for a, b in ds] for t, ds in kept.items()}
random.seed(4)
reused = [d for d, _ in SETS if d not in ("sw19_241", "sw17_186")]
for label, name in (("near pairs", reused + ["sw19_241"]), ("reused dates", reused), ("new near pair", ["sw19_241"]),
                    ("far pair", ["sw17_186"])):
    b, eb, a, ea = tally(name, true)
    worse = [0] * 4
    real = (b - eb, a - ea, b - eb + a - ea, a - ea - b + eb)
    for _ in range(1999):
        w = tally(name, {t: random.sample(x, len(x)) for t, x in true.items()})
        x, y = w[0] - w[1], w[2] - w[3]
        worse = [n + (v >= r - 1e-9) for n, v, r in zip(worse, (x, y, x + y, y - x), real)]
    print(f"{label:14s} before {b} vs {eb:.2f}  after {a} vs {ea:.2f}  p before, after, both, after-before:",
          *(f"{(1 + n) / 2000:.3f}" for n in worse))
print("reused dates, began 0-3 min later: before %d vs %.2f, after %d vs %.2f" % tally(reused, true, 0, 180))
kept = sure
true = {t: [b - a for a, b in ds] for t, ds in kept.items()}
print("without dives that begin beside a shared click")
for label, name in (("near pairs", reused + ["sw19_241"]), ("reused dates", reused), ("new near pair", ["sw19_241"])):
    print(f"  {label}: before %d vs %.2f, after %d vs %.2f" % tally(name, true))
print("  reused dates, began 0-3 min later: before %d vs %.2f, after %d vs %.2f" % tally(reused, true, 0, 180))
