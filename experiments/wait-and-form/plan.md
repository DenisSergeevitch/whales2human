# Does holding the chance of a return fixed remove timing from a form forecast?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit
following [the vocal choice proposal](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574)
and [coda choice guide](../../theories/current/coda-choice-summary.md).

Closest is [#3315](../../theories/failed/choice-information.md): on its
same two May 2018 dates a gain on five versus other **at fixed return
time probabilities in each bin**, beating an earlier matched rhythm,
would distinguish added predictive value for the recorded form from
reweighting early and late starts alone. #3315 bounded the number of
answers, [#3793](https://github.com/DenisSergeevitch/whales2human/pull/3793)
studies stopping and [third coda](../third-coda/choice-results.md)
changes who calls. Here even the *same* responders can change the mix
of forms just by moving in time if form depends on the wait. This is
a stricter question than predicting form given any return. We do not
retest the [two-second pause](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).

## One spent group

Use [#3814's 17 clips](../return-horizon/plan.md#exact-roster) of
[S04](../../SOURCES.md#s04-may-recordings), from DSWP and Project CETI,
Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025). Use public
worksheets for calculation only. No separate dataset licence found,
article CC BY-NC-ND does not grant data rights. Publish aggregate
results and original code only. Verify each hash in [onset-sources.tsv](../onset-sources.tsv)
(SHA256 c6678c830291ffe6993cd736d53541ea12f82a2e6f789641ce037375ea458358).
Use conservative clip ends (minutes minus .001, times 60 seconds)
from [#1647](../missed-codas/recordings.csv), SHA256
f5c70e4c8772f8d99e92df779a655014d3a30df14218a07312c44d132d8cf816.

* 20 May, sw140a clips 2,3,15,16 and sw140b 11–14,25.
  Exclude overlapping or uncertain extra views b19,21,26, eight
  b sheets without roles and disputed b27.
* 23 May, sw143a 1–7,9, excluding disputed 8. Dates from tag day.
  Treat both dates together for inference, all clips separate clocks
  from zero. No fitting across files or training/test split. Seen
  prior inventories, pause, horizon and missingness studies, no fresh
  evaluation. No other tables, reserved outcomes or partial dates.
  Check removal of b25 (overlap within the sheet) and the clip with
  most issues (lexical stem first on ties), separately.

[Known faults](../../tools/known-faults.csv): Focal 0 pools marks A,
Focal 1 preassigns B on the recorder. Loudness, clipping and missed
calls can sort these labels. No IPI, spectral, attachment, individual
or path inference. No waveform processing, sample alignment, offset,
drift, filter or travel correction. Recorder arrivals only. Direct
peaks, masking, echoes, sources, motion and arrival at B unresolved.
Abstain on **all** identified listener claims. Timing assignments
assume row membership and role supplied as clicks arrive.

## Decisions on the recorder

Read first sheet except header, B column binary role, numeric cells
E onward strictly increasing seconds rounded to nearest microsecond
(Python round of float times 1e6). Check count against column A and
at least three clicks, stop for input disagreement. Order rows by start
then sheet row. Following [#3388](../../theories/failed/pause-prefix.md)
use only visible prefixes. For each A click at time e from the third
onward consider u=e+1 second. Read clicks strictly before u. Order
candidates by u then row. Reject if a later click in the row is visible,
if u is less than the last issued u plus 10 s, if any B click is visible
from this A onset, or if no prior B row exists. Require an earlier A
starting within 30 s before this A, whose visible last click predates
this A onset and whose visible count equals the current one. Choose
latest by start then row. The 30 s local comparison uses #3388's
activity scale. No requirement about later A or B. Skip a cue if any
visible click on that A or control lies within 2 ms inclusive of a
visible click on any other row (#3814 copy tolerance). Keep first
eligible issue even if coverage later fails. Verify by truncating all
rows at each candidate, also adding a B start exactly at cutoff.

Take first B start in [u,u+10 s), early before u+2 s, late otherwise.
A new start at u is an outcome. Five clicks versus other on the complete
row. Mark ties, a B row crossing u from before, a target click within
2 ms of another row's click, or a target ending beyond conservative
clip end as ambiguous. Separate unlisted through 10 s and unlisted
with shorter coverage. Neither establishes silence. Report issues
where A later continues, and repeat excluding those after scheduling.
No filling in from the next clip. Display the first adverse case by
stem and row via local replay. Report exclusions in the order above.

## Fixed forecasts, no fitted coefficients

The cue sign x is +1 if the first gap exceeds the mean gap of that
visible A, otherwise −1. A longer first gap relative to its own
duration and count suggests the familiar long-opening five. Predict
more early starts and more fives. Repeat with the matched sign z.
Both use exactly the same history and current A schedule.

Let b,a count B,A starts in [u−10,u). Set q=(1+b)/(2+b+a)
as a simple shared activity and recent B propensity proxy. Given a
start, use early probability w=(1+b)/(2+b+a) tilted by x: multiply
odds by 2 to power x. These are working probabilities for comparing
forms, not calibrated timing claims. Both joint forecasts give no
start 1−q, early q w and late q(1−w). The rate-only forecast gets
A's rhythm in w. It predicts five separately in each bin using B's
own prior wait. For each of B's last five visible rows that has a
previous B, classify the gap from the preceding B's visible last click
to this onset as short (≤4 s, the catch-up scale of [#949](../../theories/current/catch-up-forecast.md))
or long. Use the same classification for elapsed time since the last
visible B click plus 1 s or 6 s (bin midpoints). In the matching class
use p=(1+number of visible fives)/(2+number of rows). Overlap counts
as short. Allow an empty class.

Joint alternative tilts these p odds by (11/9)^x, the scale of #3315.
Control uses (11/9)^z, **leaving w unchanged**. Compare natural log
probability of the observed time bin and form. Report per listed
unambiguous answer and date, plus gain sums divided by all issues
with unresolved contributions displayed separately. No verified
absence available. A known no-start would contribute zero. Require
strict gains over both on both dates and after each deletion, else
the fixed rule fails or is unsupported if a date has no answers.
Also check the tangent at zero tilt for any positive common log odds
coefficient against rate alone (sum x times five indicator minus
prediction, with x multiplying the difference). A nonpositive tangent
rules out a gain by concavity. Repeat with finer early/late timing
by splitting both bins in half, dividing each bin mass equally and
using its two new midpoints to classify B history.

For each unresolved issue bound gain by allowing zero or either
form in either bin. This outer range fixes observed outcomes and
prefixes. Challenge even these by allowing one listed answer to be
replaced by any bin and form, keeping forecasts fixed. Show date
and leave-one-clip ranges. No claim these are confidence intervals
or that missing clicks leave history intact in the field.

## Can timing alone win the proposed three-way score?

On each real issue construct two model laws with identical q and
identical p in both bins. Compare w above with untilted w. Under
the first law calculate the expected log gain **after dropping
time**, using the two mixtures of p. Report the date means and
largest absolute change of five probability given return. Also set
the two p equal as a negative control. A positive expected gain
with exactly zero conditional gain is a counterexample to using
equal q to rule out timing alone. This is a calculation on observed
histories, no imputation of actual outcomes. Verify by independently
summing joint masses and recomputing observed score ratios and counts.

## What could this study detect?

This audit asks whether a score isolates the specified mechanism and
whether this particular prediction wins on reused labels. One encounter
group, at most 17 files and far fewer than #3315's 614 answers even
granting every nonwearer cue in the [inventory](../third-coda/results/may_files.tsv)
one distinct answer. No listener exclusion, population inference,
independent replication or progress check is possible. Keep new batches
sealed. Replay with Python 3 and xlrd 2.0.2 via
`python3 -I experiments/wait-and-form/score.py DIR` where DIR contains
the 17 original xls files.

### Implementation conventions, 28 December, after draft and before scoring

[#4330](https://github.com/DenisSergeevitch/whales2human/pull/4330)
opened at 03:15:49 UTC before retrieving the sheets. [#3889](../../theories/current/return-composition.md)
also permits changes in who returns. Our timing example keeps even
that membership fixed. The 17 file hashes have now been checked.

Use the latest visible B click in any B row for elapsed time, the
immediately previous B row in onset order for historical gaps. Include
exactly 30 s for the match. A tie means multiple B rows at the first
target start. A B spanning issue has priority over other status rules.
An issue beyond the conservative clip end has zero follow-up. Assign
an ending exactly at the conservative end to the clip. Split bins on
the left-inclusive convention. Compare raw joint log scores on observed
answers only. Keep the denominator for unresolved bounds at all issues.
Take a union over replacing at most one observed answer in each reported
sample, allowing either form and any bin. In the equal-form negative
control use the early p in both bins. For the one-clip omissions report
extrema over non-empty samples. No distributional assumptions on losses.

### After the first score, before checking other matches, 28 December

The first calculation gave 24 and 9 issues, 12 and 8 listed answers,
gains −.01289526 and −.04719886 nats per listed answer against timing,
−.01116494 and zero against the earlier sign. Only one sign changed in
33 issues. Could choosing the **latest** prior A be hiding comparisons?

For each candidate independently remove the busy veto and allow any
qualifying earlier A, keeping all other eligibility checks on the same
prefix and applying the 2 ms screen to each pairing. Count candidates
with at least one opposite sign, including how many original issues
can switch. Also give the largest disjoint set of opposite-sign
candidates, with the original 10 s spacing, using earliest issue
first in each file. Verify against a dynamic program. Use no response
labels in this extra comparison. This bounds support for this binary
rhythm control, not continuous rhythm or any biological effect.
