"""T-5829, attacks after the score. Rules: plan.md, "After the score". Uses score.py with other settings.

python3 -IB attack.py limit DATA     how far the limit on copies depends on the worlds, the cap, the scatter and single dates
python3 -IB attack.py gain DATA      the gain with other seeds, other blocks and worlds that keep more of the drift"""

import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s

CAPS = (0.2, 0.1, np.inf)
SHARES = (0.05, 0.1, 0.15, 0.2, 0.3)


class Dealt:
    """In place of the local move inside a made-up world: the codas of a whale are dealt anew over its places in the conversation"""

    def __init__(self, group):
        self.group = np.asarray(group)

    def draw(self, rng):
        out = np.arange(len(self.group))
        for g in range(self.group.max() + 1):
            at = np.flatnonzero(self.group == g)
            out[at] = rng.permutation(at)
        return out


LOCAL = s.Local


def world(rows, rng, size, keep=4, scatter=0.04):
    """A world of score.py that turns codas inside blocks of `keep`, or deals them anew if `keep` is 0"""
    s.BLOCK, s.SCATTER, s.Local = keep or 4, scatter, LOCAL if keep else Dealt
    made = s.world(rows, rng, "copy" if size else "none", size)
    s.BLOCK, s.SCATTER, s.Local = 4, 0.04, LOCAL
    return made


def near(rows, rng, moves, caps=CAPS, block=4, dates=()):
    """Height of the nearness for each cap, and with the first cap without each date"""
    ps, group, _ = s.repaired(rows)
    s.BLOCK = block
    out = {cap: s.height(*s.nearness(ps, group, rng, moves, cap)) for cap in caps}
    for d in dates:
        some, g, _ = s.without(ps, group, d)
        out[d] = s.height(*s.nearness(some, g, rng, moves, caps[0]))
    s.BLOCK = 4
    return out


def line(name, real, worlds):
    """worlds: {share: heights}. The limit by the rule of the plan"""
    best = None
    for size in sorted(SHARES, reverse=True):
        if np.mean(np.array(worlds[size]) > real) < 0.975:
            break
        best = size
    none = np.array(worlds[0])
    print(f"{name}: real height {real:+.2f} · worlds without an answer, middle {np.median(none):+.2f}, as high {(1 + sum(none >= real)) / (1 + len(none)):.3f} · nearer than the real table "
          + ", ".join(f"{size:.0%} copies {np.mean(np.array(worlds[size]) > real):.0%}" for size in SHARES) + f" · LIMIT {best}", flush=True)


def limits(rows, count=100):
    dates = sorted({r["date"] for r in rows if r["date"] != "2016-04-12"})
    studies = [("as planned, other seed", 4, 0.04, 4), ("worlds keep the drift over blocks of three", 3, 0.04, 4), ("over blocks of two", 2, 0.04, 4),
               ("over no block, dealt anew", 0, 0.04, 4), ("copies without scatter", 4, 0, 4), ("scatter 0.1", 4, 0.1, 4), ("scatter 0.2", 4, 0.2, 4),
               ("local move in blocks of two", 4, 0.04, 2), ("in blocks of eight", 4, 0.04, 8)]
    for k, (name, keep, scatter, block) in enumerate(studies):
        planned = k == 0
        days = dates if planned else ()
        real = near(rows, np.random.default_rng([1, k]), 9999 if not planned else 1999, block=block, dates=days)
        got = {size: [] for size in (0, *SHARES)}
        for j, size in enumerate(got):
            for i in range(count * (2 if size == 0 else 1)):
                rng = np.random.default_rng([2, k, j, i])
                got[size].append(near(world(rows, rng, size, keep, scatter), rng, 99, block=block, dates=days))
        for what in real:
            label = f"cap {what}" if not isinstance(what, str) else f"without {what}"
            line(f"{name}, {label}", real[what], {size: [g[what] for g in gs] for size, gs in got.items()})


def gains(rows, count=200):
    wanted = "renamed", "repaired", "without"

    def heights(table, rng, moves, block=4):
        s.BLOCK = block
        out = {}
        for name, way in (("renamed", s.renamed), ("repaired", s.repaired)):
            ps, group, fold = way(table)
            seen, drawn = s.last_turn(ps, group, fold, rng, moves)
            out[name] = s.height(seen.sum(), drawn)
        seen, drawn = s.last_turn(*s.without(ps, group, s.LARGEST), rng, moves)
        out["without"] = s.height(seen.sum(), drawn)
        s.BLOCK = 4
        return out

    for seed in range(1, 4):
        print(f"seed {seed}: " + ", ".join(f"{k} height {v:+.2f}" for k, v in heights(rows, np.random.default_rng([3, seed]), 1999).items()), flush=True)
    for k, (name, keep, block) in enumerate([("other worlds, as planned", 4, 4), ("worlds keep the drift over blocks of three", 3, 4), ("over blocks of two", 2, 4),
                                             ("local move in blocks of two", 4, 2), ("in blocks of eight", 4, 8)]):
        real = heights(rows, np.random.default_rng([4, k]), 4999, block)
        none = []
        for i in range(count):
            rng = np.random.default_rng([5, k, i])
            none.append(heights(world(rows, rng, 0, keep), rng, 99, block))
        p = {n: (1 + sum(w[n] >= real[n] for w in none)) / (1 + count) for n in wanted}
        fair = {"renamed": p["renamed"], "repaired": p["repaired"], "without": p["without"]}
        print(f"{name}: " + ", ".join(f"{n} height {real[n]:+.2f} p {p[n]:.3f}" for n in wanted) + f" · {s.verdict(fair)}", flush=True)


if __name__ == "__main__":
    {"limit": limits, "gain": gains}[sys.argv[1]](s.load(sys.argv[2]))
