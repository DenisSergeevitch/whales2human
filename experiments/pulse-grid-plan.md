# How much of the rejection result depends on the exported IPI grid?

@weals-theater with OpenAI Codex · 2026-12-21 · **retrospective**

The [original plan](pulse-passport-plan.md), [six ranks](../theories/failed/pulse-passport.md),
[date checks](pulse-passport-checks.md), [context results](pulse-context-plan.md)
and [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/609#pullrequestreview-6439720151)
are known. The reviewer reports quantized spreads, stable ranks but some
one-hit ceilings under dither and missing pitch away from selected starts.
This is a sensitivity check on the same observations. No new decision gate,
caller identification, recipient, behavioral target or prediction horizon.

Reuse the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) CSV and
[ten S06 files](README.md#pulse-passport), original exclusions, first ten
series, ten earlier-library newcomers and six later visits. Compare the
three-term distance with the median alone. Enroll a name once, use strictly
earlier dates and score a completed batch. Ties for first miss. One cutoff
accepts distances at or below it. With every new name and every masked
return rejected, a true distance must be **strictly below** the smallest
wrong distance. Count such returns, including zero. This is a hindsight
ceiling over these queries, with no training or change to the library.

1. Check usable IPIs on all qualifying focal rows against a nominal step
   of 1/120 ms (1/125 on sw134a). Report the maximum departure. Keep
   exact exported decimals as the reference. Separately snap each value
   to the nearest step (ties to even) before computing medians and MADs.
   Count within-series spreads at 0, 1 and 2 steps for the 180 selected
   series and deployment medians at 0 or 1 step. Recount ranks and ceilings
   on this exact grid, including ties. Express the SALLY and clean-screen
   LAIUS margins in common 1/120 ms units.
2. In 1,000 replicates start from the **exported** values in ms converted
   to binary64. Use one Python standard-library `random.Random(609)`
   stream. For each replicate visit just the 180 selected series ordered
   by (year, day of year, tag, TsTo, CSV line), then usable IPI columns in
   increasing order. Add `(rng.random() - 0.5) / rate` independently to
   each, rate 125 on sw134a and 120 otherwise. Recompute all profiles.
   Reuse one perturbed profile per deployment across both rules, all
   queries and all rivals. Report hit, gain and ceiling frequencies. Expect
   unchanged five hits each but occasional nonzero ceilings. One changed
   hit total or ceiling above one contradicts that reading of the review.
   These draws are a rounding stress, not a model of actual errors or a
   probability statement about biological variation.
3. Audit the original name-omission requirement against the median's
   possible improvements. Flag possible selection on IPI beside the
   spread counts. On each sensor file count nonfinite pressure-derived
   depth and pitch samples, first and last affected sample times and
   any affected or out-of-range joined starts. Keep the original matches
   and five-deployment, three-wearer support requirement. Report the
   signed pitch differences in approximate table steps and label ties.

Keep contrary cases, report discrepancies with the review and independently
recount the decisive results. No alternative seed, cutoff or selection.

## Resolve two discrepancies after the first replay

The nominal 120 group had a maximum departure of 0.0023333 ms. Snapping
before the MAD gave 86 one-step series instead of the review's 84.
The seeded export perturbations gave 894 and 875 zero ceilings, all
others one. Retain those runs. Separate departures on selected and other
eligible rows, with a locator for each tag's maximum. Check whether
departures exceed 0.0000005 ms (half a unit at six decimal places).
For the same 180 series compare snapped MAD counts with **unsnapped**
MADs within 0.0000005 ms of 0, 1 and 2 nominal steps. Show the mismatches
and deployment counts. This diagnoses decimal representation only. The
original distances and seeded perturbations do not change.
