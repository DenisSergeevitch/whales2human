"""power.py TABLE.csv: what could questions 4 and 5 find? Made-up seasons from the visits in this table, share of them that pass. Uses the rules of score.py"""
import contextlib
import io

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    import score as q
rng = np.random.default_rng(1)
NIGHTS = np.r_[np.arange(25), np.arange(38, 51)]                         # 21 November to 15 December, 29 December to 10 January
RUNS, q.DRAWS = 200, 300


def stay(days, males, present):
    """Males come at random, stay for days on average and are heard on this share of nights. A visit's voice is off by .03 ms"""
    found, near = 0, []
    for _ in range(RUNS):
        if days:
            come = rng.uniform(-5 * days, 51, rng.poisson(males / days * (51 + 5 * days)))
            leave, voice = come + rng.exponential(days, len(come)), rng.normal(7.1, .42, len(come))
            here = [np.flatnonzero((come <= n) & (n <= leave) & (rng.random(len(come)) < present)) for n in NIGHTS]
            V, at = np.concatenate([voice[k] for k in here]), np.repeat(np.arange(len(NIGHTS)), [len(k) for k in here])
        else:
            at = np.repeat(np.arange(len(NIGHTS)), rng.poisson(males * present, len(NIGHTS)))
            V = rng.normal(7.1, .42, len(at))
        D = abs(np.subtract.outer(*[V + rng.normal(0, .03, len(V))] * 2))
        up = np.triu(np.ones_like(D, bool), 1)
        like, wide = up & (D <= .03), up & (D >= .1) & (D <= .25)

        def agree(names):
            L = abs(np.subtract.outer(names[at], names[at]))
            return [5 * like[m].sum() / max(wide[m].sum(), 1) for m in ((L >= 1) & (L <= 7), L >= 14)]
        a, b = agree(NIGHTS)
        near.append(a)
        found += (1 + sum(np.subtract(*agree(rng.permutation(NIGHTS))) >= a - b for _ in range(q.DRAWS))) / (1 + q.DRAWS) <= .05
    return f"agreement 1 to 7 nights apart {np.mean(near):.1f} times the usual, passes in {found / RUNS:.0%}"


REAL, FULLEST = q.A, max(set(q.N), key=lambda n: np.sum(q.N == n))


def leave(habit, after=0, without=None):
    """Every night gets as many visits as some night of the table, each drawn from all visits to its group. In this share of pairs the second leaves with the first, or 10 to 20 minutes after him"""
    found, count, share, real = 0, [], [], [a for a in REAL if a[1] != without]
    for _ in range(RUNS):
        q.A = []
        for n in range(len(NIGHTS)):
            like = rng.choice([k for k in np.unique(q.NIGHT) if k != without])
            for s in "AB":
                pool = [a for a in real if a[0] == s]
                here = [[sorted(pool[k][5]), pool[k][4] + rng.normal(0, .05), pool[k][5]] for k in rng.integers(len(pool), size=sum(a[1] == like for a in pool))]
                for x in range(len(here)):
                    for y in range(x):
                        a, b = sorted((here[x], here[y]), key=lambda w: w[0][-1] if w[0] else 0)
                        if abs(a[1] - b[1]) >= q.OTHER and rng.random() < habit and a[0] and b[0][0] <= a[0][-1]:
                            stays = rng.choice(np.diff(a[0]) if len(a[0]) > 1 else [0]) * rng.random()               # he stays a little after his last clear minute
                            end = a[0][-1] + (after + q.CLOSE * rng.random() if after else stays)
                            b[0] = [m for m in b[0] if m <= end]
                q.A += [(s, n, m[0], m[-1], voice, {k: way[k] for k in m}) for m, voice, way in here if len(m) >= q.LEAST]
        q.S, q.N = np.array([a[0] for a in q.A]), np.array([a[1] for a in q.A])
        p = q.couples(True, False, after)
        one = p[p[:, 3] == 1]
        got, usual, chance = q.test(p)
        top = max(set(q.N[one[:, 0]]), key=lambda k: (np.sum(one[q.N[one[:, 0]] == k, 2] == (got >= usual)), np.sum(q.N[one[:, 0]] == k)))
        found += got > usual and max(chance, q.test(p, top)[2]) <= .05
        count.append(len(one)), share.append(got)
    return f"{np.mean(count):.0f} pairs, {np.mean(share):.0%} close, passes in {found} of {RUNS}"


for days, males, present in ((0, 23, .45), (12, 23, .45), (12, 52, .2), (12, 104, .1), (5, 104, .1)):
    print(f"4. {f'{males} males around, each for {days} days on average' if days else 'strangers every night'}, heard on {present:.0%} of nights: {stay(days, males, present)}", flush=True)
for title, after in (("leave at one moment", 0), ("leave one after the other, 10 to 20 minutes apart", q.CLOSE)):
    for habit in (0, .05, .1, .15, .25):
        print(f"5. {habit:.0%} of pairs {title}: {leave(habit, after)}. Built without the fullest night: {leave(habit, after, FULLEST)}", flush=True)
