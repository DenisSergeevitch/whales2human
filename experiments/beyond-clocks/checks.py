"""Attempts to break the score of beyond.py. checks.py D 1 and 2   named in the plan;  checks.py D 3 and 4   chosen after the score"""
import sys
from collections import defaultdict
from itertools import combinations, permutations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beyond as b  # noqa: E402

D, rng = sys.argv[1], np.random.default_rng(5)
seas = b.load(D)


def show(name, seas, keep=lambda s, c: True, col=3):
    x, block = np.concatenate([s.rivals() for s in seas]), np.array([c[0] for s in seas for c in s.cases])
    k = np.array([keep(s, c) for s in seas for c in s.cases], bool) & ~np.isnan(x[:, col])
    t = b.tell(x[k, 0] - x[k, col], block[k])
    print(f"   {name}: {t[3]} pairs, {t[4]} blocks, together {100 * x[k, 0].mean():.0f}, expected {100 * x[k, col].mean():.0f}, left {t[0]:+.1f} ({t[1]:+.1f} to {t[2]:+.1f})", flush=True)
    return t


def ends(s, c):
    _, a, i, w, j = c
    return s.start[a][i] + s.length[a][i], s.start[w][j] + s.length[w][j]


if sys.argv[2] == "1":
    print("NAMED IN THE PLAN. What is left beyond the own dives of the same hours, in 100 pairs")
    show("the score", seas)
    for h in (1.5, 2, 6):
        b.HOURS = h
        show(f"own dives begun within {h:g} hours", seas)
    b.HOURS = 3
    names = sorted({c[0] for s in seas for c in s.cases})
    got = []
    for n in names:
        x, block = np.concatenate([s.rivals() for s in seas]), np.array([c[0] for s in seas for c in s.cases])
        k = (block != n) & ~np.isnan(x[:, 3])
        got.append((b.tell(x[k, 0] - x[k, 3], block[k])[:3], n))
    print("   without one block: " + "; ".join(f"{n} {g[0]:+.1f} ({g[1]:+.1f} to {g[2]:+.1f})" for g, n in got))
    show("the later one still below when the first one left", seas, lambda s, c: max(s.start[c[1]][c[2]], s.start[c[3]][c[4]]) < min(ends(s, c)))
elif sys.argv[2] == "2":
    real = np.concatenate([s.rivals()[:, 0] for s in seas]).mean()
    for hours in (3, 6):
        null = []
        for _ in range(1500):
            n = 0
            for s in seas:                                                  # each whale's lengths change places within blocks of some hours, each fitting before the next dive
                L = {}
                for t, x in s.length.items():
                    x, st = x.copy(), s.start[t]
                    room, bl = np.r_[np.diff(st), np.inf], np.floor(st / 60 / hours + rng.random()).astype(int)
                    for k in (np.flatnonzero(bl == v) for v in np.unique(bl)):
                        for _ in range(4 * len(k)):
                            i, j = rng.choice(k, 2)
                            if x[i] < room[j] and x[j] < room[i]:
                                x[i], x[j] = x[j], x[i]
                    L[t] = x
                n += sum(abs(s.start[a][i] + L[a][i] - s.start[w][j] - L[w][j]) <= 5 for _, a, i, w, j in s.cases)
            null.append(n / sum(len(s.cases) for s in seas))
        null = np.array(null)
        print(f"   lengths dealt anew within blocks of {hours} hours: together {100 * real:.1f}, dealt {100 * null.mean():.1f}, one-sided p {(1 + (null >= real - 1e-9).sum()) / 1501:.4f}", flush=True)
    print("   the companion's length taken from its next or last dive, its true start kept (what a cue that does not exist yet would give)")
    for step in (1, -1):
        hit, chance = [], []
        for s in seas:
            r = s.rivals()
            for (_, a, i, w, j), q in zip(s.cases, r):
                for (u, d), (v, e) in (((a, i), (w, j)), ((w, j), (a, i))):
                    if 0 <= e + step < len(s.length[v]) and not np.isnan(q[3]):
                        hit.append(abs(s.start[u][d] + s.length[u][d] - s.start[v][e] - s.length[v][e + step]) <= 5)
                        chance.append(q[3])
        print(f"      {'next' if step > 0 else 'last'} dive: {100 * np.mean(hit):.0f} in 100, expected {100 * np.mean(chance):.0f}, {len(hit)} cases")
elif sys.argv[2] == "3":
    print("CHOSEN AFTER THE SCORE")
    g = seas[1]
    first = min(v[0] for v in g.start.values())
    old, g.cases = g.cases, [(f"Gulf of California {int((g.start[a][i] - first) // 720)}", a, i, w, j) for _, a, i, w, j in g.cases]
    show("18 pairs of two whales had a block of their own by mistake; put into their half days", seas)
    show("   the four near whales so", [g])
    g.cases = [(f"Gulf of California {int((g.start[a][i] - first) // 1440)}", a, i, w, j) for _, a, i, w, j in old]
    show("   whole days", seas)
    g.cases = old
    x, names = np.concatenate([s.rivals() for s in seas]), np.array([c[0][:8] for s in seas for c in s.cases])
    k = ~np.isnan(x[:, 3])
    v = np.array([(x[k & (names == n), 0] - x[k & (names == n), 3]).mean() for n in np.unique(names[k])])
    h = b.student.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
    print(f"   every encounter alike, the four near whales as one: {len(v)} encounters, left {100 * v.mean():+.1f} ({100 * (v.mean() - h):+.1f} to {100 * (v.mean() + h):+.1f}), above 0 in {np.sum(v > 0)}")
    for near in (1, 2, 3, 5, 7.5, 10, 15):
        x = np.concatenate([s.rivals(near=near) for s in seas])
        k = ~np.isnan(x[:, 3])
        print(f"   ends within {near:g} min: together {100 * x[k, 0].mean():.1f}, expected {100 * x[k, 3].mean():.1f}, left {100 * (x[k, 0] - x[k, 3]).mean():+.1f}")
    s = seas[0]
    show("Dominica, the dives of all other dives of the day as stand-in", [s], col=2)
else:
    print("CHOSEN AFTER THE SCORE")
    sys.path.insert(0, str(b.HERE.parent / "far-depth"))
    import far_depth as f
    A, P = f.load(str(Path(D) / "GOC")), f.places(str(Path(D) / "GOC"))
    dive = {w: f.dives(*A[w])[:, :2] / 60 for w in f.APRIL + [f.MARCH]}
    dive = {w: v[v[:, 0] >= f.START / 60] for w, v in dive.items()}
    far = {}
    for name, low, high in (("under 3 km", 0, 3), ("3 to 20 km", 3, 20), ("over 20 km", 20, 1e9)):
        s = b.Sea("April", dive, [("April", x, y) for x, y in combinations(sorted(dive), 2)], {"other": dive[f.MARCH]})
        s.usual = lambda t: (np.array([30.]), np.array([1.]))
        s.cases = [(f"{int(s.start[c[1]][c[2]] // 720)}",) + c[1:] for c in s.cases if low <= f.km(P, c[1], c[3], 60 * s.start[c[1]][c[2]]) < high]
        far[name] = show(f"other whales of the Gulf of California, tagged at the same time, {name} apart", [s])
    g = seas[1]
    first, old = min(v[0] for v in g.start.values()), g.cases
    g.cases = [(f"{int((g.start[a][i] - first) // 720)}", a, i, w, j) for _, a, i, w, j in g.cases]
    near, away = show("the four near whales, in their four half days", [g]), far["3 to 20 km"]
    g.cases = old
    q = [((t[2] - t[1]) / 2 / b.student.ppf(.975, t[4] - 1), t[4] - 1) for t in (near, away)]
    df = (q[0][0] ** 2 + q[1][0] ** 2) ** 2 / sum(u ** 4 / n for u, n in q)
    h = b.student.ppf(.975, df) * (q[0][0] ** 2 + q[1][0] ** 2) ** .5
    print(f"   near less 3 to 20 km: {near[0] - away[0]:+.1f} ({near[0] - away[0] - h:+.1f} to {near[0] - away[0] + h:+.1f})")
    for w in g.dives:
        show(f"four near whales without {w}", [seas[0], b.Sea(g.name, {k: v for k, v in g.dives.items() if k != w}, [("Gulf of California", x, y) for x, y in combinations(sorted(set(g.dives) - {w}), 2)], g.strangers), seas[2]])
    for x, y in combinations(sorted(g.dives), 2):
        show(f"{x} and {y} only", [g], lambda s, c: {c[1], c[3]} == {x, y})
    print("   dives as deep as each other last as long as each other? Stand-in = what the whale's dives of that depth last, and the rest of another dive")
    deep = {}
    for w, (t, z) in A.items():
        if w in g.dives:
            deep[w] = np.array([z[(t >= 60 * u) & (t <= 60 * v)].max() for u, v in g.dives[w]])
    for s, k in ((g, deep),):
        L = {}
        for w in s.dives:
            q = np.polyfit(k[w], s.length[w], 1)
            L[w] = np.polyval(q, k[w])
            print(f"      {w}: minutes per 100 m {100 * q[0]:+.1f}, r {np.corrcoef(k[w], s.length[w])[0, 1]:+.2f}")
        hit, chance, block = [], [], []
        for c in s.cases:
            _, a, i, w, j = c
            n = [np.flatnonzero((np.arange(len(L[t])) != d) & (np.abs(s.start[t] - s.start[t][d]) <= 180)) for t, d in ((a, i), (w, j))]
            u, v = [L[t][d] + s.length[t][m] - L[t][m] for (t, d), m in zip(((a, i), (w, j)), n)]
            chance.append(np.mean(np.abs(s.start[a][i] - s.start[w][j] + u[:, None] - v) <= 5))
            hit.append(np.diff(ends(s, c)).__abs__()[0] <= 5)
            block.append(c[0])
        t = b.tell(np.array(hit, float) - chance, block)
        print(f"      four near whales, depth of the dive given: together {100 * np.mean(hit):.0f}, expected {100 * np.mean(chance):.0f}, left {t[0]:+.1f} ({t[1]:+.1f} to {t[2]:+.1f})")
    print("   after ending together, do they also leave together? next starts within 2 minutes, four near whales")
    n = defaultdict(list)
    for c in g.cases:
        _, a, i, w, j = c
        if i + 1 < len(g.start[a]) and j + 1 < len(g.start[w]):
            n[abs(np.diff(ends(g, c))[0]) <= 5].append(abs(g.start[a][i + 1] - g.start[w][j + 1]) <= 2)
    print("      " + ", ".join(f"{'ended together' if k else 'not'} {np.mean(v):.0%} of {len(v)}" for k, v in n.items()))
