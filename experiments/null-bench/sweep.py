"""How the false alarms of tools/null_bench.py move with the design: turns
per file, a shared slow change, listing by depth, number of dates.
No arguments, no input files."""
import sys
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import null_bench as nb  # noqa: E402

STUDIES = 2000


def share(test, world, **knobs):
    p = nb.pvalues(test, world, STUDIES, **knobs)
    return f"{100*nb.rates(p)[.05][0]:5.1f}"


def one_set_of_turns(rng, sets=1999, later=2000):
    """One planting: the turned lags of 40 files are drawn once. How many of
    many later true lags would pass against them?"""
    scale = rng.lognormal(0, .8, 40)
    turns = rng.choice((3, 4, 6, 8, 16, 30), 40)
    null = np.zeros(sets)
    for s, t in zip(scale, turns):
        null += (s * nb.ar(rng, t, .3))[rng.integers(t, size=sets)]
    cut = np.sort(null)[-int(.05 * (sets + 1))]
    return (rng.standard_normal((later, 40)) @ scale >= cut).mean()


def main():
    print("All shares are per cent of studies with p <= .05\n")
    print("Turned pairs: most turns a file, usual, true lag in the pool")
    for most in (3, 6, 12, 30):
        print(f"  {most:2d} {share(nb.turned_files, nb.files, most=most)}"
              f" {share(nb.turned_files_kept, nb.files, most=most)}",
              flush=True)

    rng = np.random.default_rng(3)
    one = np.quantile([one_set_of_turns(rng) for _ in range(300)],
                      (.05, .5, .95))
    print("  one fixed set of turns, used for every later study: median "
          f"{100*one[1]:.0f}, 5-95% of sets {100*one[0]:.0f} to "
          f"{100*one[2]:.0f}")

    print("\nTurned pairs with a slow change common to both whales "
          "(lift at the true lag, in SD of a file):\n  all turns, the four "
          "nearest turns only; true lag in the pool")

    def near(study, rng):
        return nb.turned_files_kept([(a, b[:4]) for a, b in study], rng)
    for lift in (0., .1, .2, .4):
        print(f"  {lift:.1f} {share(nb.turned_files_kept, nb.files, shared=lift)}"
              f" {share(near, nb.files, shared=lift)}", flush=True)

    print("\nTurned pairs, a reaction of .5 SD that is seen half as well one "
          "turn away:\n  nearest turns left out, alarms without it, found")
    for band in (0, 2, 4):
        def test(study, rng):
            return nb.turned_files_kept(
                [(a, b[band:] if len(b) > band else b[-1:])
                 for a, b in study], rng)
        print(f"  {band} {share(test, nb.files)} "
              f"{share(test, nb.files, effect=.5, smear=.5)}", flush=True)

    print("\nCoda length turned inside an exchange, made-up worlds: with "
          "and without a slow\n  change common to all exchanges")
    print(f"  {share(nb.rotate, nb.exchanges, tempo=True, drift=True)} "
          f"{share(nb.rotate, nb.exchanges, tempo=True, drift=False)}", flush=True)

    print("\nSign test over dates, equal calling before and after: listed "
          "before (after: 80%), alarms;\n  the same with dives as the unit")

    def by_dive(rows, rng):
        d = rows[:, 2] - rows[:, 1]
        return nb.signs(int((d > 0).sum()), int((d < 0).sum()))
    for before in (.1, .25, .5, .8):
        w = dict(listed=(before, .8))
        print(f"  {100*before:.0f}% {share(nb.sign_dates, nb.dives, **w)}"
              f" {share(by_dive, nb.dives, **w)}", flush=True)

    print("\nNumber of dates, evenly heard dives only: smallest p of a sign "
          "test, alarms and found\n  by sign test, alarms and found by "
          "flipping dates (30 points more calls after leaving)")
    for dates in (4, 5, 8, 13, 20, 40):
        cells = [share(t, nb.dives, dates=dates, effect=e)
                 for t in (nb.sign_dates_even, nb.flip_dates_even)
                 for e in (0., .3)]
        print(f"  {dates:2d} {.5**dates:.3f} " + " ".join(cells), flush=True)
    print("\nFewest dates for p <= .05 at all: sign test "
          f"{next(n for n in range(1, 9) if .5**n <= .05)} one-sided, "
          f"{next(n for n in range(1, 9) if .5**(n-1) <= .05)} two-sided; "
          "two equal groups of shuffled dates, two-sided, "
          f"{next(2*k for k in range(1, 9) if 2/comb(2*k, k) <= .05)}")


if __name__ == "__main__":
    main()
