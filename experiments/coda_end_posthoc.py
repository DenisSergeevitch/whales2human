"""Usage: python3 -I experiments/coda_end_posthoc.py DATA_DIR [--profile | --silence] [--sims N] [--procs N]

Post hoc, after coda_end.py was scored; nothing here enters the reading. Imports that scorer unchanged (see it for
DATA_DIR). By default: in how many simulated data sets of each world is the end edge's z as small as the one observed?
--profile asks this for the excess as it really is, as @DenisSergeevitch did in review: most of it comes within 0.6 s,
while nearly every cue coda still runs. --silence asks @abarsegov's question instead: a listener cannot see a coda's
end, only silence. Do starts depend on whether the other coda sounds over yet?
"""

import argparse
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import coda_end as ce

NAMES = (
    "locked to the start, HR 1.9 then 0.73",
    "locked to the end, HR 1.9 then 0.73",
    "the same, the end noticed 0.3 s late",
    "joining locked to the end, no holding back",
    "joining locked to the start, holding back 0.73 to the end",
)

RULES = {  # when a listener might take a coda for over: s without a click, and clicks it must have heard by then
    "0.3 s of silence": (0.3, 1),
    "0.45 s of silence": (0.45, 1),
    "0.3 s of silence after three clicks": (0.3, 3),
}


def patterns(d, parents):
    """Click times of every cue coda from its own start, one row each, padded with infinity."""
    found = []
    for v in d.views:
        lib, _, ctx, _ = parents[v["cohort"]]
        cues = [r for r in ctx[v["tag"]]["group"] if r["complete"] and r["focal"] == (v["family"] == ce.OTHERS)]
        for start, dur in zip(d.start[v["slice"]], d.dur[v["slice"]], strict=True):
            same = [r for r in cues if abs(r["start"] / lib.U - start) < 1e-6]  # two codas can begin at once
            r = min(same, key=lambda r: abs((r["end"] - r["start"]) / lib.U - dur))
            found.append([(c - r["clicks"][0]) / lib.U for c in r["clicks"]])
            assert abs(found[-1][-1] - dur) < 1e-3
    out = np.full((len(found), max(map(len, found))), np.inf)
    for row, times in zip(out, found, strict=True):
        row[: len(times)] = times
    return out


def silence_test(d, r, clicks, n=1999):
    """z and p of the starts before the latest cue coda sounds over by each of RULES, whole click patterns shuffled."""
    _, w = ce.fit(ce.base_terms(d, r, d.block), r)
    heard = np.flatnonzero((r["cue"] >= 0) & (r["lag"] <= ce.EDGES[-1]))
    lag, cue, gain = r["lag"][heard], r["cue"][heard], r["is_start"][heard] - w[heard]

    def excess(order):
        times = clicks[order[cue]]
        n = (times <= lag[:, None]).sum(1)
        last = np.take_along_axis(times, n[:, None] - 1, 1)[:, 0]
        return [gain[(lag - last <= s) | (n < least)].sum() for s, least in RULES.values()]

    rng, whole = np.random.default_rng(ce.SEED), np.arange(len(d.dur))
    at = np.argsort(d.block, kind="stable")
    u, null = np.array(excess(whole)), []
    for _ in range(n):
        order = whole.copy()
        order[at] = np.lexsort((rng.random(len(whole)), d.block))
        null.append(excess(order))
    null = np.array(null)
    z, z0 = (u - null.mean(0)) / null.std(0), np.abs((null - null.mean(0)) / null.std(0))
    return z, (1 + (z0 >= np.abs(z) - 1e-9).sum(0)) / (1 + n)


def profile_worlds(d, r):
    """Log hazards of all compared silences in five worlds, fitted to the real comparison sets by direction. Prints the
    starts soon after a cue coda began, and those expected from the listener's own rhythm and recent calling alone."""
    X, bins = ce.base_terms(d, r, d.block), len(ce.EDGES) - 1
    lags, recent = X[:, :bins], X[:, bins : bins + 4]
    since = np.where(r["cue"] >= 0, r["lag"] - d.dur[np.maximum(r["cue"], 0)], np.inf)
    runs, over = since <= 0, (since > 0) & (since <= ce.WINDOW)
    wearer = np.array([d.of(i, "family") == ce.WEARER for i in range(len(d.E))])[r["silence"]]
    sides = {ce.WEARER: wearer, ce.OTHERS: ~wearer}

    def fitted(*terms):
        x = np.column_stack([t * side[:, None] for t in terms for side in sides.values()])
        beta, w = ce.fit(x, r)
        return x @ beta, w

    usual, w = fitted(recent)
    for name, side, lo, hi in (
        *((name, side, *lags) for name, side in sides.items() for lags in ((0, 0.6), (0.6, 1))),
        ("both", np.ones(len(w), bool), 0, 1),
    ):
        rows = [side & ce.within(r["lag"], lo, hi) & now for now in (runs, ~runs)]
        a, b = (f"{r['is_start'][q].sum()} starts against {w[q].sum():.1f} expected" for q in rows)
        print(f"  {name}, {lo}-{hi} s after a cue coda began: {a} while it ran, {b} after it had ended")
    steady, early = usual + np.log(ce.JOINING) * runs, lags[:, :5] * runs[:, None]
    return {
        "1.9 while it runs": steady,
        "1.9 while it runs, then 0.73 for 2 s": steady + np.log(0.73) * over,
        "every lag as observed, running or not": fitted(recent, lags)[0],
        "the excess of the first second as observed, but only while it runs": fitted(recent, early)[0],
        "the same, and the shortage as observed for 2 s after its end": fitted(recent, early, over[:, None])[0],
    }


def redrawn(seed):
    """z and p of the end edge when every start is given to one of the silences compared with it, by their hazards."""
    d, r, eta = (ce._JOB[k] for k in ("d", "r", "eta"))
    first = np.flatnonzero(np.diff(r["start"], prepend=-1))
    v = eta + np.random.default_rng(seed).gumbel(size=len(eta))
    best = np.repeat(np.maximum.reduceat(v, first), np.diff(np.append(first, len(v))))
    t = ce.shuffle_test(d, dict(r, is_start=v == best), n=199, seed=seed)[0]
    return t["z"], t["p"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--silence", action="store_true")
    ap.add_argument("--profile", action="store_true")
    ap.add_argument("--sims", type=int, default=400)
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    views, parents, _, _ = ce.load(args.data)
    d = ce.Data(views)
    r = ce.risk_rows(d)
    if args.silence:
        clicks = patterns(d, parents)
        cuts = {f: ce.only(r, lambda i, f=f: d.of(i, "family") == f) for f in (ce.WEARER, ce.OTHERS)}
        for name, q in {"pooled": r, **cuts}.items():
            z, p = silence_test(d, q, clicks)
            for rule, a, b in zip(RULES, z, p, strict=True):
                print(f"  {name}, not over until {rule}: z {a:+.4f}, p {b:.4f}")
        return
    seen = ce.shuffle_test(d, r)[0]["z"]
    if args.profile:
        worlds = profile_worlds(d, r)
        print(f"observed end edge z {seen:+.4f}; share of {args.sims} redrawn data sets per world with more starts")
        print("while the coda runs at p <= 0.05, and share with a z as small as observed or smaller")
        for k, (name, eta) in enumerate(worlds.items()):
            ce._JOB.update(d=d, r=r, eta=eta)
            seeds = [10**7 * (k + 1) + s for s in range(args.sims)]
            with multiprocessing.get_context("fork").Pool(args.procs) as pool:
                z, p = np.array(pool.map(redrawn, seeds, chunksize=2)).T
            found, flat = ((p <= 0.05) & (z > 0)).mean(), (z <= seen).mean()
            print(f"  {name}: {found:.4f} and {flat:.4f}; median z {np.median(z):+.2f}", flush=True)
        return
    g = ce.Grid(d)
    print(f"observed end edge z {seen:+.4f}; share of {args.sims} simulated data sets with a z that small or smaller")
    for k, name in enumerate(NAMES):
        spec = ce.WORLDS[name]
        ce._JOB.update(d=d, grid=g, spec=spec, go=g.rate * ce.multiplier(spec, g.lag, g.since, g.long_block))
        seeds = [10**6 * (k + 1) + s for s in range(args.sims)]
        with multiprocessing.get_context("fork").Pool(args.procs) as pool:
            z = np.array(pool.map(ce.one_world, seeds, chunksize=2))[:, 0, 0]
        low, middle = np.percentile(z, [5, 50])
        print(f"  {name}: {(z <= seen).mean():.4f}; 5th percentile of z {low:+.2f}, median {middle:+.2f}", flush=True)


if __name__ == "__main__":
    main()
