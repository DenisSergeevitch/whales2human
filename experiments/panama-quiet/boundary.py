"""After the review of @DenisSergeevitch: how much does the low count hang on the 5 s boundary?   python3 -I boundary.py FOLDER
Listed and found calls in the seconds listened to, from A to 30 s after an arrival, for several A; same steps as part 2 of after.py.
Find times to 0.1 s, as sound.py gives them. The first version had them cut to whole seconds and so lost calls from the rows 2, 3, 4 and 6 to 30 s."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panama as P
import sound as S

folder = sys.argv[1]
tr = P.tracks(P.places(folder))
sec = lambda s: P.DAY - 43200 + sum(float(a) * m for a, m in zip(s.split(":"), (3600, 60, 1)))
CLEAR = [(1, "15:36:02.8"), (0, "15:59:15.2"), (1, "16:20:12.7"), (1, "16:45:02.0"), (0, "17:18:15.8"), (1, "17:22:50.5"), (0, "17:34:52.4"), (2, "18:22:38.8"), (0, "18:59:53.4")]
WEAK = [(1, "16:24:26.3"), (0, "17:10:11.9"), (2, "18:50:26.1"), (0, "19:15:59.1"), (0, "20:26:03.0")]
seen, W = set(), [[], [], []]
for f, i, t, s, *_ in S.visits(folder, False):
    W[i].append(t[S.once(seen, i, t, s)])
W = [np.unique(np.concatenate(w)) for w in W]
since = []
for i in range(3):                                       # s since the latest arrival of a listed call of a neighbour
    x, y, past = np.interp(W[i], tr[i][0], tr[i][1]), np.interp(W[i], tr[i][0], tr[i][2]), np.full(len(W[i]), np.inf)
    for j in range(3):
        for u, a, b in zip(*tr[j]) if j != i else ():
            lag = W[i] - u - np.hypot(x - a, y - b) / P.C
            past = np.where(lag >= 0, np.minimum(past, lag), past)
    since.append(past)
rng = np.random.default_rng(13)
for name, F in (("all 14 finds", CLEAR + WEAK), ("9 clear finds", CLEAR)):
    T = [np.sort(np.r_[tr[i][0], [sec(s) for k, s in F if k == i]]) for i in range(3)]
    print(name)
    for a in (0, 1, 2, 3, 4, 5, 6, 7, 8, 10):
        Q = [w[(q >= a) & (q < 30)] for w, q in zip(W, since)]
        K = [np.round(q / S.STEP).astype(np.int64) for q in Q]
        n = lambda mv: sum(np.isin(np.round((T[i] + mv[i]) / S.STEP).astype(np.int64), K[i]).sum() for i in range(3))
        due = sum(S.pace(T[i], Q[i]).sum() * S.STEP for i in range(3))
        w = np.array([n(rng.choice([-1, 1], 3) * rng.uniform(60, P.MOVE, 3)) for _ in range(4000)])
        k = n((0, 0, 0))
        print(f"   {a:2d} to 30 s after an arrival: {k} calls, {due:.1f} due; whales moved in time: as few in {np.mean(w <= k):.3f}, as many in {np.mean(w >= k):.3f}")
