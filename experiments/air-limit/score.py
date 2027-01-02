"""Does the air in the nose limit a run of hunting clicks? One measure, scored once. The rules are in plan.md.

    score.py test [SEEDS]
    score.py count CLALL.txt TAGS.txt     who qualifies, no result
    score.py score CLALL.txt TAGS.txt

NumPy. CLALL.txt and TAGS.txt are clall.txt and ListOfTagsUsed.txt of S429C, see SOURCES.md.
"""
import collections
import shlex
import sys

import numpy as np

DRAWS = 4000
DIVE_GAP, DIVE_CLICKS, DIVE_DEPTH = 480, 100, 250     # s, clicks, m: experiments/ascent-descent-click-pace/plan.md
FAST, PAUSE = 0.2, 5                                  # s: a gap below FAST is a buzz, a gap of PAUSE or more a pause
SHORTEST, SHORTER = 10, 5                             # clicks in a block; the lower floor is a check line and gives the spread
DOWN, EARLY = 0.85, 0.75                              # the way down ends at this share of the dive's greatest depth; the earlier end is a check line
BLOCKS, SPREAD = 20, 1.5                              # a tag needs this many blocks over this ratio of pressures
HALF, TIGHT = 0.5, 0.6                                # plan.md, "The verdict"
DAYS, PLACES = 15, 4


def read(clall, tags):
    """tag -> place, day, click times in order without repeats, depths"""
    meta = {}
    with open(tags) as f:
        next(f)
        for line in f:
            p = shlex.split(line)
            if len(p) >= 5:
                meta[p[1]] = p[2], f"{p[2]}:{p[3]}:{p[1].rstrip('abcdefghijklmnopqrstuvwxyz')}"
    T = collections.defaultdict(list)
    with open(clall) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            tag = tag.strip('"')
            if tag in meta and z != "NA":
                T[tag].append((float(t), float(z)))
    out = {}
    for tag, rows in T.items():
        a = np.array(sorted(rows))
        a = a[np.r_[True, np.diff(a[:, 0]) > 0]]
        out[tag] = *meta[tag], a[:, 0], a[:, 1]
    return out


def blocks(t, z, pause=PAUSE, shortest=SHORTEST, down=DOWN, metres=False):
    """one row for every block that lies between two pauses, in logs: pressure at its first click, place in the dive (that click's depth over the dive's greatest, or with metres the distance left to the greatest), air used (sum of the pressures at its clicks), clicks, seconds; then 1 if it starts on the way down"""
    out = []
    cut = np.flatnonzero(np.diff(t) >= DIVE_GAP) + 1
    for a, b in zip(np.r_[0, cut], np.r_[cut, len(t)]):
        if b - a >= DIVE_CLICKS and z[a:b].max() >= DIVE_DEPTH:
            td, zd = t[a:b], np.maximum(z[a:b], 1)
            p, gap = 1 + zd / 10, np.diff(td)
            edge = np.flatnonzero(np.diff(np.r_[0, (gap >= FAST) & (gap < pause), 0]))
            bottom = td[np.argmax(zd >= down * zd.max())]
            for i, j in zip(edge[::2], edge[1::2]):                            # clicks i to j of the dive
                after_pause = a > 0 if i == 0 else gap[i - 1] >= pause          # the dive's first block follows the time at the surface
                if j - i + 1 >= shortest and after_pause and j < b - a - 1 and gap[j] >= pause:
                    out.append(np.r_[np.log([p[i], max(zd.max() - zd[i], 1) if metres else zd[i] / zd.max(), p[i:j + 1].sum(), j - i + 1, td[j] - td[i]]), td[i] < bottom])
    return np.array(out).reshape(-1, 6)


def sums(T, keep, held, **how):
    """day -> what a straight-line fit needs from its tags (each tag's own means taken away first), blocks, tags; place of each day"""
    S, where = {}, {}
    for _, (place, day, t, z) in sorted(T.items()):
        r = blocks(t, z, **how)
        r = r[keep(r)]
        if len(r) >= BLOCKS and np.exp(np.subtract(*np.percentile(r[:, 0], [90, 10]))) >= SPREAD:
            r = r[:, :5] - r[:, :5].mean(0)
            X, Y = r[:, :1 + held], r[:, 2:]
            new = X.T @ X, X.T @ Y, (Y ** 2).sum(0), len(r), 1
            S[day] = [old + x for old, x in zip(S[day], new)] if day in S else list(new)
            where[day] = place
    return S, where


def fit(A, B, C, n, *_):
    """slopes on pressure of air used, clicks and seconds; the spread of each around its fit"""
    k = np.linalg.solve(A, B)
    return k[..., 0, :], np.sqrt((C - (k * B).sum(-2)) / np.asarray(n)[..., None])


def pooled(S, days):
    return fit(*(np.sum([S[d][i] for d in days], 0) for i in range(4)))


def measure(T, keep, held, rng, **how):
    """the fit over all days and its 95% intervals from DRAWS redraws of whole days"""
    S, where = sums(T, keep, held, **how)
    if len(S) < 2:
        return None
    days = sorted(S)
    parts = [np.array([S[d][i] for d in days]) for i in range(4)]
    draw = rng.integers(0, len(days), (DRAWS, len(days)))
    return S, where, pooled(S, days), [np.percentile(b, [2.5, 97.5], axis=0) for b in fit(*(x[draw].sum(1) for x in parts))]


def side(m):
    lo, hi = m[3][0][:, 0]
    return "above" if lo > HALF else "below zero" if hi < 0 else "same" if hi < HALF else "open"


def verdict(main, five, early):
    """plan.md, "The verdict": the voting line and its two check lines must fall on one side"""
    sides = {side(m) for m in (main, five, early)}
    if sides == {"above"}:
        return "NOT ONE AMOUNT OF AIR, the air used in a block grows with the pressure"
    if sides == {"below zero"}:
        return "LESS AIR AT DEPTH, neither reading"
    if sides != {"same"}:
        return "undecided"
    if main[3][0][1, 2] >= 0:
        return "THE SAME AIR AT EVERY PRESSURE, but blocks are no shorter in seconds: a habit kept in seconds is not excluded"
    if five[3][1][1, 0] < TIGHT:
        return "THE SAME AIR AT EVERY PRESSURE, and blocks pile up at one amount, as an air limit predicts"
    return "THE SAME AIR AT EVERY PRESSURE, but blocks end at any amount: a limit is not told from pauses that come sooner with pressure, with time into the dive or with the kind of dive"


def text(S, where, est, ci):
    (a, c, d), (wa, wc, _), (s, w) = *est, ci
    return (f"air used {a:+.2f} ({s[0, 0]:+.2f} to {s[1, 0]:+.2f}), its spread {wa:.2f} ({w[0, 0]:.2f} to {w[1, 0]:.2f}), clicks {c:+.2f} ({s[0, 1]:+.2f} to {s[1, 1]:+.2f}), their spread {wc:.2f}, "
            f"seconds {d:+.2f} ({s[0, 2]:+.2f} to {s[1, 2]:+.2f}); {sum(S[d][3] for d in S)} blocks, {sum(S[d][4] for d in S)} tags, {len(S)} days, {len(set(where.values()))} places")


def down(rows):
    return rows[:, 5] == 1


def everything(rows):
    return np.ones(len(rows), bool)


def vote(T, rng):
    """the voting line, its two check lines and the verdict"""
    three = measure(T, down, True, rng), measure(T, down, True, rng, shortest=SHORTER), measure(T, down, True, rng, down=EARLY)
    enough = all(m and len(m[0]) >= DAYS and len(set(m[1].values())) >= PLACES for m in three)
    return three, verdict(*three) if enough else "no verdict, too few days or places"


def report(name, T, keep, held, rng, **how):
    m = measure(T, keep, held, rng, **how)
    print(f"{name}: {text(*m)}" if m else f"{name}: fewer than two days qualify")


def score(T):
    rng = np.random.default_rng(1)
    name = "On the way down, place in the dive held fixed"
    (main, five, early), word = vote(T, rng)
    if not main:
        return print(f"{name}: {word}")
    print(f"{name}: {text(*main)}: {word}")
    for label, m in (f"blocks of {SHORTER} clicks or more", five), (f"the way down ends at {EARLY:.0%} of the greatest depth", early):
        print(f"{name}, {label}: {text(*m)}" if m else f"{name}, {label}: fewer than two days qualify")
    S, where = main[:2]
    places = sorted(set(where.values()))
    for label, days in [(p, [d for d in S if where[d] == p]) for p in places] + [(f"without {p}", [d for d in S if where[d] != p]) for p in places]:
        (air, clicks, seconds), (spread, *_) = pooled(S, days)
        print(f"    {label}: air used {air:+.2f}, its spread {spread:.2f}, clicks {clicks:+.2f}, seconds {seconds:+.2f}; {sum(S[d][3] for d in days)} blocks, {len(days)} days")
    one = [pooled(S, [d for d in S if d != x])[0][0] for x in S]
    print(f"    without any one day: air used from {min(one):+.2f} to {max(one):+.2f}")
    report("On the way down", T, down, False, rng)
    report("All blocks, place in the dive held fixed", T, everything, True, rng)
    report("All blocks", T, everything, False, rng)
    for pause in 3, 10:
        report(f"{name}, a pause is {pause} s or more", T, down, True, rng, pause=pause)
    report(f"{name}, blocks of 20 clicks or more", T, down, True, rng, shortest=20)
    report(f"{name}, the way down ends at 95% of the greatest depth", T, down, True, rng, down=.95)
    report("Added after scoring, README.md: on the way down, metres left to the greatest depth held fixed", T, down, True, rng, metres=True)


def together(S):
    """how closely start pressure and place in the dive go together inside a tag"""
    A = np.sum([s[0] for s in S.values()], 0)
    return A[0, 1] / np.sqrt(A[0, 0] * A[1, 1])


def count(T):
    print(f"{len(T)} tags listed and read, {len({v[1] for v in T.values()})} days, {len({v[0] for v in T.values()})} places, {sum(len(v[2]) for v in T.values())} clicks")
    for name, keep, how in ("on the way down", down, {}), (f"on the way down, blocks of {SHORTER} clicks or more", down, {"shortest": SHORTER}), (f"on the way down that ends at {EARLY:.0%}", down, {"down": EARLY}), ("all blocks", everything, {}):
        S, where = sums(T, keep, True, **how)
        print(f"{name}: {sum(s[3] for s in S.values())} blocks on {sum(s[4] for s in S.values())} tags, {len(S)} days; days by place {dict(sorted(collections.Counter(where.values()).items()))}; pressure and place go together with r = {together(S):.3f}")


WORLDS = {
    "air": "a block ends at a fixed amount of air, which differs by up to 30% between dives; one block in a few stops early at a whim",
    "volume": "the nose refills to a fixed volume, so a block ends after a fixed number of clicks at any depth",
    "free": "no limit, the whale pauses at a whim that depends on nothing",
    "near": "no limit, pauses come more often near the hunting depth, whatever the pressure there",
    "prey": "no limit, pauses come faster in exact proportion to the pressure",
    "squared": "no limit, pauses come faster as the square of the pressure, so most blocks are short",
    "clock": "no limit, a block lasts a regular time in seconds and the clicks slow with the distance to the hunting depth",
}


def world(kind, rng, dives=10):
    """click times and depths of one made-up whale of a kind in WORLDS"""
    t, z, now = [], [], 0.0
    for _ in range(dives):
        deep, first, rate, share = rng.uniform(700, 1000), rng.uniform(150, 250), rng.uniform(1, 1.5), rng.uniform(.7, 1.3)
        t1 = (deep - first) / rate
        t2 = t1 + 1500
        s, used, p0, began, lasts = 0.0, 0.0, None, 0.0, rng.gamma(8, 50 / 8)
        while True:
            depth = first + rate * s if s < t1 else deep * (1 - .15 * abs(np.sin((s - t1) / 110))) if s < t2 else deep - rate * (s - t2)
            if s > t2 and depth < deep / 2:
                break
            t.append(now + s)
            z.append(depth)
            p = 1 + depth / 10
            used, p0 = used + p, p0 or p
            whim = {"air": 1 / 300, "volume": 1 / 300, "free": 1 / 70, "near": (depth / deep) ** 2 / 30, "prey": p / 2500, "squared": (p / 50) ** 2 / 15, "clock": 0}[kind]
            full = {"air": used >= 2500 * share, "volume": used >= 50 * share * p0, "clock": s - began >= lasts}.get(kind, False)
            step = (.3 + 2 * max(deep - depth, 0) / 1500) * rng.uniform(.9, 1.1) if kind == "clock" else rng.uniform(.5, 1)
            if full or rng.random() < whim:
                s += rng.uniform(6, 30)
                used, p0, began, lasts = 0.0, None, s + step, rng.gamma(8, 50 / 8)
            s += step
        now += s + 600
    return np.array(t), np.array(z)


WRONG = {"air": ("NOT ONE", "LESS AIR"), "volume": ("THE SAME", "LESS AIR"), "free": ("THE SAME", "LESS AIR"), "near": ("THE SAME", "LESS AIR"),
         "prey": ("NOT ONE", "as an air limit"), "squared": ("NOT ONE", "as an air limit"), "clock": ("as an air limit",)}


def test(seeds=1):
    t, z = np.arange(0, 500, 1.0), np.r_[np.linspace(100, 300, 200), np.full(300, 300.0)]
    t[150:] += 20
    t[300:] += 20
    t[400:] += .1 - 1                                                          # a buzz, not a pause, ends the third block
    r = blocks(t, z)
    assert len(r) == 1 and r[0, 5] == 1, r                                     # first block cut by the start of the record, third ended by a buzz, fourth follows a buzz and ends the dive
    assert np.allclose(np.exp(r[0, :5]), [1 + z[150] / 10, z[150] / 300, (1 + z[150:300] / 10).sum(), 150, 149])
    seen = collections.defaultdict(collections.Counter)
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        for kind in WORLDS:
            T = {f"{kind}{i}": (f"place{i % 5}", f"day{i}", *world(kind, rng)) for i in range(55)}   # as many days as qualify in S429C, plan.md
            (main, five, early), word = vote(T, rng)
            plain = measure(T, down, False, rng)[2][0][0]
            seen[kind][word.split(":")[0]] += 1
            if seeds == 1:
                print(f"made-up {kind}: {text(*main)}: {word}; spread with blocks of {SHORTER} clicks or more {five[2][1][0]:.2f}; plain slope {plain:+.2f}; pressure and place go together with r = {together(main[0]):.3f}")
                assert not any(w in word for w in WRONG[kind]), (kind, word)
                assert kind != "near" or plain < HALF, "the plain line should be fooled by a whale that pauses near its hunting depth"
    if seeds > 1:
        for kind, words in seen.items():
            print(f"made-up {kind}, {seeds} seeds: {dict(words)}; wrong {sum(n for v, n in words.items() if any(w in v for w in WRONG[kind]))}")
    else:
        assert "as an air limit" in "".join(seen["air"]), seen["air"]
        print("test passed")


if __name__ == "__main__":
    mode, *files = sys.argv[1:]
    if mode == "test":
        test(*map(int, files))
    else:
        {"count": count, "score": score}[mode](read(*files))
