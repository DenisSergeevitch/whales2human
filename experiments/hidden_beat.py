"""Usage: python3 -I experiments/hidden_beat.py DATA_DIR [--gate | --test] [--procs N]

Are codas labelled "another whale" that match the wearer's pulse interval really the wearer's? A hidden coda of the
wearer sits on its own beat: one usual interval after its last coda and one before its next. Implements
hidden-beat-plan.md on the recordings of T-1232, with the simulated recordings of miscredit.py, unchanged. DATA_DIR is
the one of miscredit.py. Nothing is written.

--gate prints how often hidden codas of the wearer and far codas sit on the beat, and the simulated recordings. It shows
nothing about the near codas. No flag prints the gate and then scores them. --test runs the self-tests.
"""

import argparse
import copy
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import miscredit as mc

AROUND, LEAST, BEAT = (
    3,
    3,
    (3 / 4, 4 / 3),
)  # wearer intervals on either side; how many must exist; parts of the usual one
KEPT = (
    1,
    0.8,
    0.65,
    0.5,
    0.35,
    0.2,
)  # part of the starts within 2 s of a near coda that a wearer that holds back makes
WORLDS = 400  # per cell with wrong labels; half as many with holding back
BEATS, SILENCE, JOINING, SHARE = range(
    4
)  # columns of a world: near codas on the beat, log ratio after near codas, joining


def usual(start, bout):
    """For every interval between two starts of the wearer: the median of those around it in the bout, without itself."""
    gap = np.where(bout[1:] == bout[:-1], np.diff(start), np.nan)
    n = len(gap)
    around = np.full((n, 2 * AROUND), np.nan)
    for c, k in enumerate(k for k in range(-AROUND, AROUND + 1) if k):
        i = np.arange(max(0, -k), min(n, n - k))
        same = (bout[i] == bout[i + k]) & (bout[i + 1] == bout[i + k + 1])
        around[i, c] = np.where(same, gap[i + k], np.nan)
    known = (~np.isnan(around)).sum(1) >= LEAST
    out = np.full(n, np.nan)
    out[known] = np.nanmedian(around[known], 1)
    return out


def on_beat(tag):
    """Codas labelled another whale that lie clear between two codas of the wearer whose beat is known: whether they are
    far, and whether they sit on the beat."""
    s, e, b, o = tag.start, tag.end, tag.bout, tag.others
    if len(s) < 2 or not len(o):
        return np.empty((0, 2), bool)
    i = np.searchsorted(s, o[:, 0], "right") - 1
    inside = (i >= 0) & (i < len(s) - 1)
    i, x, y, far = i[inside], o[inside, 0], o[inside, 1], tag.far[inside]
    beat = usual(s, b)[i]
    clear = (b[i] == b[i + 1]) & (e[i] < x) & (y < s[i + 1]) & ~np.isnan(beat)
    before, after = (x - s[i])[clear] / beat[clear], (s[i + 1] - x)[clear] / beat[clear]
    hit = (np.minimum(before, after) > BEAT[0]) & (np.maximum(before, after) < BEAT[1])
    return np.column_stack((far[clear], hit))


def share(tags, far):
    """Number of clear near (or far) codas, and how many sit on the beat."""
    some = np.concatenate([on_beat(t) for t in tags])
    some = some[some[:, 0] == far]
    return len(some), int(some[:, 1].sum())


def hidden(tags):
    """The same for the wearer's own codas, each hidden in turn."""
    n = hit = 0
    for t in tags:
        s, b = t.start, t.bout
        for i in range(1, len(s) - 1):
            if b[i - 1] == b[i] == b[i + 1]:
                keep = np.arange(len(s)) != i
                beat = usual(s[keep], b[keep])[i - 1]
                if not np.isnan(beat):
                    parts = (s[i] - s[i - 1]) / beat, (s[i + 1] - s[i]) / beat
                    n, hit = n + 1, hit + (min(parts) > BEAT[0] and max(parts) < BEAT[1])
    return n, hit


_JOB = {}


def hold(tag, rng, kept, back):
    """The wearer makes only this part of its starts within 2 s of the end of a near coda. The others are lost, or come
    back 2 to 4 s after that end if there is room. As in miscredit.world, but after near codas only."""
    t, ends = copy.copy(tag), np.append(-np.inf, np.sort(tag.others[~tag.far, 1]))
    last = ends[np.searchsorted(ends, t.start, "right") - 1]
    own = (t.start - last >= mc.CUE) | (rng.random(len(t.start)) < kept)
    if back:
        new, long = last + rng.uniform(*mc.BACK, len(own)), t.end - t.start
        move = ~own & (new + long < np.append(t.start[1:], np.inf))
        t.start, t.end = np.where(move, new, t.start), np.where(move, new + long, t.end)
        own |= move
    t.start, t.end, t.bout, t.bad = t.start[own], t.end[own], t.bout[own], t.bad[own]
    return t


def statistics(tags):
    n, hit = share(tags, False)
    ratios = mc.measure(tags)
    return hit / max(n, 1), ratios[mc.CLOSE], ratios[mc.JOINING]


def one(job):
    name, kind, level, joins, number, wrong = job
    seed = (mc.SEED, 3, number, *(round(1000 * x) for x in (level, joins, wrong)), *kind.encode(), *name.encode())
    rng = np.random.default_rng(seed)
    tags, got = mc.world(_JOB[name], rng, joins=joins, share=level if kind == "mistakes" else wrong)
    if kind != "mistakes":
        tags = [hold(t, rng, level, kind == "returns") for t in tags]
    return *statistics(tags), got


def simulate(cells, procs):
    """{(set, kind, level, joins, share of wrong labels besides): one row of statistics per simulated recording}"""
    jobs = [(*k[:4], i, k[4]) for k, n in cells.items() for i in range(n)]
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        got = iter(pool.map(one, jobs, chunksize=20))
    return {k: np.array([next(got) for _ in range(n)]) for k, n in cells.items()}


def worlds(cohorts, procs):
    _JOB.update(cohorts)
    size = {(name, "mistakes", f, j, 0): WORLDS for name in cohorts for f in mc.SHARES for j in mc.JOINS}
    size |= {(name, a, k, j, 0): WORLDS // 2 for name in cohorts for a in mc.ANSWERS for k in KEPT for j in mc.JOINS}
    return simulate(size, procs)


def alike(made, name, kinds, seen, column):
    """Of the simulated recordings under one explanation, the one in forty most like these in this column and joining."""
    pool = np.concatenate([w for k, w in made.items() if k[0] == name and k[1] in kinds])
    scale = pool[:, [column, JOINING]].std(0)
    off = (((pool[:, [column, JOINING]] - np.asarray(seen)[[column, JOINING]]) / scale) ** 2).sum(1)
    n = len(pool) // mc.MATCHED
    return pool[np.argpartition(off, n)[:n]]


def verdict(made, name, seen):
    """p of wrong labels: with as many near codas on the beat, how often is the silence after near codas as deep?
    p of holding back after near codas: with as deep a silence, how often are as many near codas on the beat?"""
    a, b = alike(made, name, ("mistakes",), seen, BEATS), alike(made, name, mc.ANSWERS, seen, SILENCE)
    return (1 + (a[:, SILENCE] <= seen[SILENCE]).sum()) / (1 + len(a)), (1 + (b[:, BEATS] >= seen[BEATS]).sum()) / (
        1 + len(b)
    )


def gate(cohorts, procs):
    print("== On the wearer's beat")
    for name, tags in cohorts.items():
        (n, hit), (m, far) = hidden(tags), share(tags, True)
        print(
            f"  {name}: hidden codas of the wearer {hit} of {n} ({100 * hit / n:.0f}%); far codas {far} of {m} ({100 * far / m:.1f}%); near codas to be looked at: {share(tags, False)[0]}"
        )
    made = worlds(cohorts, procs)
    print("== Simulated recordings with 30% joins, median (5-95%): near codas on the beat; starts after near codas")
    for (name, kind, level, j, _), w in made.items():
        if j == 0.3:
            what = (
                f"{100 * w[:, SHARE].mean():4.1f}% wrong labels"
                if kind == "mistakes"
                else f"makes {level:.2f} of its starts after near codas, the rest {kind}"
            )
            beat, quiet = (
                100 * np.percentile(w[:, BEATS], (50, 5, 95)),
                np.exp(np.percentile(w[:, SILENCE], (50, 5, 95))),
            )
            print(
                f"  {name}, {what}: "
                + "{:.0f}% ({:.0f}-{:.0f}); ".format(*beat)
                + "{:.2f} ({:.2f}-{:.2f})".format(*quiet)
            )
    print(f"== How often each reading comes out, by what is true in the recordings: {'; '.join(mc.READINGS.values())}")
    truth = (
        [("mistakes", f, 0) for f in (0.05, 0.1, 0.2)]
        + [(a, k, 0) for a in mc.ANSWERS for k in (0.65, 0.5, 0.35)]
        + [("lost", 0.65, 0.05)]
    )
    more = simulate(
        {
            (name, kind, level, j, wrong): WORLDS // 2
            for name in cohorts
            for kind, level, wrong in truth
            for j in (0.31, 0.39)
        },
        procs,
    )
    for (name, kind, level, j, wrong), w in more.items():
        got = [mc.reading(verdict(made, name, x)) for x in w]
        what = (
            f"{100 * level:.0f}% wrong labels"
            if kind == "mistakes"
            else f"makes {level} after near codas, the rest {kind}"
            + (f", and {100 * wrong:.0f}% wrong labels" if wrong else "")
        )
        print(
            f"  {name}, {what}, {100 * j:.0f}% joins: "
            + "; ".join(f"{got.count(x) / len(got):.2f}" for x in mc.READINGS.values())
        )
    return made


def score(cohorts, made):
    for name, tags in cohorts.items():
        seen, (n, hit), (a, own), (b, far) = statistics(tags), share(tags, False), hidden(tags), share(tags, True)
        print(
            f"== {name}, real: {hit} of {n} near codas sit on the beat ({100 * hit / n:.1f}%); starts after near codas {np.exp(seen[SILENCE]):.2f}"
        )
        print(
            f"  measured by hidden codas and far codas, about {100 * (hit / n - far / b) / (own / a - far / b):.0f}% of these near codas are the wearer's"
        )
        some = alike(made, name, ("mistakes",), seen, BEATS)
        print(
            "  wrong labels in the simulated recordings that put as many on the beat: {:.1f} to {:.1f}% of all labels".format(
                *(100 * np.percentile(some[:, SHARE], (5, 95)))
            )
        )
        print(
            "  their starts after near codas: {:.2f} ({:.2f}-{:.2f})".format(
                *np.exp(np.percentile(some[:, SILENCE], (50, 5, 95)))
            )
        )
        other = alike(made, name, mc.ANSWERS, seen, SILENCE)
        print(
            "  near codas on the beat if the wearer holds back after near codas, with the same silence: {:.1f}% ({:.1f}-{:.1f})".format(
                *(100 * np.percentile(other[:, BEATS], (50, 5, 95)))
            )
        )
        p = verdict(made, name, seen)
        print(f"  p of wrong labels {p[0]:.4f}, p of holding back after near codas {p[1]:.4f}")
        print(f"  READING: {mc.reading(p)}")


def self_test():
    rng = np.random.default_rng(1)
    t = mc.toy(rng, 400, 1)[0]
    t.start = np.cumsum(rng.uniform(4.5, 5.5, 400))  # a steady beat of 5 s
    t.end = t.start + 1
    assert (
        np.allclose(usual(np.arange(9.0) * 5, np.zeros(9, int)), 5)
        and np.isnan(usual(np.arange(3.0), np.zeros(3, int))).all()
    )
    n, hit = hidden([t])
    assert n > 380 and hit / n > 0.95
    s = np.sort(rng.uniform(0, t.start[-1], 400))
    t.others, t.far, t.their_bout = np.column_stack((s, s + 0.5)), np.zeros(400, bool), np.zeros(400, int)
    t.own_far = np.zeros(400, bool)
    n, hit = share([t], False)
    assert n > 100 and hit / n < 0.05  # a coda inside a normal interval cannot be a whole beat from both ends
    made, _ = mc.world([t], rng, share=0.2)
    n, hit = share(made, False)
    assert hit > 40  # most of the 80 hidden codas are found, not those beside another hidden one
    quiet = hold(t, rng, 0.0, False)
    ends = np.sort(t.others[:, 1])
    since = quiet.start - np.append(-np.inf, ends)[np.searchsorted(ends, quiet.start, "right")]
    assert (since >= mc.CUE).all() and 100 < len(quiet.start) < 400
    t.far[:] = True
    assert len(hold(t, rng, 0.0, False).start) == 400  # nothing is held back after far codas
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.test:
        return self_test()
    cohorts = mc.load(args.data)
    made = gate(cohorts, args.procs)
    if not args.gate:
        score(cohorts, made)


if __name__ == "__main__":
    main()
