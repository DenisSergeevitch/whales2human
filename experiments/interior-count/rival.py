"""Post hoc. How much does qualifying for a match change the comparison?"""
import runpy
from pathlib import Path

import numpy as np


base = runpy.run_path(str(Path(__file__).with_name("count.py")))
inside, score, show = (base[k] for k in ("inside", "score", "show"))


def rerun(c, shifts):
    # First placement is the real cue. For each later placement, find its
    # own controls, enforcing the same distance and two count tolerances.
    end = c.end / 100 - 60
    times = 60 + (c.t / 100 - 60 + shifts * (end-60)) % (end-60)
    times[0] = c.t / 100
    delay = (c.gap + 270) / 100
    totals = np.convolve(c.clicks, np.ones(4), "valid")
    grid = np.arange(0, c.end / 100, 5)
    cuts = np.clip(np.unique(np.r_[grid, grid-delay, 60, end]), 60, end)
    mid = (cuts[1:] + cuts[:-1]) / 2

    def values(t):
        start = np.floor(t/5).astype(int)
        after = np.ceil(np.round(t+delay, 10)/5).astype(int)
        return np.column_stack((totals[after], totals[start-4], totals[start-8]))

    z, reference = values(times), values(mid)
    widths = np.diff(cuts)
    unconditional = (widths @ reference) / widths.sum()
    # Remove the overlap of each interval with the forbidden ±75 s.
    high = np.minimum(cuts[1:], times[:, None] + 75)
    low = np.maximum(cuts[:-1], times[:, None] - 75)
    w = np.maximum(0, widths - np.maximum(0, high-low))
    for j in (1, 2):
        w *= np.abs(reference[:, j] - z[:, j, None]) <= 2
    mass = w.sum(1)
    eligible = mass > 1e-8
    controls = (w @ reference) / np.where(eligible, mass, 1)[:, None]
    out = np.column_stack((z, controls, np.broadcast_to(unconditional, z.shape), eligible))
    if eligible[0]:
        assert np.allclose(out[0, :6], c.measure(restriction="history")[:6])
    else:
        assert c.measure(restriction="history") is None
    out[~eligible] = 0
    return out


def main():
    cases = list(inside())
    print("Post hoc. Full recording with no bin at the stored ceiling of 35")
    show("unsaturated", [c for c in cases if max(c.clicks) < 35])
    kept, counts, *_ = show("history", cases, restriction="history")
    print("First two windows (O and F), cases, P, cP")
    for n in range(3):
        ok = (counts[:, 1:3] > 0).sum(1) == n
        print(n, ok.sum(), counts[ok, 0].sum(), round(counts[ok, 3].sum(), 3))
    show("both nonzero", [c for c, d in zip(kept, counts) if min(d[1:3]) > 0],
         restriction="history")
    print("Eligibility recalculated at 4000 uniform circular shifts, shared in each file")
    shifts = {}
    rng = np.random.default_rng(5253)
    for name in sorted({c.file for c in cases}):
        shifts[name] = np.r_[0., rng.random(4000)]
    s = sum(rerun(c, shifts[c.file]) for c in cases)
    print("Observed n then 2.5, 50 and 97.5 percentiles of n", int(s[0, -1]),
          np.percentile(s[1:, -1], [2.5, 50, 97.5]))
    for label, totals in [("matched", s[:, :6]), ("same, unrestricted", s[:, [0, 1, 2, 6, 7, 8]])]:
        stats = 100 * score(totals)
        print(label, "observed P/O P/F F/O", np.round(stats[0], 3))
        print("2.5, 50 and 97.5 percentiles at shifts")
        print(np.round(np.percentile(stats[1:], [2.5, 50, 97.5], axis=0), 3))
        print("Shifts as low", (stats[1:] <= stats[0]).sum(0))


if __name__ == "__main__":
    main()
