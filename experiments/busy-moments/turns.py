"""After the review of experiments/busy-moments/plan.md: points 3 and 4 of that section.

    python3 -s -E experiments/busy-moments/score.py DIR --score --keep KEEP   # first, saves the shares
    python3 -s -E experiments/busy-moments/turns.py DIR KEEP

3. Is a reading near its line an effect of the number of turns? The recorded table turned as few
   times as a made-up one, and made-up tables worked out exactly as the recorded one can be.
4. Each half of the dates of 2014-16 with the chances set on its own ages.
"""
import argparse
import zlib
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import numpy as np

import attack as A
import check as C
import score as S

DRAWS, FIRST = 2000, 1000


def exact(t, x, width):
    """Share kept with endless turns, by the areas of check.py."""
    weight = 100 / t.n * (np.diff(t.seen) - np.diff(t.due))
    sea, x = SimpleNamespace(when=t.when, weight=weight), np.sort(x)
    return float(np.mean([C.Sea.turned(sea, x, width, o) for o in S.GRIDS[width]]) / t.excess(x))


def tail(v, rec):
    return (1 + (v >= rec).sum(0)) / (1 + len(v)), (1 + (v <= rec).sum(0)) / (1 + len(v))


def compare(name, keep):
    t = S.TABLE[name]
    saved = [np.load(Path(keep) / f"{name}, {m}.npz") for m in S.MOVES]
    shares = [f["shares"] for f in saved]
    print(f"\n{name}", flush=True)
    for w in (2,) if name == "May 2018" else (2, 8):
        i, rng = S.WIDTHS.index(w), np.random.default_rng([S.SEED, 5, w])
        rec = exact(t, t.others, w)
        few = np.array([t.kept(t.others, w, S.TURNS[w], rng) for _ in range(DRAWS)])
        words, low = Counter(), []
        for r in few:
            p = [tail(v[:, i], r) for v in shares]
            words[S.word([u for u, _ in p], [d for _, d in p], w)] += 1
            low.append(min(u for u, _ in p))
        print(f"  blocks of {w} s. Recorded, exact {rec:.4f}. Turned {S.TURNS[w]} times for each offset, "
              f"{DRAWS} times over: {few.mean():.4f}, spread {few.std():.4f}, smaller p from "
              f"{np.quantile(low, .025):.3f} to {np.quantile(low, .975):.3f}\n    readings: "
              + ", ".join(f"{k} {n / DRAWS:.1%}" for k, n in words.most_common()), flush=True)
        p = []
        for move, f in zip(S.MOVES, saved):
            made = (0, 0.0, tuple(f["dial"]), move)
            crc = zlib.crc32(f"{name} 0 0 {move} score".encode())
            v, again = [], 0
            for k in range(FIRST):
                rng = np.random.default_rng((S.SEED, crc, k))
                x = S.world(t, made, rng)
                v.append(exact(t, x, w))
                if k < 50:                 # the same table as in the planned run?
                    again += [t.kept(x, u, S.TURNS[u], rng) for u in S.WIDTHS] == list(f["shares"][k])
            v, old = np.array(v), f["shares"][:FIRST, i]
            p.append(tail(v, rec))
            print(f"    made up, {move}: {again} of 50 tables rebuilt to the last digit; exact {np.median(v):.3f} "
                  f"({np.quantile(v, .025):.3f} to {np.quantile(v, .975):.3f}), few turns {np.median(old):.3f} "
                  f"({np.quantile(old, .025):.3f} to {np.quantile(old, .975):.3f}); p {p[-1][0]:.4f}, "
                  f"with few turns on the same tables {tail(old, rec)[0]:.4f}", flush=True)
        print(f"    reading with exact shares: {S.word([u for u, _ in p], [d for _, d in p], w)}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("keep")
    a = ap.parse_args()
    for name in S.SETS + (S.LESS,):
        S.TABLE[name] = S.Table(name, a.folder)
    print("3. Number of turns")
    for name in S.SETS + (S.LESS,):
        compare(name, a.keep)
    print("\n4. Each half of the dates with the chances set on its own ages, blocks of 2 s")
    A.halves(a.folder)
    with S.workers(prepare=A.ready) as pool:
        for k in (1, 2):
            for move in S.MOVES:
                made, got = A.fitted(pool, f"half {k}", move, f"own {move}")
                t = S.TABLE[f"half {k}"]
                print(f"  half {k}, {move}: recorded by age {A.ages([s - d for s, d in t.table])}, "
                      + (f"made up {A.ages(got)}" if made else "not met"))
                if made:
                    A.judge(pool, f"half {k}", made, 1000, f"own {move} score")


if __name__ == "__main__":
    main()
