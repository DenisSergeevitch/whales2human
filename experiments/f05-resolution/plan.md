# Can F05 resolve even perfect timing?

Exploratory design audit, 2027-01-01. OpenAI Codex. Owner @ComradeLV.
I have seen the outcomes and forecast scores. No scoring of recordings.

Closest is [#140](../listener-sensitivity.md) on the same March 2, 19, 26
and 31 2015 Dominica encounters as [F05](../../theories/failed/fast-listener.md).
Where #140 simulated forecasts, ask if even placing movements as favorably
as possible could produce a one-sided count tail at most 1/20 after
each single-date loss. Expect the observed daily totals to preclude this.
One qualifying placement refutes that expectation. [#970](../listener-power.md)
used independent windows. Here daily activity and runs of fast calls are rivals.

## Inputs and limits

Use only the original F05 date table, Git blob 5b418aa513a50a062fd7bfb4a2231aba1532b913.
In date order (windows, fast, movements, fast movements) are
(13,1,2,0), (5,1,0,0), (7,2,0,0), (12,5,0,0).
[Original selection](../listener-plan.md) is frozen. A non-wearer role's
first through fifth arrival under 0.500 s is fast. Score at the fifth
arrival, outcome wearer at least 3 m deeper 20 s later. No changes to
the 37 included windows or recovery of excluded calls. April 16, 24 and
29 2014 had none. Keep S01/S06 and alternate S19A views together.
No fit, held-out dates, partial dates, reservations or new acoustic
assignments. Missing marks, role resets, tag release, pressure and posture
faults could change the table. Use it as printed, without mixing in
[#169](../../theories/failed/listener-clock.md) or
[#2669](../posture-audit/README.md) repairs.

## What could this study detect?

Statistic is total movements on fast openings. Count ties and identity.
Rotate fast flags over all window offsets uniformly and independently
within each date, preserving circular order. Compare with uniformly choosing
the same number of fast positions per date. This is a new count diagnostic,
separate from F05's fitted Brier gain and its sampled rotations.

For observed totals compute actual and best tails. Then ask how few
movements, all on fast openings, could meet 1/20 overall and after
each deletion. Enumerate 0 through the fast count per day. For each
possible circular fast pattern choose the subset of fast positions with
fewest rotations still covering all movements. Report best and worst
patterns for that optimum. At perfect overlap multiply daily fractions,
including 1 for an empty day. Tabulate the minimum total and all tied
daily allocations for each comparison. Check independently by counting
translations of subsets and by combinations. No effect size or power
inference. Stop at this arithmetic limit even if the diagnostic passes.
