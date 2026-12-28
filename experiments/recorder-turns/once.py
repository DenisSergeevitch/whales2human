"""After the score, so without a vote: turns.py counts a turn twice. What is left if it is counted once?

If a recorder turns, the drift that we heard of a whale has the turn in it already, and turns.py puts another one on top (found by @codeproger in #3667).
Here the whales' own drift is made smaller first, until own drift and turn together are as large (root mean square) as what was heard. If a turn alone
would be larger than that, nothing is left of the own drift and the turn is made smaller. Strangers come from the own recorder, as in after.py.

  python3 once.py seasons [--ships FOLDER] [--whales FOLDER] [--tries TIMES]   all seasons, with the turn counted twice and once
  python3 once.py made-up [--whales FOLDER] [--tries TIMES]                    seasons in which a turn makes all of the likeness: how often does the test deny it, and why too often?

Folders as in turns.py."""
import argparse
from pathlib import Path

import numpy as np

import after as A
import turns as T

MADE = 1000         # made-up seasons
SEASONS = (("far-first-test", "hat", {"AMAR381": "HAT2018-381", "AMAR509": "HAT2017-509"}), ("far-test", "hat", {"AMAR501": "HAT2018-501"}), ("far-development", "hat", {"AMAR378": "HAT2019-378"}),
           ("far-test", "vac", {"AMAR510": "VAC2018-510"}), ("far-development", "vac", {"AMAR510": "VAC2019-510"}),
           ("recount-tracks", "hat", {"AMAR501": "HAT2018-501"}), ("recount-tracks", "vac", {"AMAR510": "VAC2018-510"}))       # with the corrected directions of T-2986


def line(w):
    """Drift in degrees a minute and its error, as in turns.z. A steady turn changes the drift and never the error."""
    t = (w[:, 0] - w[:, 0].mean()) / 60
    b = t @ w[:, 1] / (t @ t)
    r = w[:, 1] - w[:, 1].mean() - b * t
    return b, np.sqrt(2 * max(r @ r / max(len(t) - 2, 1), 0.05 ** 2) / (t @ t))


class Season:
    """Pairs of whales, and for both whales of each pair all pieces of strangers of the own recorder that turns.tries could draw."""

    def __init__(self, folder, table, site):
        whales = {k: v for k, v in T.read(folder / f"{table}.csv.gz").items() if k[1].startswith(site)}
        self.pairs = T.pairs(whales)
        self.score, self.recordings = T.score(self.pairs), sorted({k[0] for k in whales})
        place = {n: i for i, n in enumerate(self.recordings)}
        self.recorder = np.array([n.split(".")[0] for n in self.recordings])
        self.of = np.array([place[p[0]] for p in self.pairs])
        self.cos = np.array([p[2] for p in self.pairs])
        home = {id(w): place[k[0]] for k, v in whales.items() for w in v}
        self.sides = []
        for (*_, p, q), near in zip(self.pairs, A.same_recorder(self.pairs, whales)):
            both = []
            for keep, pool in zip((p, q), near):
                rows, first = [], []
                for w in pool:
                    m = min(len(w), len(p), len(q))
                    first.append((len(rows), len(w) - m + 1))
                    rows += [(*line(keep[:m]), *line(w[a:a + m]), home[id(w)]) for a in range(len(w) - m + 1)]
                both.append((np.array(rows).reshape(-1, 5), np.array(first).reshape(-1, 2)))
            self.sides.append(both)

    def draw(self, side, times, rng):
        """For each try and pair the kept whale and a stranger: drift and error of both, recording of the stranger."""
        out = np.full((times, len(self.pairs), 5), np.nan)
        for k, both in enumerate(self.sides):
            for s, (rows, first) in enumerate(both):
                at = np.flatnonzero(side[:, k] == s)
                if len(rows) and len(at):
                    a, n = first[rng.integers(len(first), size=len(at))].T
                    out[at, k] = rows[a + rng.integers(n)]
        return out

    def scores(self, a, ea, b, eb):
        n = self.cos * np.clip(a / ea, -3, 3) * np.clip(b / eb, -3, 3)
        return np.nansum(n, 1) / np.nansum(abs(n), 1)

    def heard(self, x, name):
        """Root mean square of the drift in the tries without a turn, at the recorder of each pair."""
        out = np.empty(len(self.pairs))
        for r in np.unique(name):
            out[name == r] = np.sqrt(np.nanmean(x[:, name == r][:, :, [0, 2]] ** 2))
        return out

    def turns(self, pools, times, rng):
        """One rate for each recording and try, from the pool of its recorder."""
        return np.stack([rng.choice(pools[r], times) if isinstance(pools[r], np.ndarray) else rng.normal(0, pools[r], times) for r in self.recorder], 1)


def size(pool):
    return T.rms(pool) if isinstance(pool, np.ndarray) else pool


def parts(heard, turn):
    """What is left of the own drift, and by how much the turn is cut."""
    return np.sqrt(np.clip(1 - turn ** 2 / heard ** 2, 0, None)), np.minimum(1, heard / np.maximum(turn, 1e-9))


def share(s, pools, times, rng, once):
    x = s.draw(rng.integers(2, size=(times, len(s.pairs))), times, rng)
    name = s.recorder[s.of]
    own, cut = parts(s.heard(x, name), np.array([size(pools[r]) for r in name])) if once else (1.0, 1.0)
    r = cut * s.turns(pools, times, rng)[:, s.of]
    v = s.scores(own * x[:, :, 0] + r, x[:, :, 1], own * x[:, :, 2] + r, x[:, :, 3])
    return (v >= s.score).mean()


def seasons(args):
    kept = [r for name, passes in T.load(args.ships).items() if any(name in v for v in T.SITES.values()) for r in A.looked(name, passes)]
    for table, site, full in SEASONS:
        s = Season(args.ships if table == "recount-tracks" else args.whales, table, site)
        name, rng = s.recorder[s.of], np.random.default_rng(1)
        heard = s.heard(s.draw(rng.integers(2, size=(2000, len(name))), 2000, rng), name)
        print(f"\n{table} {site}: {len(name)} pairs, score {s.score:+.2f}. " + ", ".join(f"{full[r]}: {(name == r).sum()} pairs, heard drift {heard[name == r][0]:.2f}" for r in np.unique(name)))
        here = [r for r in kept if r[0] in T.SITES[site]]
        calm = [r for r in here if A.RULES["no jump"](r)]
        pools = {"no turn": dict.fromkeys(full, 0.0),
                 "ships by the plan": dict.fromkeys(full, np.array([r[4] for r in here])),
                 "ships without jumps": dict.fromkeys(full, np.array([r[4] for r in calm])),
                 "ships without jumps, each recorder its own": {k: np.array([r[4] for r in calm if r[0] == v]) for k, v in full.items()}}
        for k, (what, pool) in enumerate(pools.items()):
            a, b = (share(s, pool, args.tries, np.random.default_rng((3294, k)), once) for once in (False, True))
            sizes = " and ".join(sorted({f"{size(v):.2f}" for v in pool.values()}))
            print(f"  {what:43s} {sizes:13s} degrees a minute: as high as the whales in {a:6.1%} counted twice, {b:6.1%} counted once", flush=True)
        need = [(x, share(s, dict.fromkeys(full, x), args.tries, np.random.default_rng((3294, 9)), True)) for x in np.arange(0.05, 2, 0.05)]
        say = ", ".join(f"{x:.2f}: {v:.1%}" for x, v in need if round(x * 100) in (25, 50, 75, 100, 150))
        print(f"  counted once, turns of {say}. 5% are reached from {next(x for x, v in need if v >= 0.05):.2f} on", flush=True)


def made_up(args):
    """Both whales of each pair are strangers here, so they share nothing but the turn of the recorder, which is put into all recordings.
    Two more columns tell why the test denies it too often even when it counts the turn once. In one the tries take the own drift as it was before
    the turn was put in. In the other all own drifts of the season are normal numbers of the same size."""
    for table, site, _ in SEASONS[:5]:
        s = Season(args.whales, table, site)
        rng, more, name, real, say = np.random.default_rng((3294, 77)), np.random.default_rng((3294, 78)), s.recorder[s.of], s.score, []
        heard = s.heard(s.draw(rng.integers(2, size=(2000, len(name))), 2000, rng), name)
        for turn in (0.35, 0.5, 0.75, 1.0):
            if turn >= heard.min():
                continue
            own, denied = parts(heard, turn)[0], np.zeros(4)
            for _ in range(MADE):
                rate = rng.normal(0, turn, len(s.recordings))
                pair = [s.draw(np.full((1, len(name)), side), 1, rng)[0, :, 2:4] for side in (1, 0)]           # a stranger near the first whale, one near the second
                calm = [own * b for b, _ in (x.T for x in pair)]
                pair = [(own * b + rate[s.of], e) for b, e in (x.T for x in pair)]
                s.score = s.scores(*(x[None] for one in pair for x in one))[0]
                side = rng.integers(2, size=(args.tries, len(name)))
                x = s.draw(side, args.tries, rng)
                for k in (0, 1):
                    x[:, :, k] = np.where(np.isnan(x[:, :, 2]), np.nan, np.where(side == 0, pair[0][k], pair[1][k]))
                was = np.where(np.isnan(x[:, :, 2]), np.nan, np.where(side == 0, *calm)), own * x[:, :, 2]
                x[:, :, 2] = own * x[:, :, 2] + rate[np.nan_to_num(x[:, :, 4]).astype(int)]
                new = rng.normal(0, turn, (args.tries, len(s.recordings)))[:, s.of]
                for k, (c, f) in enumerate(((1.0, 1.0), parts(s.heard(x, name), turn))):
                    denied[k] += (s.scores(c * x[:, :, 0] + f * new, x[:, :, 1], c * x[:, :, 2] + f * new, x[:, :, 3]) >= s.score).mean() < 0.05
                denied[2] += (s.scores(was[0] + new, x[:, :, 1], was[1] + new, x[:, :, 3]) >= s.score).mean() < 0.05
                there, two = heard * own, more.normal(size=(2, len(name)))                                  # the same season, with normal own drifts
                s.score = s.scores(*(x[None] for b, (_, e) in zip(two, pair) for x in (there * b + rate[s.of], e)))[0]
                x[:, :, 0] = np.where(np.isnan(x[:, :, 2]), np.nan, there * np.where(side == 0, *two) + rate[s.of])
                x[:, :, 2] = np.where(np.isnan(x[:, :, 2]), np.nan, there * more.normal(size=side.shape) + rate[np.nan_to_num(x[:, :, 4]).astype(int)])
                c, f = parts(s.heard(x, name), turn)
                denied[3] += (s.scores(c * x[:, :, 0] + f * new, x[:, :, 1], c * x[:, :, 2] + f * new, x[:, :, 3]) >= s.score).mean() < 0.05
            s.score = real
            twice, once, known, normal = denied / MADE
            say.append(f"turns of {turn:.2f}: {twice:.1%} counted twice, {once:.1%} counted once ({known:.1%} with the own drift known, {normal:.1%} with normal own drifts)")
        print(f"{table} {site}, {len(name)} pairs, heard drift {heard.min():.2f}. A turn makes it all, and the test denies it in ... " + "; ".join(say), flush=True)


if __name__ == "__main__":
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("what", choices=("seasons", "made-up"))
    ask.add_argument("--ships", type=Path, default=T.HERE.parent / "whale-minutes")
    ask.add_argument("--whales", type=Path, default=T.HERE.parent / "adeon")
    ask.add_argument("--tries", type=int, default=0)
    args = ask.parse_args()
    args.tries = args.tries or {"seasons": 10000, "made-up": 200}[args.what]
    {"seasons": seasons, "made-up": made_up}[args.what](args)
