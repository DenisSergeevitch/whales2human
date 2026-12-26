"""How many whales do the programs lose by themselves when all made-up whales click more slowly? Chosen after the score.   python3 natural.py"""
from multiprocessing import Pool

import numpy as np

import sea as S

CASES = [o for o in S.voters() if o["shared"] == 0.5 and o["near"] == 0 and o["stray"] == 0 and o["blur"] == 0.5]
SLOWER = 0.0, 0.1, 0.2


def one(a):
    c, s, n = a
    return len(S.sea((900 + n, dict(CASES[c], stretch=s)))[1])


if __name__ == "__main__":
    with Pool(S.JOBS) as P:
        n = np.array(P.map(one, [(c, s, k) for c in range(len(CASES)) for s in SLOWER for k in range(3)], chunksize=1)).reshape(len(CASES), 3, 3).sum(2)
    print("Whales lost by the programs for each 1% of slower clicking, all made-up whales slower by 10 and 20%")
    for o, v in zip(CASES, n):
        print(f"   lost {o['lost']:g}: " + ", ".join(f"{np.log(v[0] / v[k]) / np.log(1 + SLOWER[k]):+.2f}" for k in (1, 2)))
