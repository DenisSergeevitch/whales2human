# Does A recover its own opening pace when B comes back?

@weals-theater with OpenAI Codex · 2026-12-21 · before scoring

[PR 48](https://github.com/DenisSergeevitch/whales2human/pull/48)
warns about late entries. [PR 482](https://github.com/DenisSergeevitch/whales2human/pull/482)
examines missing cycles. [PR 302](https://github.com/DenisSergeevitch/whales2human/pull/302)
and [PR 357](https://github.com/DenisSergeevitch/whales2human/pull/357)
study restatement after different kinds of replies. Here the reference
is A's **own earlier pace before a run**, with a comparison to ordinary
A-only continuation at the same run position.

## What is observed

Use [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues) on the
[PR 131](../theories/failed/matched-reply.md) single-tag schedule
(continuation.py DEV and LATER), one view per date. This is retrospective.
We have seen S01 and earlier pulse, timing and coverage results, not
these scores. Show seven development dates and six spent dates separately.
No training. Never use a missing mark to claim silence. The biological
question needs continuous independent coverage and identified callers.
If unavailable, only test the annotation prediction.

In a single REC order every mark by start. Start with immediate
different roles B,A0. Then take k = 0, 1 or 2 further consecutive A
marks without an intervening mark. The next A (target) must be next
in the list (N), or immediately follow one intervening B of the initial
role (B). Never skip a third role, an invalid row or an earlier entry.
Require unique starts, at least three clicks with positive intervals
in every row used, no older train still active at initial B, and
at least 100 ms between the end and next start throughout. Initial
B to A0 and consecutive A starts are at most 8 s apart, including
the interval containing the optional B. No earlier history is needed.
Abstain if the target is unavailable. No conditioning on any later B.

At A's next annotated onset the earlier B, if present, has finished.
Forecast the interval from click 1 to click 3 of A, scored when
click 3 occurs. A is the possible recipient of B. This is conditional
on the next annotated A start and its assigned role, not a live caller
classifier or a prediction that A will call. A common routine, missing
marks and spontaneous return to a familiar tempo can mimic an effect.

## Fixed prediction and failure rule

Let x be natural log seconds from click 1 to 3, d the absolute
difference from x0. At k = 1 or 2, forecast halfway back in log time
from xk to x0 after B. Compare on exactly those targets with repeating
xk. Gain = absolute log error of repeating minus that of moving halfway.
Also compute the identical move without B to test ordinary reversion.
Primary comparison combines k = 1,2 within date, equal weights across
dates with B. Require >=10 B targets on >=3 development dates,
otherwise inconclusive. The rule fails if supported but mean gain
is below 0.01 or nonpositive after any date deletion. Show each
target, losses, ties, pooled errors and date deletion range.

For a B-specific lead also require greater gain than on matched N
targets, >=10 matched pairs on >=3 development dates, positive
equal-date advantage surviving each date deletion. Within date and k
match same ordered role pair, final A-to-A elapsed times within a factor
1.5, d at the last A within 0.15 log units. Each N gap must have space
for the initial B duration plus both margins. Greedily take smallest
sum of absolute log elapsed ratio and absolute d difference, breaking
ties by B then N start line numbers of targets. No reuse of a target
within matching. Report whether the same advantage is already present
on the preceding step (d before last A minus d at last A). This is a
timing diagnostic, not causal adjustment. A comparable or larger
prior recovery contrast blocks attribution. No matching across dates.

## Descriptive checks fixed before counting

- At k = 0 compare first unmarked gap against immediate B. For two
  unmarked gaps compare d2 with d1 within the same run. For B re-entry
  after one and two gaps separately count closer, farther and equal
  relative to A0. Show signed speed changes and absolute deviations.
  Repeat distances for log(gap 2 / gap 1), separating opening shape
  from tempo. Directional expectation: further from A0 during the run,
  closer on return. Do not promote secondary screens to the primary test.
- Show forecast sensitivity to constant click counts across the A calls,
  disjoint runs (take earliest target first, no sharing rows), and a
  less strict overlap rule allowing B to start during the preceding A
  as long as B ends 100 ms before the target and A calls do not overlap.
  Also allow initial B to overlap A0 in this last diagnostic, provided
  it finishes before the next start. Preserve every other condition.
- Missing-mark stress test: hide the first intervening B in each
  strict B A0 B A1 B A2 sequence satisfying the same rules. Apply
  the same k=1 forecast to these artificial gaps. These known
  interruptions are a control, never evidence about silence.
- Check whether a second tag records intervening marks in apparent
  N gaps bounded by two clock-matched calls. Use [PR 297](../theories/current/pair-range.md)
  whole-gap timing links with unique matches and no competing clicks,
  regardless of wearer credits. Require same alternate tag and REC,
  increasing starts, and count starts strictly inside the alternate
  gap with 100 ms margins from the first end and next start. Report
  coverage separately. Extra marks need not be B. Missing ones prove
  nothing. Never add that view as another event.

Independently reconstruct the main counts. Preserve null results and
thin support. Replay with Python 3.11+ from the repository root:

~~~sh
python3 -I experiments/rhythm_return.py "$D" --details
~~~
