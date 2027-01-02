"""Could a listener that copies a tenth of its neighbour's real change have gone unseen in five next-minute tests? plan.md has every rule.

    python score.py count          how many cases and days there are, no outcome
    python score.py test           made-up whales with a known answer
    python score.py rehearse       the program on outcomes drawn by lot and a made-up second reading, no result
    python score.py score          the planned count, reads both.csv.gz
    python score.py after          looks without a vote, planned before the score. With HALVES as a second argument also those that need halves.csv.gz
    python score.py later          looks chosen after the score, HALVES as above
    python score.py shared         the count again with shared encounters drawn together, asked for in the review
    python score.py steps          which step of that moves the limits, over eight seeds

Needs numpy. Run it in the root of the repository."""
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from extract import KINDS, WM, paced, table

HERE = Path(__file__).resolve().parent
TESTS = {"pace": 5687, "bearing": 5691, "height": 5699, "loud": 5697, "count": 5695}
CASES = {"pace": 16531, "bearing": 19569, "height": 19117, "loud": 19117, "count": 19569}     # as the five requests print them
CLAIM, DRAWS, SEED, LEAST = 0.10, 10000, 5733, 0.02


def wrap(d):
    return (d + 180) % 360 - 180


def change(kind, a, b):
    return wrap(b - a) if kind == "bearing" else b - a


def site(recorder):
    return "".join(c for c in recorder.split("-")[0] if c.isalpha()) or "AEON"


def cases(kind):
    """the cases of a published test, both ways round: y, own last change, the neighbour's last, present, next change, and where"""
    n, out, where = KINDS.index(kind), [], []
    for f in sorted((WM / "whales").glob("*.csv.gz")):
        recorder = f.name[:-7]
        keep, T, by = paced(recorder), table(recorder), defaultdict(list)
        for key in sorted(keep):
            v = {m: (q[n], q[1]) for m, q in T.get(key, {}).items() if np.isfinite(q[n]) and np.isfinite(q[1])}
            by[key[0]].append((key[1], v))
        for name, whales in by.items():
            for a, A in whales:
                for b, B in whales:
                    if a == b:
                        continue
                    for t in sorted(A):
                        if all(m in A for m in (t - 1, t + 1, t + 2)) and all(m in B for m in (t - 1, t, t + 1)) and round(abs(wrap(A[t][1] - B[t][1])), 9) >= 15:
                            d = lambda X, m: change(kind, X[m - 1][0], X[m][0])
                            out.append((d(B, t + 1), d(B, t), d(A, t), d(A, t + 1), d(A, t + 2)))
                            where.append((recorder, name, a, b, t))
    return np.array(out), where


def two_recorders(kind, four=False, own=None, cut=np.inf, names=False):
    """the change of a minute by the published table of one recorder, and the change of the same two minutes read by the other"""
    n, by = KINDS.index(kind), defaultdict(dict)
    with gzip.open(HERE / "both.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["paced"] == "1" and (own is None or r["own"] == own):
                v = [float(r[f"{k}_{w}"] or "nan") for k, w in ((kind, "table"), (kind, "other"), ("bearing", "table"))]
                by[r["own"], r["recording"], r["whale"]][int(r["minute"])] = v
    out, day, rec = [], [], []
    for (own_, name, _), v in by.items():
        for t in sorted(v):
            need = (t - 1, t, t + 1, t + 2) if four else (t - 1, t)
            if all(m in v and np.isfinite(v[m][0]) and np.isfinite(v[m][2]) for m in need) and np.isfinite(v[t][1]) and np.isfinite(v[t - 1][1]):
                out.append([change(kind, v[t - 1][w], v[t][w]) for w in (0, 1)])
                day.append(name[:8])
                rec.append((own_, name))
    k = abs(np.array(out)[:, 0]) <= cut
    return (np.array(out)[k], np.array(day)[k], [q for q, a in zip(rec, k) if a])[:3 if names else 2]


def sums(columns, group):
    """sums of all products of the columns (with a 1 in front) for each group"""
    x = np.column_stack([np.ones(len(group)), *columns])
    _, g = np.unique(group, return_inverse=True)
    out = np.zeros((g.max() + 1, x.shape[1], x.shape[1]))
    np.add.at(out, g, x[:, :, None] * x[:, None, :])
    return out


def drawn(S, draws, rng):
    """the whole, then sums over groups drawn with replacement"""
    w = rng.multinomial(len(S), np.full(len(S), 1 / len(S)), size=draws).astype(float)
    return np.concatenate([S.sum(0)[None], np.tensordot(w, S, 1)])


def partial(M, given, i, j):
    """covariance sums of columns i and j with the columns `given` taken out"""
    g = np.array(given)
    return M[:, i, j] - np.einsum("na,na->n", M[:, i, g], np.linalg.solve(M[:, g][:, :, g], M[:, g, j][..., None])[..., 0])


def share(M):
    """M: 1, y, own last change, neighbour's change. Slope of y on the neighbour's change beside the own last one, and the spread of that change"""
    v = partial(M, (0, 2), 3, 3)
    return partial(M, (0, 2), 1, 3) / v, v / M[:, 0, 0]


def real(R):
    """R: 1, change by the table, change by the other recorder. The part of the table's change that is real, and the mean square of the rest"""
    v, c = partial(R, (0,), 1, 1) / R[:, 0, 0], partial(R, (0,), 1, 2) / R[:, 0, 0]
    return c / v, v - c


def ends(f, part):
    """what the draws of slope over part say: middle value and 95% range. No limit where the part is not clearly above nothing"""
    x = np.where(part > LEAST, f / np.maximum(part, LEAST), np.inf)
    low = np.where(part > LEAST, x, -np.inf)
    return x[0], np.percentile(low[1:], 2.5, method="lower"), np.percentile(x[1:], 97.5, method="higher")


def decide(M, R, draws=DRAWS, seed=SEED):
    """the limits for a real copier under both ways to carry the ruler over, and the word"""
    rng = np.random.default_rng(seed)
    return word(drawn(M, draws, rng), drawn(R, draws, rng))


def word(M, R):
    """M, R: the whole and the draws of both panels, a row of each for one draw"""
    with np.errstate(invalid="ignore", divide="ignore"):       # a draw with no spread in the ruler has no real part, and ends() counts it as no limit
        (slope, spread), (part, error) = share(M), real(R)
    other = 1 - error / spread
    out = {"slope": ends(slope, np.ones_like(slope)), "part": ends(part, np.ones_like(part)), "part, same error": ends(other, np.ones_like(other)),
           "copied": ends(slope, part), "copied, same error": ends(slope, other)}
    tops = out["copied"][2], out["copied, same error"][2]
    out["word"] = "falls" if min(tops) >= CLAIM else "stands" if max(tops) < CLAIM else "cannot tell"
    return out


def world(rng, follow, noise, days=300, each=50, small=12, pairs=30):
    """made-up whales: real changes that swing back, errors of each reading, and a listener that copies a part of the real change a minute later"""
    def walk(n):
        x = np.zeros((n, 6))
        for m in range(1, 6):
            x[:, m] = .7 * x[:, m - 1] + rng.normal(size=n)
        return x
    n = days * each
    a, b = walk(n), walk(n)
    b[:, 1:] += follow * (a[:, :-1] - a[:, :1])
    A, B = (q + rng.normal(scale=noise, size=q.shape) for q in (a, b))
    M = sums((B[:, 4] - B[:, 3], B[:, 3] - B[:, 2], A[:, 3] - A[:, 2]), np.repeat(np.arange(days), each))
    c = walk(small * pairs)
    p, q = (c + rng.normal(scale=noise, size=c.shape) for _ in range(2))
    R = sums((p[:, 3] - p[:, 2], q[:, 3] - q[:, 2]), np.repeat(np.arange(small), pairs))
    return M, R


def test(worlds=200):
    """noise .5 makes about two thirds of a change real, noise 2 about one tenth"""
    for noise in (.5, 1., 2.):
        for follow in (0., .1, .3):
            words, mid, naive = defaultdict(int), [], []
            for w in range(worlds):
                o = decide(*world(np.random.default_rng([SEED, w, int(10 * noise), int(10 * follow)]), follow, noise), draws=400, seed=w)
                words[o["word"]] += 1
                mid.append(o["copied"][0]), naive.append(o["slope"][0])
            print(f"error {noise:.1f}, copies {follow:.1f}: slope by the table {np.median(naive):+.3f}, put right {np.median(mid):+.3f},", ", ".join(f"{k} {words[k]}" for k in ("stands", "cannot tell", "falls")), f"of {worlds}")


def name(v, unit=1):
    return "no limit" if not np.isfinite(v) else f"{unit * v:+.3f}"


def line(o):
    return "  ".join(f"{k} {name(o[k][0])} ({name(o[k][1])} to {name(o[k][2])})" for k in ("slope", "part", "part, same error", "copied", "copied, same error")) + "  " + o["word"]


def count():
    for kind in KINDS:
        x, where = cases(kind)
        r, day = two_recorders(kind)
        r1, day1 = two_recorders(kind, four=True)
        print(f"{kind:8s} #{TESTS[kind]}: {len(x)} cases (published {CASES[kind]}) on {len({(w[0], w[1][:8]) for w in where})} recorder-days, {sum(w[0].startswith('BLE') for w in where)} at Blake Escarpment;"
              f" both recorders: {len(r)} changes on {len(set(day))} days, by the rule of four minutes {len(r1)} on {len(set(day1))}")


def moments(x, where, col=2, keep=None):
    """M of share() for the cases; col is the column of the neighbour's change: 2 the last, 3 the present, 4 the next one"""
    day = np.array([f"{w[0]}|{w[1][:8]}" for w in where])
    k = np.ones(len(x), bool) if keep is None else keep
    return sums((x[k, 0], x[k, 1], x[k, col]), day[k])


def load(blind=False):
    """cases and ruler of each test. blind: outcomes drawn by lot and the second reading made up, to try the program"""
    rng, out = np.random.default_rng(1), {}
    for kind in KINDS:
        x, where = cases(kind)
        if blind:
            x[:, 0] = rng.permutation(x[:, 0])
        out[kind] = x, where
    return out


def ruler(kind, blind=False, **how):
    r, day = two_recorders(kind, **how)
    if blind:
        r[:, 1] = .5 * r[:, 0] + np.random.default_rng(2).normal(scale=.5 * r[:, 0].std(), size=len(r))
    return r, day


def score(blind=False):
    """the planned count"""
    words, data = [], load(blind)
    for kind, (x, where) in data.items():
        o = decide(moments(x, where), sums(ruler(kind, blind)[0].T, ruler(kind, blind)[1]))
        words.append(o["word"])
        print(f"{kind:8s} #{TESTS[kind]}  {line(o)}")
    falls, stands = words.count("falls"), words.count("stands")
    print(f"a tenth: falls {falls}, stands {stands}, cannot tell {words.count('cannot tell')} of 5 ->", "TOO STRONG" if falls >= 3 else "STANDS" if stands >= 4 else "MIXED")


def after(halves=None, blind=False):
    """looks without a vote"""
    for kind, (x, where) in load(blind).items():
        r, day = ruler(kind, blind)
        R, places = sums(r.T, day), np.array([site(w[0]) for w in where])
        days = np.array([f"{w[0]}|{w[1][:8]}" for w in where])
        names, n = np.unique(days, return_counts=True)
        print(f"{kind} #{TESTS[kind]}")
        show = lambda title, M, R=R: print(f"   {title:44s} {line(decide(M, R, draws=4000))}")
        show("Blake Escarpment only", moments(x, where, keep=places == "BLE"))
        show("all other places", moments(x, where, keep=places != "BLE"))
        show(f"without the largest day, {names[n.argmax()]}, {n.max()} cases", moments(x, where, keep=days != names[n.argmax()]))
        tops = {p: decide(moments(x, where, keep=places != p), R, draws=2000) for p in np.unique(places)}
        print("   without one place, upper ends of both ways  ", ", ".join(f"{p} {name(o['copied'][2])} {name(o['copied, same error'][2])}" for p, o in tops.items()))
        r1, day1 = ruler(kind, blind, four=True)
        show(f"ruler by the rule of four minutes, {len(r1)}", moments(x, where), sums(r1.T, day1))
        for own in ("BLE2018-384", "BLE2019-705"):
            r1, day1 = ruler(kind, blind, own=own)
            show(f"ruler with {own} as the table", moments(x, where), sums(r1.T, day1))
        cut = np.percentile(abs(x[:, 2]), 99)
        k = abs(r[:, 0]) <= cut
        show(f"without changes of more than {cut:.3g}", moments(x, where, keep=abs(x[:, 2]) <= cut), sums(r[k].T, day[k]))
        show("the neighbour's present change", moments(x, where, col=3))
        show("its next change, which nobody can answer", moments(x, where, col=4))
        print(f"   mean square change of a minute: cases {np.var(x[:, 2]):.4g}, ruler {np.var(r[:, 0]):.4g}")
        if halves and kind != "count":
            by_halves(kind, x, where, halves)


def by_halves(kind, x, where, path):
    """two halves of the clicks of the neighbour: how much of a change both see, at all places, and how much of a quicker answer the test sees"""
    H = defaultdict(dict)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for q in csv.DictReader(f):
            if q[f"{kind}_a"]:
                H[q["recorder"], q["recording"], int(q["whale"])][int(q["minute"])] = float(q[f"{kind}_a"]), float(q[f"{kind}_b"])
    def d(w, m, z):
        h = H.get(w[:3], {})
        return change(kind, h[m - 1][z], h[m][z]) if m in h and m - 1 in h else np.nan
    D = np.array([[d(w, w[4] + lag, z) for lag in (-1, 0, 1) for z in (0, 1)] for w in where])
    k = np.isfinite(D[:, 2:4]).all(1)
    here = k & np.array([w[0] in ("BLE2018-384", "BLE2019-705") and "20191028" <= w[1][:8] < "20191127" for w in where])
    part = [np.cov(D[q, 2], D[q, 3])[0, 1] / np.var(x[q, 2], ddof=1) for q in (k, here)]
    print(f"   both halves of the clicks see {part[0]:.3f} of a change at all places ({k.sum()} cases), {part[1]:.3f} at the two recorders in those weeks ({here.sum()})")
    if kind in ("pace", "loud"):
        k = np.isfinite(D).all(1)
        y, own, D = x[k, 0], x[k, 1], D[k]
        def slope(y, own, z):
            M = sums((y, own, D[:, 2 + z], D[:, 3 - z]), np.zeros(len(y)))
            return partial(M, (0, 2), 1, 4)[0] / partial(M, (0, 2), 3, 4)[0]
        for late in (60, 30, 10):
            u = late / 60
            seen = [(slope(y + .1 * ((1 - u) * D[:, 4 + z] + u * D[:, 2 + z]), own + .1 * ((1 - u) * D[:, 2 + z] + u * D[:, z]), z) - slope(y, own, z)) / .1 for z in (0, 1)]
            print(f"   an answer {late} s later: the test sees {np.mean(seen):.2f} of it ({k.sum()} cases)")


def later(halves=None):
    """looks that were chosen after the score, without a vote"""
    for kind in KINDS:
        x, where = cases(kind)
        r, day = two_recorders(kind)
        print(f"{kind} #{TESTS[kind]}")
        rng, days = np.random.default_rng(SEED), np.array([f"{w[0]}|{w[1][:8]}" for w in where])
        M = drawn(sums(x[:, [0, 1, 2, 4]].T, days), DRAWS, rng)
        last, after_ = (partial(M, (0, 2), 1, c) / partial(M, (0, 2), c, c) for c in (3, 4))
        part = real(drawn(sums(r.T, day), DRAWS, rng))[0]
        for title, f in (("last change less next change, slopes", ends(last - after_, np.ones_like(last))), ("the same over the real part", ends(last - after_, part))):
            print(f"   {title}: {name(f[0])} ({name(f[1])} to {name(f[2])})")
        wrong, wday = other_whale(kind)
        f = real(drawn(sums(wrong.T, wday), 4000, rng))[0]
        print(f"   ruler with another whale of the same minute on the second recorder: {f[0]:+.3f} ({np.percentile(f[1:], 2.5):+.3f} to {np.percentile(f[1:], 97.5):+.3f}), {len(wrong)} changes on {len(set(wday))} days")
        if halves and kind in ("pace", "loud"):
            quick(kind, x, where, halves)


def block(recorder, recording, wide=False):
    """one place on one date, whichever recorder heard it. wide: recordings that begin up to 10 minutes before midnight go to the next date, as the
    other recorder begins the same half-hour after midnight, and the two AEON recorders of 2023 count as one place"""
    date = np.datetime64(f"{recording[:4]}-{recording[4:6]}-{recording[6:8]}T{recording[9:11]}:{recording[11:13]}:{recording[13:15]}")
    place = site(recorder)
    return f"{'AEON' if wide and place == 'AE' else place}|{(date + np.timedelta64(10 * wide, 'm')).astype('datetime64[D]')}"


def joint(M, R, draws=DRAWS, seed=SEED, twelve=False):
    """M, R: sums by block of the cases and of the ruler. One draw of blocks serves both. twelve: as many blocks of the ruler in each draw as there are"""
    names = sorted({*M, *R})
    full = lambda S: np.array([S.get(n, np.zeros_like(next(iter(S.values())))) for n in names])
    rng, n, k = np.random.default_rng(seed), len(names), np.array([n in R for n in names])
    if twelve:
        w = np.zeros((draws, n))
        for q in (k, ~k):
            w[:, q] = rng.multinomial(q.sum(), np.full(q.sum(), 1 / q.sum()), size=draws)
    else:
        w = rng.multinomial(n, np.full(n, 1 / n), size=draws).astype(float)
    whole = lambda S: np.concatenate([S.sum(0)[None], np.tensordot(w, S, 1)])
    return whole(full(M)), whole(full(R))


def together(M, R, *how):
    return word(*joint(M, R, *how))


def shared():
    """the count again. Two recorders at one place on one date are one block, and a date of the ruler has the same weight in the cases and in the ruler"""
    words = defaultdict(list)
    for kind in KINDS:
        x, where = cases(kind)
        def blocks(columns, names):
            names = np.array(names)
            return dict(zip(np.unique(names), sums(columns, names)))
        def panels(keep=None, wide=False, cols=(0, 1, 2), **how):
            k = np.ones(len(x), bool) if keep is None else keep
            r, _, rec = two_recorders(kind, names=True, **how)
            return (blocks([x[k, c] for c in cols], [block(w[0], w[1], wide) for w, q in zip(where, k) if q]),
                    blocks(r.T, [block(*q, wide) for q in rec]))
        M, R = panels()
        W = panels(wide=True)
        print(f"{kind} #{TESTS[kind]}: {len(M)} blocks of cases, {len(R)} of the ruler, {len({*M} & {*R})} in both. Wide: {len(W[0])}, {len(W[1])}, {len({*W[0]} & {*W[1]})}")
        for title, o in (("one draw for both", together(M, R)), ("the same, twelve days of the ruler in each draw", together(M, R, DRAWS, SEED, True)), ("one draw for both, wide blocks", together(*W))):
            words[title].append(o["word"])
            print(f"   {title:48s} {line(o)}")
        places, cut = np.array([site(w[0]) for w in where]), np.percentile(abs(x[:, 2]), 99)
        days = np.array([f"{w[0]}|{w[1][:8]}" for w in where])
        names, n = np.unique(days, return_counts=True)
        looks = {"Blake Escarpment only": panels(places == "BLE"), "all other places": panels(places != "BLE"), "without the largest day": panels(days != names[n.argmax()]),
                 "ruler by the rule of four minutes": panels(four=True), "ruler with BLE2018-384 as the table": panels(own="BLE2018-384"),
                 "ruler with BLE2019-705 as the table": panels(own="BLE2019-705"), "without the largest hundredth of changes": panels(abs(x[:, 2]) <= cut, cut=cut),
                 **{f"without {p}": panels(places != p) for p in np.unique(places)},
                 "the neighbour's present change": panels(cols=(0, 1, 3)), "its next change, which nobody can answer": panels(cols=(0, 1, 4))}
        for title, (m, r) in looks.items():
            o = together(m, r, 4000)
            print(f"   look: {title:42s} upper ends {name(o['copied'][2])} {name(o['copied, same error'][2])}  {o['word']}")
        m, r = joint(*panels(cols=(0, 1, 2, 4)))
        last, after_ = (partial(m, (0, 2), 1, c) / partial(m, (0, 2), c, c) for c in (3, 4))
        print("   last change less next change, over the real part: {} ({} to {})".format(*map(name, ends(last - after_, real(r)[0]))))
    for title, w in words.items():
        print(f"{title}: falls {w.count('falls')}, stands {w.count('stands')}, cannot tell {w.count('cannot tell')}")


def steps():
    """the upper ends of both ways, in per cent, mean and spread over eight seeds, for each step from the planned draw to the joint one"""
    for kind in KINDS:
        x, where = cases(kind)
        r, day, rec = two_recorders(kind, names=True)
        here, there = np.array([block(w[0], w[1]) for w in where]), np.array([block(*q) for q in rec])
        M, R, S = moments(x, where), sums(r.T, day), sums(x[:, :3].T, here)
        m, q = dict(zip(np.unique(here), S)), dict(zip(np.unique(there), R))
        for title, f in {"as planned": lambda s: decide(M, R, 5000, s), "one block a place and date, panels drawn apart": lambda s: decide(S, R, 5000, s),
                         "and one weight for both, twelve days of the ruler": lambda s: together(m, q, 5000, s, True), "and any number of them": lambda s: together(m, q, 5000, s)}.items():
            v = np.array([[100 * o[k][2] for k in ("copied", "copied, same error")] for o in map(f, range(8))])
            print(f"{kind:8s} {title:50s}" + "".join(f"  {a:5.1f} (sd {b:.2f})" for a, b in zip(v.mean(0), v.std(0, ddof=1))))
        a, b = joint(m, q, 10000, 1, True)
        print(f"{kind:8s} slope and real part over such draws of twelve days: correlation {np.corrcoef(share(a)[0][1:], real(b)[0][1:])[0, 1]:+.2f}")


def other_whale(kind):
    """as two_recorders, but the second reading is that of every other matched whale in the same minutes"""
    n, by = KINDS.index(kind), defaultdict(dict)
    with gzip.open(HERE / "both.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for q in csv.DictReader(f):
            by[q["own"], q["recording"], q["other_recording"], int(q["minute"])][q["whale"]] = [float(q[f"{kind}_{w}"] or "nan") for w in ("table", "other")], q["paced"] == "1"
    out, day = [], []
    for (own, rec, oth, m), now in sorted(by.items()):
        before = by.get((own, rec, oth, m - 1), {})
        for a, (v, ok) in now.items():
            for b, (w, _) in now.items():
                if a != b and ok and a in before and b in before:
                    d = change(kind, before[a][0][0], v[0]), change(kind, before[b][0][1], w[1])
                    if np.isfinite(d).all():
                        out.append(d)
                        day.append(rec[:8])
    return np.array(out), np.array(day)


def quick(kind, x, where, path):
    """how much of a quick answer the slope on the neighbour's present change sees"""
    H = defaultdict(dict)
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        for q in csv.DictReader(f):
            if q[f"{kind}_a"]:
                H[q["recorder"], q["recording"], int(q["whale"])][int(q["minute"])] = float(q[f"{kind}_a"]), float(q[f"{kind}_b"])
    def d(w, m, z):
        h = H.get(w[:3], {})
        return h[m][z] - h[m - 1][z] if m in h and m - 1 in h else np.nan
    D = np.array([[d(w, w[4] + lag, z) for lag in (-1, 0, 1) for z in (0, 1)] for w in where])
    k = np.isfinite(D).all(1)
    y, own, D = x[k, 0], x[k, 1], D[k]
    def slope(y, own, z):
        M = sums((y, own, D[:, 4 + z], D[:, 5 - z]), np.zeros(len(y)))
        return partial(M, (0, 2), 1, 4)[0] / partial(M, (0, 2), 3, 4)[0]
    for late in (60, 30, 10):
        u = late / 60
        seen = [(slope(y + .1 * ((1 - u) * D[:, 4 + z] + u * D[:, 2 + z]), own + .1 * ((1 - u) * D[:, 2 + z] + u * D[:, z]), z) - slope(y, own, z)) / .1 for z in (0, 1)]
        print(f"   an answer {late} s later: the slope on the present change sees {np.mean(seen):.2f} of it ({k.sum()} cases)")


def rehearse(halves=None):
    """score and after with outcomes drawn by lot and a made-up second reading"""
    score(blind=True)
    after(halves, blind=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(newline="\n")
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what in ("count", "test", "score", "after", "later", "shared", "steps", "rehearse"):
        globals()[what](*sys.argv[2:])
    else:
        sys.exit(__doc__)
