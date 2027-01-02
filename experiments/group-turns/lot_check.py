#!/usr/bin/env python3
"""Is the lot fair to a call that always stands in the middle of its moments? Asked by @sergey-nechaev on #4386, after the count, no vote.

    python3 lot_check.py          works on moments.csv in new/, known/ and pacific/

The lot treats all moments of an encounter alike. But whales that go down now came up half an hour ago, and the call stands 15 to 54 minutes from every other moment. From the moments that are no call we take half the mean square difference of two moments so many minutes apart, g(lag). An encounter of n moments then has, with no effect at all,
    spread of the call from the mean of all moments:  2/n sum g(call, j) - 1/n^2 sum g(j, k)
    spread that the lot takes for it:                 1/n^2 sum g(j, k)
The root of the first over the second, added up over all encounters, says by how much z is too large.
"""
import numpy as np
from scipy.stats import norm

import turn as T


def check(folder, name, args):
    A = T.table(folder, *args); S, N = {}, {}
    for v, o, m in A.values():
        for i in range(len(m)): d = np.abs(m[i + 1:] - m[i]); [(S.__setitem__(x, S.get(x, 0.) + y), N.__setitem__(x, N.get(x, 0) + 1)) for x, y in zip(d, .5 * (o[i + 1:] - o[i]) ** 2)]
    g = lambda d: S[d] / N[d] if d else 0.; true = lot = 0.
    for v, o, m in A.values(): M = np.r_[0, m]; n = len(M); G = np.array([[g(abs(a - b)) for b in M] for a in M]); true += 2 * G[0].sum() / n - G.sum() / n ** 2; lot += G.sum() / n ** 2
    q = T.lots(A); k = np.sqrt(true / lot); half = lambda lag: 1 - g(lag * 60) / np.var(np.concatenate([o - o.mean() for _, o, _ in A.values()])); print(f"  {name}: z {q['z']:.1f} by the lot, {k:.2f} times too large, so {q['z'] / k:.1f}; chance {q['p']:.2g} by the lot, {'too few for a chance from z' if args[0] == 'leave' else f"about {norm.sf(q['z'] / k):.1g} put right"}; likeness of moments 15, 30, 45 min apart {half(15):+.2f} {half(30):+.2f} {half(45):+.2f}")


for folder in ("new", "known", "pacific"):
    print(folder.upper())
    for name, args in (("1 net way", ("net",)), ("2 beyond what the past foretells", ("net", "past_whole", "foretold")), ("3 without the longest sinking line", ("others",)), ("4 only steep lines", ("steep",)), ("a whales that leave", ("leave",))): check(folder, name, args)
