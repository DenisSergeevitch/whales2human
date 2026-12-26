"""Asked in review: is the shuffle well mixed, and how unsure is the effect over clans?

Usage: python3 -I experiments/contrast/chains.py S02.csv   (about a minute, five processes)
Four independent chains with a long start and thinning, beside the settings of score.py. After every
shuffle the row and column sums are compared with the real table; a difference stops the program.
"""
import importlib.util
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def chain(job):
    path, seed, start, step, k = job
    rng, (clans, table) = np.random.default_rng(seed), s.read(path)
    parts = []
    for use, far in table.values():
        rows, columns = use.sum(1), use.sum(0)
        now, v = s.swap(use, rng, start), []
        for _ in range(k):
            now = s.swap(now, rng, step)
            if (now.sum(1) != rows).any() or (now.sum(0) != columns).any():
                raise SystemExit("margins changed")
            v.append(s.rivals(now, far))
        parts.append(np.array(v))
    return np.array(parts)  # tables, draws, (sum, count), clans


def without(job):
    """The whole test again without one clan: other types, other shuffles."""
    path, gone = job
    clans, table = s.read(path)
    table = {n: (np.delete(use, gone, 0), far) for n, (use, far) in table.items()}
    rng, parts = np.random.default_rng(200 + gone), []
    for use, far in table.values():
        now, v = s.swap(use, rng, 500), []
        for _ in range(1000):
            now = s.swap(now, rng, 25)
            v.append(s.rivals(now, far))
        parts.append(np.array(v))
    return s.mean([np.array(s.rivals(*v)) for v in table.values()]) - s.mean(parts).mean()


def main():
    path = sys.argv[1]
    clans, table = s.read(path)
    real = np.array([s.rivals(*v) for v in table.values()])
    r = s.mean([x for x in real])
    jobs = [(path, 1, 60, 7, 5000)] + [(path, seed, 1000, 50, 1500) for seed in (101, 102, 103, 104)]
    with ProcessPoolExecutor(5) as pool:
        out = list(pool.map(chain, jobs))
        again = np.array(list(pool.map(without, [(path, i) for i in range(len(clans))])))
    zs = []
    for (_, seed, start, step, k), parts in zip(jobs, out):
        z = s.mean([x for x in parts])
        zs.append(z)
        c = z - z.mean()
        half = [z[: k // 2].mean(), z[k // 2:].mean()]
        print(f"seed {seed:3}, start {start:4}, moves between draws {step:2}, draws {k}: null mean {z.mean():+.4f} (halves {half[0]:+.4f}, {half[1]:+.4f}), sd {z.std():.4f}, "
              f"neighbors r {np.mean(c[1:] * c[:-1]) / c.var():+.3f}, lowest {z.min():+.4f}, observed {r:+.4f}, as far or farther {np.sum(np.abs(c) >= abs(r - z.mean()))}")
    long = np.array(zs[1:])
    m = long.shape[1]
    within, between = long.var(1, ddof=1).mean(), m * long.mean(1).var(ddof=1)
    allz = long.ravel()
    print(f"four long chains: potential scale reduction {np.sqrt(((m - 1) / m * within + between / m) / within):.4f}, x{np.exp(r - allz.mean()):.3f} of chance, "
          f"p {(1 + np.sum(np.abs(allz - allz.mean()) >= abs(r - allz.mean()))) / (1 + allz.size):.5f}, observed lies {(r - allz.mean()) / allz.std():+.1f} sd from chance")
    # over clans: leave one out, chance level taken again without that clan
    null = np.concatenate([p for p in out[1:]], 1)
    def effect(keep):
        a, z = real[:, :, keep], null[:, :, :, keep]
        return a[:, 0].sum() / a[:, 1].sum() - (z[:, :, 0].sum((0, 2)) / z[:, :, 1].sum((0, 2))).mean()
    every = np.arange(len(clans))
    e, left = effect(every), np.array([effect(np.delete(every, i)) for i in every])
    n = len(every)
    for label, v in (("other clans kept in the shuffle", left), ("whole test repeated without the clan", again)):
        se = np.sqrt((n - 1) / n * np.sum((v - v.mean()) ** 2))
        print(f"jackknife over {n} clans, {label}: x{np.exp(e):.2f}, approximate 95% confidence interval, t on {n - 1} df, x{np.exp(e - 2.447 * se):.2f} to x{np.exp(e + 2.447 * se):.2f}; without one clan x{np.exp(v.min()):.2f} to x{np.exp(v.max()):.2f}")


if __name__ == "__main__":
    main()
