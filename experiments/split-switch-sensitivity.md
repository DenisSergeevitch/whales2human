# One prespecified sensitivity after the first score

The initial plan ([89bb342](https://github.com/storozhukkk/whales2human/commit/89bb342))
was scored with implementation 06b7efa. Only seven returns qualified, on three
dates, with zero split outcomes. The split exposure gave 0/2 versus 0/5,
equal-date Brier 0 versus 0, sign flip 8/8, and no movable rotation blocks.
This is inconclusive under the frozen support rule. Both split cues came
from one REC on April 29, 2014. None of the alternate tag substitutions
produced a split outcome. The strict rule and its score remain part of the
report.

## Change before the sensitivity score

The main bottleneck is conditioning on a regular preceding wearer opening:
753 of 793 within-file consecutive wearer starts fail that gate (865 starts
in all). Broaden
only the preceding wearer eligibility to any valid five-click opening with
all positive gaps. Test whether the incoming split opening predicts a split
next opening after controlling for the previous wearer's type. Add the
previous wearer's regular and split indicators to **both** forecast models;
also score the simple persistence forecast (predict a split next opening
exactly when the previous wearer opening was split). Keep the rest of the
original selection, source, time, fits, scoring, support and controls fixed.
Report the observed transition counts stratified by the preceding wearer
split status. Repeat the broadened analysis among non-split preceding
openings only (the switch question) without further threshold changes.

This is a sensitivity on the same development archive, motivated by the
small primary denominator. It tests a broader form-following hypothesis,
which includes repeated forms as well as switches. It cannot provide
independent confirmation. A failure to improve out-of-date forecasts or
survive the local rotation remains evidence against the specified model;
small same-date denominators remain inconclusive. No further search over
thresholds after scoring. If materially stronger evidence requires new
recordings, stop with the original and expanded results and precise next test.

## Post hoc check of the seven matches

The results at [d36fc40](https://github.com/storozhukkk/whales2human/commit/d36fc40)
are already known. The broader model gained .00116 overall but lost on both
dates with split cues. All seven matches came from March 2. Only that date
has mixed rotation blocks (19 returns in four blocks), so the planned
multi-date rotation of fitted forecasts remains unavailable.

As a descriptive check, count how many of those seven matches can actually
change under the planned rotations. Use the identical broader sample and
mixed blocks by REC, role and 200 ms span bin. Count split returns following
split cues. Rotate the ordered binary cue sequence through every offset in
each block independently, including zero. Keep all outcomes and histories
fixed. Report each block, the observed and mean counts, and the fraction of
offset combinations tying or beating the observed count. Verify the mean
by summing the product of the two split counts divided by block size.

If ordinary shifts match the alignment, the raw count gives little reason
to single out the immediately preceding cue. This uses no fitted model,
changes no eligibility rules and cannot alter the original verdict. One
date cannot establish cross-encounter forecasting or causal direction.

## Timing audit of excluded starts

At [1a9ef3c](https://github.com/storozhukkk/whales2human/commit/1a9ef3c)
we already know the scores, [W03](../discoveries/paired-starts.md) examples
and exclusion counts. Could the apparent switches be concentrated among
returns that had started before the cue was even complete? Audit the existing
exclusions retrospectively. This is a check on interpretation, with no new
forecast, fit, cutoff or change to the results above.

Keep both selections up to the timing check. For each, tabulate valid split
returns over valid returns by incoming form in three groups. Use those
starting at or before the fifth arrival, those in the next 250 ms, and the
original scored returns. List any invalid targets separately. Show the source
rows and signed margins for excluded split matches after regular openings.
Recount using decimal arrival times. Do not treat the groups as exchangeable
or pool them for inference. A negative margin contradicts waiting for click
five to **start** the return on correctly attributed direct paths. It cannot
rule out a response to earlier clicks or changes during the return itself.

## Could click five still guide the short gaps?

The [earlier audit](https://github.com/storozhukkk/whales2human/commit/63c77fd)
left open adjustments **during** an overlapping call. We know the 23 matches
and their start margins, including the W03 example. This is a retrospective
timing test on those same S01 rows, with the forecast and all its exclusions
frozen. No fresh encounters or threshold search.

Let A be the incoming role and B the putative wearer. Test the necessary
condition for B to wait for A's whole opening before completing B's first
short gap. Measure B4 minus A5 on the same recorder. With correctly assigned
direct paths even zero reaction time requires a nonnegative difference.
A lead over 2 ms contradicts waiting in that example. Use the original 2 ms
tolerance as a guard band around zero, not a calibrated error bound. A later
arrival only permits this order. Also show B2, B3 and B5 relative to A5 to
locate the two long gaps and the end of the opening. Separately compare B3
with A4 to ask if both long gaps were already over before A's first short gap
ended. No silence, missing-click or reaction-time assumptions.

Run both existing replays with the same inputs and flags. Use all 23
split/split pairs in the broader 'underway' group. Report row locators,
signed margins, prior form, dates and influence of the largest date. Separate
repeats from changes. Repeat after flagging a pair if any of its ten opening
marks lies within 2 ms of a click in a different row of the same REC (including
the partner), or either call overlaps a different call with the same role.
Check directly with decimal arithmetic. Require a surviving counterexample
for a timing exclusion, otherwise leave it unresolved. A shared schedule or
adjustment to an earlier cue remains possible either way. Compare with the
original scored returns, which by design start after A5. Do not pool them.

## Does the cue add anything over prior motion?

[S06 v2](../SOURCES.md#s06-depth-and-posture) is accessible through the whole
archive. The S01 forecasts and gaps in support above are known. File metadata,
the launch reports and related PRs have been seen, but no motion-adjusted
score. This is a post hoc rival-explanation check on the **same** returns.
An animal's posture and dive phase may shape both calls. Use the tag as a
proxy for the recipient's activity, conditional on the role assignment.

Keep the original two samples, pre-cue features, date folds, ridge penalty,
Brier comparisons and support rules. Add to **both** forecasts the tag's
depth, vertical speed, pitch and pitch change measured before the incoming
first click. Following [W02](../discoveries/dive.md) and
[F02](../theories/failed/descent-command.md), take trailing five-sample
medians of pressure and pitch ending at floor(10 × (onset − 1 s)) and
50 samples earlier, on the tag clock with index zero at zero seconds.
Use the later depth and pitch, depth difference divided by five and pitch
difference. Require finite history from the earlier window through the later
one, exclude the first sample and require tag coverage through B5 before
the same release cutoffs as dive.py. Verify every tag hash. List losses of
coverage and rerun the original fits on exactly the covered subset.
Use --tags with the seven primary files. Print every forecast with --details,
date losses, sign flips, and gains after deleting and refitting each date.
Independently reselect, extract motion and solve for the probabilities.

Expect a positive gain of at least .01 if the split cue offers material
information beyond activity. Reversal or loss of the gain when dropping a
date challenges that interpretation. Keep the original verdict if support
is insufficient, regardless of gain. No alternate settings or new outcomes.
The physical path, clock alignment and local role convention are assumptions.
Processed tag series can have filter lag. No source assignment by movement.

## Final attribution stress test

The motion-adjusted gain was −.00093217 on 102 returns. Eight of 23 early
pairs have competing marks. Also, the frozen history counts include flagged
rows before cue rows 918 and 971. As a final sensitivity, extend attribution
screening to all three calls in each scored triple and its history. Exclude
the whole case if the within-call screen above flags any member of the triple,
or if the original ambiguity screen flags any start in the 16 s history.
Keep the same REC and the same two-millisecond tolerance. Never replace a
rejected cue. Report dropped rows and reasons and refit both models, with
and without motion, on the remaining tag-covered triples. Confirm the screen
with Decimal timestamps. A gain reaching .01 would challenge the negative
point estimate. This is a retrospective quality check on annotated data.
The original support and independence requirements still apply.
