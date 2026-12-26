"""Fresh review of T-2790: the main count written again from plan.md alone,
before reading apart.py, check.py or after.py. Standard library only.
python3 -I experiments/two-dialects/review.py FOLDER
"""
import csv, os, random, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

FOLDER = sys.argv[1]
PLACES = ["SCB_H", "SCB_N", "SCB_M", "SCB_P", "SCB_T"]


def load(place, kind):
    out, twice = {}, 0
    with open(os.path.join(FOLDER, f"{place}_{kind}.csv"), newline="") as f:
        rows = csv.reader(f)
        next(rows)
        for stamp, minutes in rows:
            t = datetime.strptime(stamp[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            sec = int(t.timestamp())
            assert sec % 3600 == 0, stamp
            twice += sec // 3600 in out
            out[sec // 3600] = float(minutes)
    return out, twice


def join(hours, gap=24):
    runs = []
    for h in sorted(hours):
        if runs and h - runs[-1][-1] <= gap:
            runs[-1].append(h)
        else:
            runs.append([h])
    return runs


def mean(x):
    return sum(x) / len(x)


def score(windows, A, rec, least=24, far=(7, 28), move=0):
    """windows: list of hour lists. Returns (index, heard, expected) of the used ones."""
    used, thin, few = [], 0, 0
    for i, w in enumerate(windows):
        if len(w) < least:
            thin += 1
            continue
        side = []
        for sign in (-1, 1):
            got = []
            for d in range(far[0], far[1] + 1):
                s = [h + sign * 24 * d for h in w]
                if all(h in rec for h in s):
                    got.append(any(h in A for h in s))
            side.append(got)
        if min(map(len, side)) < 5:
            few += 1
            continue
        now = [h + 24 * move for h in w]
        if move and not all(h in rec for h in now):
            continue
        used.append((i, int(any(h in A for h in now)), mean([mean(side[0]), mean(side[1])])))
    return used, thin, few


def spread(rows, days=28, n=1000, seed=7):
    """rows: (block key, heard, expected)"""
    blocks = defaultdict(lambda: [0, 0.0])
    for k, a, e in rows:
        blocks[k][0] += a
        blocks[k][1] += e
    b, rng, r = list(blocks.values()), random.Random(seed), []
    for _ in range(n):
        pick = [b[rng.randrange(len(b))] for _ in b]
        e = sum(x[1] for x in pick)
        if e > 0:
            r.append(sum(x[0] for x in pick) / e)
    r.sort()
    return r[int(.025 * len(r))], r[int(.975 * len(r)) - 1], len(b)


def line(name, rows, days=28):
    a, e = sum(r[1] for r in rows), sum(r[2] for r in rows)
    lo, hi, n = spread(rows)
    print(f"{name:52s} visits {len(rows):3d}  heard {a:3d}  expected {e:6.2f}  ratio {a / e if e else float('nan'):.3f}  ({lo:.2f} to {hi:.2f}, {n} blocks)")
    return a, e


main, table = [], defaultdict(list)
total = thin = few = mixed = bhours = 0
support = []
overlap_hours = Counter()
for p in PLACES:
    a, da = load(p, "LoA")
    b, db = load(p, "LoB")
    rec = set(a) & set(b)
    print(p, "hours A file", len(a), "B file", len(b), "both", len(rec), "repeated rows", da, db)
    A = {h for h in rec if a[h] > 0}
    B = {h for h in rec if b[h] > 0}
    bhours += len(B)
    mixed += len(A & B)
    near = {h + k for h in B for k in (-1, 0, 1)}
    V = join(B)
    total += len(V)
    W, IN, BEF, AFT, LONG = [], [], [], [], []
    for v in V:
        w = sorted({h + k for h in v for k in range(-24, 25)} & rec)
        W.append([h for h in w if h not in near])
        IN.append([h for h in w if h in near])
        BEF.append([h for h in range(v[0] - 24, v[0]) if h in rec and h not in near])
        AFT.append([h for h in range(v[-1] + 1, v[-1] + 25) if h in rec and h not in near])
    u, t, f = score(W, A, rec)
    thin += t
    few += f
    key = lambda i: (p, V[i][0] // (24 * 28))
    Aruns = join(A)
    which = {h: (p, k) for k, r in enumerate(Aruns) for h in r}
    for i, x, e in u:
        row = (key(i), x, e)
        main.append(row)
        table["SCB_H" if p == "SCB_H" else "other four"].append(row)
        table["place " + p].append(row)
        year = datetime.fromtimestamp(V[i][0] * 3600, timezone.utc).year
        table[f"year {year}"].append(row)
        table["10+ minutes" if sum(b[h] for h in V[i]) >= 10 else "under 10 minutes"].append(row)
        inside_a = any(h in A for h in IN[i])
        table["A also inside B's hours" if inside_a else "no A inside B's hours (test side only)"].append(row)
        if x:
            hs = [h for h in W[i] if h in A]
            support.append((p, i, frozenset(which[h] for h in hs), sum(a[h] for h in hs), len(hs)))
            for h in hs:
                overlap_hours[(p, h)] += 1
    for name, X, least in (("inside", IN, 1), ("before", BEF, 12), ("after", AFT, 12)):
        for i, x, e in score(X, A, rec, least)[0]:
            table[name].append((key(i), x, e))
    for m in (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6):
        for i, x, e in score(W, A, rec, move=m)[0]:
            table[f"moved {m:+d} days"].append((key(i), x, e))
            if 2 <= abs(m) <= 4:
                table["moved 2 to 4 days"].append((key(i), x, e))

print()
print("B visits", total, "too few hours", thin, "too few shifts", few, "used", len(main))
print("B hours", bhours, "of them with A", mixed)
line("MAIN", main)
for k in ["SCB_H", "other four"] + ["place " + p for p in PLACES] + ["moved 2 to 4 days"] + \
        [k for k in table if k.startswith("moved ") and k.endswith("days") and k != "moved 2 to 4 days"] + \
        ["inside", "before", "after", "10+ minutes", "under 10 minutes",
         "A also inside B's hours", "no A inside B's hours (test side only)"] + \
        sorted(k for k in table if k.startswith("year")):
    line(k, table[k])

print()
print("Is one A visit counted for several B visits?")
runs = Counter(r for s in support for r in s[2])
print("  B visits with A around", len(support), "; different A visits behind them", len(runs),
      "; A visits used for two or more B visits", sum(c > 1 for c in runs.values()))
print("  A hours inside two windows", sum(c > 1 for c in overlap_hours.values()), "of", len(overlap_hours))
print("  B visits whose A is one single hour", sum(s[4] == 1 for s in support),
      "; one single minute in all", sum(s[3] <= 1 for s in support))

# Looks chosen by the reviewer after the result was known.
print()
print("Chosen after the result")
store = {}
for p in PLACES:
    a, _ = load(p, "LoA")
    b, _ = load(p, "LoB")
    store[p] = (set(a), {h for h in a if a[h] > 0}, {h for h in b if b[h] > 0})


def look(name, far=(7, 28), move=0, drop=False, beside=1, both=True):
    """drop: after the window is moved, leave out the hours that are B's own or up to `beside` hours from them.
    both: leave the same clock hours out of the comparison days too. Corrected on 25 December 2026 after a review by
    @DenisSergeevitch and a recount by @GusevV1987; the first version did it on the observed side only (both=False)."""
    rows = []
    for p in PLACES:
        rec, A, B = store[p]
        near = {h + k for h in B for k in (-1, 0, 1)}
        out = {h + k for h in B for k in range(-beside, beside + 1)}
        for v in join(B):
            w = sorted(({h + k for h in v for k in range(-24, 25)} & rec) - near)
            now = [h + 24 * move for h in w]
            if len(w) < 24 or any(h not in rec for h in now):
                continue
            kept = [h for h in w if not (drop and h + 24 * move in out)]
            use = kept if both else w
            side = [[any(h + s * 24 * d in A for h in use) for d in range(far[0], far[1] + 1)
                     if all(h + s * 24 * d in rec for h in w)] for s in (-1, 1)]
            if min(map(len, side)) < 5:
                continue
            rows.append(((p, v[0] // (24 * 28)), int(any(h + 24 * move in A for h in kept)),
                         mean([mean(side[0]), mean(side[1])]), (p, v[0])))
    line(name, [r[:3] for r in rows])
    return rows


def against(name, one, two, n=1000, seed=7):
    """ratio of `one` less ratio of `two` on the visits that both use, whole blocks drawn together"""
    y, blocks = {r[3]: r for r in two}, defaultdict(lambda: [0, 0, 0, 0])
    for k, a, e, i in one:
        if i in y:
            blocks[k] = [q + z for q, z in zip(blocks[k], (a, e, y[i][1], y[i][2]))]
    f = lambda b: (lambda t: t[0] / t[1] - t[2] / t[3])([sum(x) for x in zip(*b)])
    b, rng = list(blocks.values()), random.Random(seed)
    v = sorted(f([b[rng.randrange(len(b))] for _ in b]) for _ in range(n))
    print(f"{name:52s} ratio higher by {f(b):+.2f} ({v[int(.025 * n)]:+.2f} to {v[int(.975 * n) - 1]:+.2f})")


visit = look("main again")
look("compared with 2 to 6 days away", far=(2, 6))
look("compared with 3 to 7 days away", far=(3, 7))
look("compared with 14 to 28 days away", far=(14, 28))
for m in (-1, 1):
    look(f"one day off ({m:+d})", move=m)
    look(f"  first version, B's hours out on one side only", move=m, drop=True, both=False)
    beside = look(f"one day off ({m:+d}), B's own hours left out", move=m, drop=True)
    against("  against the visit itself", beside, visit)
    beside = look(f"  B's hours out, not the hour beside each", move=m, drop=True, beside=0)
    against("  against the visit itself", beside, visit)
e = sum(r[2] for r in main)
a = sum(r[1] for r in main)
years = [k for k in table if k.startswith("year")]
left = [(a - sum(r[1] for r in table[k])) / (e - sum(r[2] for r in table[k])) for k in years]
print(f"any one year left out: ratio {min(left):.2f} to {max(left):.2f}")
print("hours with A", sum(len(store[p][1]) for p in PLACES), "; with both labels", sum(len(store[p][1] & store[p][2]) for p in PLACES))
