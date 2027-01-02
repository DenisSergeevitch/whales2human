# When the weeks change, whose comparison moments change too?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory uncertainty
audit of [T-2759](../../theories/failed/slow-or-silent.md) by @NikitaZhidkov.
See the [slow-click guide](../../theories/current/slow-click-summary.md).

On the same 2022 and 2024 Northeast Channel recordings, the published
[program](../slow-or-silent/silence.py) resamples caller weeks after
estimating each matched fraction. Repeated use of comparison moments
could make that conditional range narrower than one that resamples
both sides together. Conversely a common weekly condition may cancel.
I expect the joint 2.5th percentile of the original two-click ratio to
fall below its fixed-pool counterpart. Equality or an increase defeats
this prediction. Check whether it reaches the parent's exact boundary
4/6.5. I have seen the published scores and weeks, not run this test.

## One table and one comparison

Use [T-2759 moments](../slow-or-silent/moments.csv.gz) at
`27f76feef04ff7e679d5665b2ddeef51d8503d30`, SHA-256
`35626b315d0aa9e4d356e74c7545a7e2625786f8112a5918b4d3bb7e8f656038`.
Reuse [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University
of New Hampshire and JASCO Applied Sciences (2025), NOAA NCEI
[3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), landing licence unspecified.
Use derived counts only. The [parent plan](../slow-or-silent/plan.md)
and [table writer](../slow-or-silent/moments.py) define the upstream selection.
All views including T-2038 share recordings. No fresh dates, training or split.

One caller row marks the first 5 s step at least 20 s after a row of
slow clicks. Outcome: `again=1` in the next 120 s (at least two hunting
clicks in a step). Repeat with `again=1` and `clicks>=3` on both sides as
in the published challenge, separately. Both sides require crowded ≤ 1.
For each caller keep every other-role moment from a different file on
the same deployment (AMAR511 or AMAR370), exactly equal silence,
hunting share between half and twice the caller's inclusive, loudness
within 5 dB inclusive. No pace filter. Require three distinct matching
recordings. Compute the matched return fraction across moments. Divide
caller returns by the sum of those fractions for the ratio. Average
caller outcome minus fraction for the difference. Stop on failure to
recover 27/51 and 24/51 against 31.5 and 29.6 to one decimal.

Directions here are inferred, not identified whales. The [known](../../tools/known-faults.md)
loss of clicks near a loud slow click can bias prior eligibility, even
with this 20 s delay. Later masking, company, unobserved hunting and
repeated whales are unresolved. No bearing comparison, T-2986 substitution
or post-2024 recording. Do not interpret a negative outcome as silence
or infer an absent response. This checks uncertainty on a fixed table.

## Resample

Keep the published weeks (UTC days since 1970, floor division by seven).
First replay the parent: sorted weeks of qualified callers only,
4,000 draws of that many week indices with replacement, NumPy
`default_rng(0).integers`, fixed pools. Report linear 2.5 and 97.5
percentiles for both scores throughout.

Then use **all sorted weeks in the table**. Draw 100,000 samples with
the same rule, restarting at seed 2759. Every file, role and moment
gets its week's multiplicity. Apply three calculations to each draw:

1. Repeat qualified callers with the original fixed comparison fractions.
2. Rebuild fractions weighted by comparison weeks. Recheck three distinct
   files per caller, counting a repeated file only once for this floor.
   Drop unsupported callers and report lost copies and affected draws.
3. On exactly the callers surviving step 2 use the original fractions.
   This separates changing the fractions from losing support.

Report unscorable draws (no callers or zero expected) separately and
call the comparison inconclusive if any occur. Compare joint and fixed
lower ratio endpoints across ten consecutive blocks of 10,000 as a
simulation check. Delete each week once from both sides and report
ratio extremes and the largest absolute change. Count distinct
comparison weeks, moments reused and the largest share of matched
weight from one week (each caller's pool carries unit weight). Repeat
the point score and first 100 joint draws by direct row counting.
A repeated donor week changes its weight, never its identity.
This is a sensitivity range under exchangeable weeks, with no new
decision about whales or progress check.

Replay with NumPy and `python3 -I experiments/slow-week-pools/pools.py`.
