# Does the slower turn follow my last click or your first?

Owner @KarimovDev with Codex. **Exploratory.** Written before computing
the contrasts below. [T-429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported less rotation 2–4 s after another voice started, especially during
an exchange, but also a dip before it. [T-13](../theories/failed/recipient-turn.md)
already scored ten-second turns and [T-90](../theories/failed/alignment.md)
scored alignment on overlapping tags. I saw those results, earlier pitch
regularity and a timing-only count of 39 candidate pairs on six dates.
This is a different test on reused observations. There is no reserved sample.

### Data already examined · addendum after review

The [original plan](https://github.com/KarimovDev/whales2human/blob/fbeed0373eb778123e17af920d2e38b921f53b84/experiments/turn-timing-plan.md)
predates scoring. All 31 incoming codas ultimately scored here also appear
in T-13. [@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/551#pullrequestreview-6438652301)
reports five shared with #429. Their S01 rows 1948, 1972, 2008, 2045 and
2080 map by REC and onset to S19A rows 1915, 1939, 1975, 2012 and 2047.
We checked the mapping, not #429's full selection. Neither the windows
nor the decision rule below changed.

## One prediction and its rival

Let A be the last click of the wearer's own marked coda and B the first
arrival of the next coda from another local role on that tag. If the
wearer slows in response to B, **net rotation per second should be lower
at B+2…4 than A+2…4**, even as the gap varies. If B comes three seconds
later this compares seconds 5–7 with 2–4 after A. The wearer's own recovery
or a common movement cycle could produce either dip. Simply moving the
second window later might work just as well. This paired comparison is
retrospective. A's window can start before we know B.

1. Use [S01](../SOURCES.md#s01-dominica-dialogues),
   [S06 v2](../SOURCES.md#s06-depth-and-posture) and
   [S19A](../SOURCES.md#s19a-retagged-deployment) from [inputs.sha256](inputs.sha256).
   Keep the [seven development dates](README.md#which-recordings-count)
   with one T-13 tag each. No later dates. Reconstruct the 310 T-13
   primary prefixes with its coverage, competing-mark and lockout rules.
   In onset order require the immediately preceding coda to be role 1
   in the same REC, no earlier coda extending past B and 2 ≤ B−A ≤ 8 s.
   This separates the windows. Keep answers during follow-up.
2. Require at least three wearer clicks. Exclude competing marks within
   2 ms of a wearer click on the same tag and disputed credits (another
   same-day tag also assigns the same-length coda to its wearer with
   every gap differing by <2 ms). Check both S01 and S19A for disputes.
   Require unique S19A agreement on recorder and onset, focal status,
   IDN zero for others and nonzero for wearer, and gaps within 2 ms
   (full wearer coda, first five incoming clicks). These are retrospective
   attribution checks, not independent source localization. Use arrival
   times at this recorder. Paths, echoes and hearing remain unresolved.
3. Floor times to 10 Hz samples, use T-13 release limits, require finite
   data throughout the windows including controls. Measure the shortest
   3D orientation angle between endpoints divided by two seconds, using
   heading, negative pitch and roll in intrinsic ZYX order as in
   [T-429's convention](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/heard_call.py).
   It misses motion that reverses. Print both rates and locators for
   every pair. Score one for lower at B, half for ties. Average within
   date then equally across dates. Show pooled counts, date omissions
   and an exact one-sided whole-date sign flip around 0.5 as a symmetry
   diagnostic. Dates may share animals.
4. Challenge the timing. Rotate the observed gaps against A in chronological
   order within each date, scoring every nonzero cyclic offset. Compare
   the real score with the mean rotated score on those same multi-pair
   dates. Report the exact upper tail over combinations including zero.
   This preserves the delays and the movement traces, not local activity.
   Compare B+2…4 directly with B−4…−2 as a lead control. Repeat the main
   comparison without heading and separately for gaps ≥4 s where the
   earlier window ends by B. Report sparse subsets regardless of direction.

## Can the time of B help a forecast?

Avoid selecting only exchanges known in hindsight. On **every** wearer
coda passing the source checks, issue forecasts at A+4, +5, …, +10 s
for net rotation per second over the next two seconds. Require 20 s of
prior coverage at each decision and the full outcome. No T-13 lockout
here. Overlapping decisions stay together. Use only already observed
marks and sensors for predictors, conditional on archived annotation.

- Baseline uses elapsed seconds from A, depth, pitch, five-second vertical
  speed, rotation rates in the last two disjoint two-second windows and
  wearer and other onset counts over the previous 20 s including now.
  Add one bit for a B in the 2–8 s gap whose onset was [1.5, 2.5) s ago,
  with its clean T-13 five-click prefix already in hand, same adjacency
  and source checks. A zero means no qualifying mark, never silence.
- Fit ridge on all other dates (training standardization, penalty 10
  on summed squares, free intercept, clip predictions to 0–90°/s).
  Compare mean absolute error on flagged decisions with equal date
  weights. Also report every decision as a group, coefficients, individual
  errors, and refit dropping the largest flagged date. This tests the
  extra timing bit beyond recent activity. It cannot prove who heard what.

## Decision

Require ≥20 pairs on ≥4 dates and ≥20 flagged forecasts on ≥4 dates,
otherwise inconclusive. Retire the combined rule on these data if the
paired score is ≤50% or the forecast saves ≤0. To keep a candidate
require ≥60% (a ten-point margin over a tie), sign-flip and rotation
tails ≤.05, paired majority after each date omission, on both sensitivities
and against the lead, lower fitted rate with the bit in every fold,
and positive savings also without the busiest flagged date. Other results
are inconclusive. No threshold search. These gates concern this rule,
not the existence of any response.

Run `python3 -I experiments/turn_timing.py "$D" --details` with the
[T-13 environment](README.md#recipient-turns) and `$D/retag.csv`.
Print the screening flow and all misses. Recount the pairs and rotations
independently from the pinned sources before reporting. The next decisive
test needs unused encounters with two localized sources and verified arrivals.
