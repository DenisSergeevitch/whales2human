"""Chosen after the score: each companion on its own, the nearest thing to a test of 1.2 minutes, and rests that end or begin in step. checks.py DIR"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorter_rest as r  # noqa: E402

w = r.w


def measure(name, lists, whales, **how):
    found = w.both(lists, whales, w.true_clock, np.random.default_rng(4), 2000, **how)
    value, chance, own, clocks = w.verdict(found)
    return f"  {name:50s} {value:.2f} {chance:.2f}  p {own:.3f} / {clocks:.3f}  minutes" + " {:+.1f} ({:+.1f} to {:+.1f})".format(*w.minutes(lists, whales, w.true_clock, found))


def one(job):
    folder, kind, x = job
    lists, whales = r.build(r.read(folder))
    if kind == "pair":                              # the other two whales are given empty lists: in no clear state, so not counted
        a, b = x
        lists = {k: v if k == "gulf" + b else (np.zeros(0), None) for k, v in lists.items()}
        return measure(f"{a} listens, {b} alone counts", lists, [y for y in whales if y[1] == a])
    if kind == "planted back":                      # what the score would be if rests beside hunting companions were x min shorter
        new = []
        for d, i, table in whales:
            on = np.nan_to_num(w.cue(lists, d, i, table[0, :, None], 0)[:, 0])
            table = table.copy()
            table[1] += x * on
            new.append((d, i, table))
        return measure(f"the real rests, {x:+.1f} min added beside hunters", lists, new)
    up = {k: t[0] for _, k, t in whales}            # rests that begin within x minutes of another whale's
    keep = []
    for d, i, table in whales:
        near = np.min([np.abs(table[0][:, None] - up[k]).min(1) for k in up if k != i], 0) <= 60 * x
        keep.append((d, i, table[:, ~near]))
    return measure(f"no other whale came up within {x} min", lists, keep)


if __name__ == "__main__":
    folder = sys.argv[1]
    r.read(folder)
    jobs = [(folder, "pair", (a, b)) for a in r.WHALES for b in r.WHALES if a != b]
    jobs += [(folder, "planted back", x) for x in (-.6, -1.2)] + [(folder, "alone", x) for x in (1, 2, 5)]
    print("share, chance, p own stays turned / clock moved")
    with ProcessPoolExecutor(6) as pool:
        print(*pool.map(one, jobs), sep="\n")
