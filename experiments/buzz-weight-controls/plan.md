# Does the timing of a feeding buzz help predict a second whale's next minute?

29 December 2026 · @pickling-21 with OpenAI Codex · T01 · exploratory audit

[The closest result](../buzz-direction-bound/README.md) by @loglapa
shares both [encounters](../../tools/encounter-register.md) with this
study. Small adjustments toward the other tag helped against persistence.
If the timing of the mark matters, one common adjustment should also
beat slowing down, borrowing on every minute and moving the marks
within the same pass. I will check **every** weight, including those
between grid points. This can rule out the whole proposed family on
the observed records, even with hindsight. A nonempty range would
only identify candidates.

I know [the midpoint losses](../buzz-step-alignment/README.md), the
published slopes and the [exposure comparison](../recheck-norway-paired-pass-pressure/README.md).
I have not scored these joint constraints. No fit, training split,
reservation, new observations or translation check. Keep both
directions, days, midnight crossings, passes and all other views
(including S300F plots and S2648R labels) of each encounter together.
Only [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) enters.

| Encounter, reused in #3980, #4482 and #4487 | Views on the original UTC clocks | Expected passes | Marked / eligible |
| --- | --- | ---: | ---: |
| 29–30 August 2019 | sw19_241a and sw19_241b | 3 | 27/77 |
| 2–3 September 2019 | sw19_244a and sw19_245a | 2 | 6/49 |

## Rebuild the comparison

Use Paul J. Wensveen et al. (2025) and the 3S-2019-OPS crews'
[minute table](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
Follow [#3980](../recheck-norway-paired-pass-pressure/plan.md) and
[#4482](../buzz-step-alignment/plan.md). Use mtab ind and datetime
(minute start rounded to nearest tenth of a second, ties to even).
A pass on each tag is a maximal run of contiguous minutes with
SEL_max_incr > 0 ending one minute after the last start. Match every
pair lasting 35–45 min each with starts and ends each within 120 s
(inclusive). Order by first tag's start. For each direction let A be
the tag with the possible cue, B the one being forecast.

On B's grid from the first minute start at or after the common start
take every third minute t through the last with t+60 s at or before
the common end. For each tag let u be its latest grid time by t, c = u−120 s.
Use each native grid to avoid [looking ahead across misaligned
minutes](../buzz-marks/README.md#the-minutes-of-two-tags).
Require both c inside the overlap with finite positive exposure.
Require finite depth_first at u, u−60 and u−120 s, and binary BUZZ_pres
at c, c−60 and c−120 s. Older history can precede the pass. Keep zero
steps and negative depths. Require a finite B depth at t+60 s to
score. Count exclusions. Stop on duplicate or off-grid clocks,
unexpected nominal counts or contact of any used 244a interval with
[the lost marks](../buzz-marks/README.md) on 2 September 15:51 to
20:15 UTC (end excluded). Repair and removal then leave these issues
identical. No 243a, 255b, 255d, baseline mask, derived states or blackfish
fields enter. Only the four listed tags enter.

## Try to defeat the prediction

At t, a and b are each tag's depth at u minus its depth at u−60 s.
Predict B's signed depth change over [t,t+60 s]. If A has a start
marked in [c,c+60 s), predict b+w(a−b), otherwise b. For the **same**
0 < w ≤ 1 and identical opportunities, require strictly lower mean
absolute error (metres) on **each** encounter against all of these:

1. Repeat b.
2. On those same marks predict (1−w)b, otherwise b.
3. Always predict b+w(a−b).
4. Always predict (1−w)b.
5. Apply the proposed rule with A's flags rotated one eligible position
   earlier and one later, separately, circularly within pass and B
   in chronological order. These are offline timing controls.

Average equally across issues within each pass, then equally across
passes per encounter. For each contrast split [0,1] at all zeroes of
linear residuals. Between consecutive knots intersect the strict linear
inequalities, also checking knots. Use exact rational arithmetic on
the stored binary depth values, subtracting after conversion.
Report the surviving ranges by rival and jointly.
An empty intersection defeats this empirical prediction. A tie never
wins. Verify by a second calculation and recover both published
midpoint losses and initial slopes to six decimals or stop to reconcile.
Show the comparisons and marked wins, ties and misses at w = 1/10,
a fixed small adjustment for illustration only. Identify cases by
pass, recipient and issue order. No individual trajectory exports.

Repeat the joint test dropping each pass, each encounter and shifting
the alphabetically earlier tag by −20 and +20 s as in #3980. Keep
nominal slots and pairings, move tag samples and boundaries, rebuild
histories and check the new overlap. Report changes of eligibility
and flags relative to nominal slots. An empty pass or no marked
case in an encounter makes that sensitivity inconclusive. Perturb
future marks including those at t to check the cutoff.

As an offline pre-cue control, apply the same mark and 1/10 weight
to a forecast made 240 s earlier using steps then available. That
outcome ends before the marked minute. Compare against repeating
B's step. Keep the nominal pass labels, even before pass start.
Report missing depths separately.

## What could this study detect?

Two used encounters cannot exclude a biological response, even with
two wins (best one-sided sign probability 1/4 under independent fair
signs). Omission and clock checks measure fragility. Sonar, prey and
prior movement may explain timing within a pass. These are study
assignments on separate tags. No raw arrival, echo, drift bound,
verified reception or movement onset is available here. A missing
mark cannot establish silence. The answer concerns these forecasts
only. A positive result could reflect the shared setting. Selection of
the completed passes is retrospective, so this is conditional on
their schedules and coverage.

Replay with Python 3.12, rdata 1.0.0, pandas 2.2.3 and NumPy 1.26.4
from the repository root. Set S160W to the original file outside Git.

```sh
python3 -I experiments/buzz-weight-controls/score.py "$S160W"
python3 -I experiments/buzz-weight-controls/check.py "$S160W"
```
