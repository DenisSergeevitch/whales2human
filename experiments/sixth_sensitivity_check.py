"""Recount the shift distributions and check selected T-38 refits independently.

Shares the original sample and features in sixth.py. Use --all-max for
2,000 maximum-alignment draws per sample.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from pathlib import Path
from random import Random
import sys

import numpy as np
from scipy.special import expit

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from sixth import sample


def offsets(rows):
    groups = defaultdict(list)
    for i, p in enumerate(rows):
        groups[p.day, p.a.rec, p.a.role, p.a.t[4] - p.a.start < 600_000_000].append(i)
    mixed = []
    histograms = {}
    for key, ids in groups.items():
        # A at index i goes to B at index i+k, with wraparound.
        n = len(ids)
        cue = [rows[i].a.six for i in ids]
        outcome = [rows[i].b.six for i in ids]
        hits = [sum(outcome[(i + k) % n] for i, bit in enumerate(cue) if bit) for k in range(n)]
        histograms[key] = Counter(hits)
        peak = max(hits)
        winners = [k for k, h in enumerate(hits) if h == peak]
        if len(set(cue)) > 1:
            mixed.append((ids, cue, winners))

    def draws():
        rng = Random(382026)
        while True:
            best = [p.a.six for p in rows]
            for ids, cue, winners in mixed:
                k = rng.choice(winners)
                for i, bit in enumerate(cue):
                    best[ids[(i + k) % len(ids)]] = bit
            yield best

    return histograms, draws()


def distribution(histograms, level, weight):
    """Each shared quantile starts at zero and jumps at its exact CDF boundaries."""
    jumps = defaultdict(Counter)
    for key, counts in histograms.items():
        events = jumps[key[:level]]  # date, date+file, or entire group key
        mass = {j: n * weight**j for j, n in counts.items()} if weight else {max(counts): 1}
        start, previous = Fraction(0), 0
        for j in sorted(mass):
            events[start] += j - previous
            start += Fraction(mass[j], sum(mass.values()))
            previous = j
    # Multiply probability generating polynomials for independent units.
    result = np.array([Fraction(1)], dtype=object)
    for events in jumps.values():
        end, total = Fraction(1), sum(events.values())
        coeff = [Fraction(0)] * (total + 1)
        for start in sorted(events, reverse=True):
            coeff[total] += end - start
            total -= events[start]
            end = start
        result = np.convolve(result, coeff)
    if sum(result) != 1:
        raise ArithmeticError("Lost probability")
    return result


def recount(histograms, level, observed, name, reference=None):
    null = distribution(histograms, level, 1)
    cutoff = next((j for j, p in enumerate(null) if p and 20 * sum(null[j:]) <= 1), len(null))
    reference = cutoff if reference is None else reference
    laws = [null] + [distribution(histograms, level, w) for w in (2, 4, None)]
    print(name, "cutoff", cutoff if cutoff < len(null) else "none",
          "observed_tail", f"{float(sum(null[observed:])):.8f}",
          "at_independent", f"{float(sum(null[reference:])):.8f}",
          "means", *(f"{float(sum(j * x for j, x in enumerate(p))):.8f}" for p in laws),
          "reach", *(f"{float(sum(p[cutoff:])):.8f}" for p in laws))
    return cutoff


def refit(rows, draws, name, repetitions):
    x = np.array([p.features for p in rows])
    y = np.array([p.b.six for p in rows])
    days = np.array([p.day for p in rows])

    def fit(values, train):
        z = values[:, np.ptp(values[train], axis=0) > 0]
        z = (z - z[train].mean(axis=0)) / z[train].std(axis=0)
        z = np.column_stack((z, np.ones(len(z))))

        # Iteratively reweighted least squares, with a penalty row per slope.
        beta = np.zeros(z.shape[1])
        penalty = np.eye(len(beta))[:-1] * np.sqrt(10)
        for _ in range(60):
            eta = z[train] @ beta
            p = expit(eta)
            weight = np.sqrt(p * expit(-eta))
            design = np.vstack((weight[:, None] * z[train], penalty))
            target = np.r_[weight * eta + (y[train] - p) / weight, np.zeros(len(penalty))]
            new = np.linalg.lstsq(design, target, rcond=None)[0]
            if np.linalg.norm(new - beta) < 1e-11:
                return expit(z[~train] @ new), new[-2]
            beta = new
        raise ArithmeticError("Least squares fit did not converge")

    def losses(values):
        scores = []
        for d in sorted(set(days)):
            prob, _ = fit(values, days != d)
            scores.append(np.mean((prob - y[days == d])**2))
        return np.array(scores)

    baseline = losses(x)

    def evaluate(cue, label=None):
        values = np.column_stack((x, cue))
        _, slope = fit(values, np.ones(len(y), dtype=bool))
        gain = baseline - losses(values)
        wins = sum(gain > 0)
        if label:
            print(name, label, "pairs", len(rows), "J", y @ cue, "slope", f"{slope:+.8f}",
                  "gain", f"{gain.mean():+.8f}", "wins", wins)
        return gain.mean(), slope > 0 and wins * 3 >= 2 * len(gain)

    evaluate([p.a.six for p in rows], "original")
    results = [evaluate(next(draws), "first_max" if i == 0 else None) for i in range(repetitions)]
    if repetitions > 1:
        passed = [ok for gain, ok in results if gain >= .005]
        print(name, "draws", repetitions, "gain_only", len(passed), "all_three", sum(passed),
              "mean_gain", f"{np.mean([g for g, _ in results]):+.8f}")


def main(folder, repetitions):
    with redirect_stdout(StringIO()):
        rows = sample(folder)
    hist, draws = offsets(rows)
    observed = sum(p.a.six * p.b.six for p in rows)
    print("Means and reach probabilities in order of weight 1, 2, 4, max")
    cut = recount(hist, 4, observed, "independent")
    recount(hist, 2, observed, "recording", cut)
    recount(hist, 1, observed, "date", cut)
    for day in sorted({p.day for p in rows}):
        subset = {key: counts for key, counts in hist.items() if key[0] != day}
        recount(subset, 4, sum(p.a.six * p.b.six for p in rows if p.day != day), "omit_" + day)
    refit(rows, draws, "all", repetitions)
    for label, sub in (
        ("release", [p for p in rows if not (p.b.rec == "sw106a004_31356"
                                            and p.b.row in (3230, 3232, 3234, 3236))]),
        ("six_dates", [p for p in rows if p.day not in {"sw106a", "sw061b", "sw085a"}]),
        ("omit_april16", [p for p in rows if p.day != "sw106a"]),
    ):
        refit(sub, offsets(sub)[1], label, repetitions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--all-max", action="store_true", help="repeat all four maximum simulations")
    args = parser.parse_args()
    main(args.folder, 2000 if args.all_max else 1)
