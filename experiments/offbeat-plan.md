# Can a displaced middle click predict the timing of another whale's tilt?

@Waland2 with OpenAI Codex · exploratory extension of
[T02](../theories/current/shared-rhythm.md) and [T-37](../theories/current/entry-motion.md).
In a swung beat one can move the middle tap while keeping the endpoints.
Try the same idea across sound and movement. At arrival of click three
of a non-wearer's coda (A), forecast **when the tag wearer B reaches
its maximum pitch in the next four seconds**. Pitch here is body angle.
A late middle click should shift that peak later, an early one earlier.
B's ongoing cycle and common activity could already explain the timing.

## Before scoring

I read the project results and open PRs including [#96](https://github.com/DenisSergeevitch/whales2human/pull/96)
on pitch power, [#132](https://github.com/DenisSergeevitch/whales2human/pull/132)
on a constant delay, and [#88](../theories/failed/third-click.md)
on two voices. Same archive, different forecast. I checked input names,
hashes, development label counts and example fields. I have not joined
these cues to pitch or scored this rule. No new biological replication.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) at aab40e2 with
[S06](../SOURCES.md#s06-depth-and-posture) v2. One tag per development
day as in [T-37](entry-motion-plan.md), 106a, 114b, 119b, 061b, 078a,
085a, 090b. Skip all six spent F04 dates. Hold out each entire date
in turn. Freeze the implementation before scoring 103a (12 April 2016)
once with all seven training dates. Other analyses already used that day.

- Use Focal=0 and Whale>1, irrespective of which non-wearer. Treat the
  assignment as retrospective and independent of B's pitch. Only use
  the first three clicks, with both gaps 15–600 ms. Reject any competing
  mark from 2 ms before the first through the third on this tag, or
  another completed three-click opening within 1 s with both gaps
  within 2 ms. No assumption of silence, identity or verified direct path.
- Use the last 10 Hz sample at or before click three as index zero.
  Require finite pitch and depth from −18 through +4 s and the same
  release buffers as T-37. Fit pitch over samples −119 through 0 to a line
  plus sine and cosine at each .15, .16, …, .50 Hz by least squares.
  Take the frequency reducing the line's squared error most, require
  ≥40% reduction to target ongoing cycles. In time order, skip forecasts
  less than 4 s after the last kept one. Never select on a future crest.
- Target is the center time of the largest three-sample mean pitch using
  samples 1–40 only (earliest tie, 0.2–3.9 s). Keep edge peaks and
  ongoing turns. Report edge counts and challenge on interior peaks.
  This is timing within a moving sequence, not onset of a new behavior.
- History uses the 24 successive half-second mean pitches in the fit
  window relative to their grand mean, latest pitch, fitted frequency
  and error reduction, latest depth and two-second change, counts of
  focal and other starts in the 10 s before click one on this tag, and
  **the span and absolute imbalance of the first two gaps**. Standardize
  on training cases only, drop constant columns, ridge penalty 10 on
  slopes, free intercept. Clip to the target range.
- Let d = (gap one − gap two)/2 in seconds. Add d to history and clip
  again. Compare with subtracting d (exact gap swap), and the fixed
  window midpoint 2.05 s. No learned weight on the sound. Also bound
  possible gain using the best single multiplier in [0,4] in hindsight,
  checking all bends including clipping. This cannot rescue the rule.

## Decision and challenges

Average absolute error in ms within each date, then weight dates equally.
Require ≥10 ms saved over history (one tenth of a sample on average),
beat midpoint and reversal, and keep a positive gain deleting each date
with refits. Require ≥5 dates with ≥5 cases each, ≥10 cases of each
sign overall, one-sided whole-date sign-flip fraction ≤.05 and beat
95% of 999 cyclic rotations of d within tag and REC (seed 620).
Report movable cases. These are descriptive checks with few dates.
Below support, call the sample inconclusive. With support, retire the
rule here if it misses the gain or either comparator. Otherwise call
mixed checks inconclusive. Require the same gain and comparators on
transfer with ≥10 cases and both signs for a candidate.

Check past timing by moving the sensor origin back 6 s on kept cases
and rebuilding the history model (no new rhythm gate). Check attribution
using only calls where the median of the first three positive pulse
spacings (IPI1–3 all present) differs by ≥0.3 ms from the median of
at least nine positive IPI1–3 values on earlier completed focal triples
on this tag. Score both subsets with original forecasts (past control
uses its own fit). A comparable past gain or loss on the pulse screen
weakens attribution. Recount key cases independently from source rows.

Run `python -I experiments/offbeat.py D --details` with the retagged CSV
in D and sensor files under D/S06. Add `--transfer` after the freeze.
Print successive exclusions, case counts, recording counts, all errors
and wins over history by date. Keep the results and any changes in
the branch, including a failure. A new test needs independently localized
callers and synchronized movement on multiple new days.

## Input checks before scoring

After the plan, upstream [#5](../theories/failed/latest-gap.md#checking-both-tags)
reinforced the need to check disputed wearer labels. B's outcome here
comes from the physical tag. It never requires B to vocalize. For an
additional retrospective check flag focal series matching another same-day
tag's focal series in length and every positive gap within 2 ms. Exclude
forecasts with such a start in the history counts and refit. Remove these
credits from the pulse reference. Keep original slots.

Twelve development annotations have a zero gap or exceed the supplied
fields. Stop the competing-mark list at the first missing or nonpositive
gap and veto other openings intersecting the unlocated remainder through
the annotated end. Keep usable prefixes. Count declared and timed clicks
separately. Round times to the nearest ns for comparisons. In the past
control move the activity window back too. Use the same recorded span
and imbalance as a placebo. Keep these choices through transfer.

## Development challenge after 5bc0157

The 433 forecasts saved 0.402 ms vs 10 required, with 209 wins.
Interior maxima alone lost 2.066 ms. Removing April 29 reversed the
gain. Keep all thresholds and the original forecast for transfer.

1. Was the 10 ms bar reachable? Bound the mean saving by mean absolute
   displacement. Also compute the best score if we knew which cases
   to send back to history in advance. Keep the full denominator. Run
   these arithmetic checks in both sets.
2. A pulse difference cannot confirm a caller. On development only,
   look for exactly one same-day counterpart on another tag with both
   starts within 5 s by TagOnTime plus TsTo and all gaps within 2 ms.
   Require complete equal lengths of at least four clicks and a unique
   match back to this tag. Require a non-disputed focal counterpart.
   Count matching displacement signs. Repeat with the reference clock
   moved 30 s as a decoy. Report errors on the original predictions.
   This uses future marks retrospectively and cannot add test dates.

## Challenge to the five wins before transfer

Five of five corroborated cases improved, all on April 29, with only
3.827 ms saved. Four in one REC alternate signs. Check all cyclic
rotations within these two RECs, leaving the singleton fixed. Compare
the two nominal start clocks as well. The original rule, sample and
transfer decision remain fixed.

## Freeze

Moving the four displacements by two positions also gave 5/5 wins
and exactly 3.827 ms saved. The apparent source starts 146.9–159.7 ms
later by the coarse tag clocks. No propagation claim. The development
mean absolute shift was 12.934 ms. Using history on every loss and the
shift on every win could save only 6.668 ms overall. Freeze this code
and the initial decision rule for 103a.
