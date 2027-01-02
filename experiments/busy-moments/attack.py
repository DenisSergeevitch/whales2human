"""Extra checks of experiments/busy-moments/plan.md, written down before the score.

    python3 -s -E experiments/busy-moments/attack.py DIR [--tables 1000]

Uses the tables, the turning and the setting of the chances from score.py. Blocks of 2 s only.
"""
import argparse
import numpy as np

import score as S

WAY = "any start of the stretch"
BEFORE = 5                                 # the first five age bins lie before the wearer's start
PLAIN, INTERVALS = S.world, S.L.build_intervals


def world(table, made, rng):
    """Check 3: the start that joins is drawn from all starts of the stretch, not the nearest."""
    moment, chance, dial, move = made
    if move != WAY:
        return PLAIN(table, made, rng)
    plant, thin = np.cumsum(np.maximum(dial, 0)), np.maximum(-np.asarray(dial), 0)
    out = []
    for a, b, other, wearer in table.stretch:
        if not len(other):
            continue
        span = max(b - a, 1)
        x = np.sort(a + (other - a + rng.integers(0, span)) % span)
        free = np.ones(len(x), bool)
        for t in wearer:
            what = int(np.searchsorted(plant, rng.random(), side="right"))
            if what == len(plant) or not free.any():
                continue
            young, old = S.AGES[what]
            goal = t - round((young + (old - young) * rng.random()) * S.NS)
            if a <= goal < b:
                k = rng.choice(np.flatnonzero(free))
                x[k], free[k] = goal, False
        for k in np.flatnonzero(free):
            age = [(wearer[i] - x[k]) / S.NS for i in
                   {min(np.searchsorted(wearer, x[k]), len(wearer) - 1),
                    max(np.searchsorted(wearer, x[k]) - 1, 0)}] if len(wearer) else []
            odds = max([h for h, (y, o) in zip(thin, S.AGES) for g in age if y <= g < o] + [0])
            if rng.random() < odds:
                x[k] = a + rng.integers(0, span)
        out.append(x)
    return np.concatenate(out)


def ready(tables):
    """Runs in every worker when it starts."""
    S.world = world
    S.TABLE.update(tables)


def fitted(pool, name, move, label, seen=None):
    """The chances of score.py. With seen only those of the bins named there, all others zero."""
    if seen is None:
        return S.size(pool, name, 0, 0, move, label)
    t, seen = S.TABLE[name], np.array([i in seen for i in range(len(S.AGES))])
    want, due = np.array([s - d for s, d in t.table]), np.array([d for _, d in t.table])
    dial = np.zeros(len(S.AGES))
    for k in range(11):
        made = (0, 0.0, tuple(dial), move)
        got = S.many(pool, name, made, 400, False, f"{label} fit {k}").mean(0)[:-1]
        miss = np.where(seen, want - got, 0)
        if k == 10 or np.abs(miss).max() < .2:
            return (made if np.abs(miss).max() < S.CLOSE else None), got
        for i, m in enumerate(miss):       # the rule of score.py
            up, down = 90.0, max(due[i] + got[i], 1.0)
            point = dial[i] * (up if dial[i] > 0 else down) + m
            dial[i] = max(point / (up if point > 0 else down), -1.0)


def judge(pool, name, made, n, label):
    t = S.TABLE[name]
    rng = np.random.default_rng([S.SEED, 3])
    rec = t.kept(t.others, 2, 10_000, rng)
    v = S.many(pool, name, made, n, True, label)[:, 0]
    lo, mid, hi = np.quantile(v, (.025, .5, .975))
    print(f"    recorded {rec:.3f}, made up {mid:.3f} ({lo:.3f} to {hi:.3f}), as high "
          f"{(1 + (v >= rec).sum()) / (1 + n):.3f}, as low {(1 + (v <= rec).sum()) / (1 + n):.3f}", flush=True)


def ages(x):
    return " ".join(f"{g:+.1f}" for g in x)


def halves(folder):
    """Check 5: the dates in order of the calendar, one for each half in turn."""
    S.L.U = S.L.SEC = 10 ** 22             # the May loader leaves another clock unit behind
    _, date = S.L.load(str(folder))
    day = sorted(set(date.values()), key=lambda d: d.split("-")[::-1])
    for k in (0, 1):
        keep = set(day[k::2])
        S.L.build_intervals = lambda rows, date, keep=keep: INTERVALS(
            [r for r in rows if date[r.tag] in keep], date)
        S.TABLE[f"half {k + 1}"] = S.Table(f"half {k + 1}", folder)
        print(f"  half {k + 1}: {', '.join(sorted(d for d in keep))}, {S.TABLE[f'half {k + 1}'].n} starts")
    S.L.build_intervals = INTERVALS


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--tables", type=int, default=1000)
    a = ap.parse_args()
    for name in S.SETS:
        S.TABLE[name] = S.Table(name, a.folder)
    print("dates in two halves")
    halves(a.folder)
    with S.workers(prepare=ready) as pool:
        print("1. Other seed")
        S.SEED += 1
        for name in S.SETS:
            for move in S.MOVES:
                made, _ = fitted(pool, name, move, f"seed {move}")
                print(f"  {name}, {move}")
                judge(pool, name, made, a.tables, f"seed {move} score")
        S.SEED -= 1
        print("2. Blocks that begin at other times, 2 s long")
        grids = S.GRIDS[2]
        for name in S.SETS:
            made, _ = fitted(pool, name, S.MOVES[0], "offset")
            t, rec = S.TABLE[name], []
            for k in range(8):
                S.GRIDS[2] = (k / 4,)
                rec.append(t.kept(t.others, 2, 10_000, np.random.default_rng([S.SEED, 4, k])))
            S.GRIDS[2] = grids
            print(f"  {name}: recorded share for offsets 0, 0.25, ... 1.75 s " + " ".join(f"{r:.3f}" for r in rec))
            v = S.many(pool, name, made, a.tables, True, "offset score")[:, 0]
            print(f"    made up, offsets 0 and 1 s as planned {np.median(v):.3f} ({np.quantile(v, .025):.3f} "
                  f"to {np.quantile(v, .975):.3f}); highest recorded share reached by "
                  f"{(1 + (v >= max(rec)).sum()) / (1 + len(v)):.3f}, lowest or less by "
                  f"{(1 + (v <= min(rec)).sum()) / (1 + len(v)):.3f}", flush=True)
        print("3. The start that joins is any start of the stretch")
        for name in S.SETS:
            made, got = fitted(pool, name, WAY, "any")
            print(f"  {name}: " + (f"by age {ages(got)}" if made else "does not meet the recorded table"))
            if made:
                judge(pool, name, made, a.tables, "any score")
        print("4. Set to the ages before the wearer's start only, nothing placed after it")
        for name in S.SETS:
            for move in S.MOVES:
                made, got = fitted(pool, name, move, f"before {move}", range(BEFORE))
                print(f"  {name}, {move}: " + (f"by age {ages(got)}" if made else "does not meet these bins"))
                if made:
                    judge(pool, name, made, a.tables, f"before {move} score")
        print("5. Chances set on one half of the dates of 2014-16, judged on the other")
        for k in (1, 2):
            for move in S.MOVES:
                made, _ = fitted(pool, f"half {k}", move, f"half {move}")
                if not made:
                    print(f"  set on half {k}, {move}: does not meet its table")
                    continue
                other = f"half {3 - k}"
                t = S.TABLE[other]
                got = S.many(pool, other, made, 400, False, f"held {move} ages").mean(0)[:-1]
                print(f"  set on half {k}, judged on half {3 - k}, {move}: recorded by age "
                      f"{ages([s - d for s, d in t.table])}, made up {ages(got)}")
                judge(pool, other, made, a.tables, f"held {move} score")


if __name__ == "__main__":
    main()
