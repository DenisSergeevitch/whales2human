# Can any mixture reproduce both whales’ prior movement?

Exploratory overlap audit by @loglapa with Codex. On the same spent
19 and 31 March and 1 April 2015 encounters as [#3772](https://github.com/DenisSergeevitch/whales2human/pull/3772),
test whether all the net gain of 2729 against a random borrowed call
comes from extrapolation even if the alternative can mix training
cases in any proportions. The earlier 66/68 range failure for balanced
dates (review by @abarsegov in #3733) cannot answer this. The rival is
that comparable motion also contributes positively. No new fit, tuning,
winner search or revival of this forecast.

Reuse the entire [parent plan and implementation](https://github.com/loglapa/whales2human/tree/68b1b2a562dafff47cc44e65eba8400f7d283c33/experiments/donor-order)
including linked screens, offsets, slopes and projection. All 68 retained
paired five-click matches in parent order. One second after B's marked
end floored to tenths, predict B's next four seconds of ascent for
2729 using the last two intervals, earlier calls and prior movement.
Source A and arrival on B remain proxies. Keep the comparison L fixed,
mean absolute error of the two nearest borrowed current timings (one
per other date, true history) minus authentic error in metres.

Before using losses find each case's minimum maximum absolute mismatch
in m/s over both tags' two prior five-second speeds (q,v,r,u as in the
parent). Use one vector of nonnegative weights summing to one on all
cases of the other dates, minimizing a shared slack bounding both signs
of all four residuals by linear programming. Repeat requiring half the
weight on each date. Accept slack at most 1e-8 m/s as numerical zero.
Check the relaxed minimum never exceeds balanced beyond that tolerance.
Report slacks, dates and masks without releasing sensor values.

Across all ten parent batches of 2,000 related components, partition L
into contributions inside balanced support, newly inside under free
weights and outside both. Sum within each group with original weights
1/(3 times full date count), zero for empty. Require reconstruction of
all parent L within 1e-10 m. Report free-inside counts per date. Reject
the prediction if combined inside contribution exceeds 1e-10 m for
2729 or outside is not positive. If none inside, only a structural
failure of overlap is established. Repeat dropping only the third
March 19 score and renormalizing that date. Keep donors and masks fixed.
Test simple known mixtures, disjoint ranges and replay from raw inputs.
Stop after this audit. No response claim without fresh verified pairs.

27 Dec before scoring. As in #3733, each five-second block supplies
five one-second medians. Speed is the fifth minus first divided by
four seconds between their centres. Permuting coordinates has no effect.

## 27 December 2026 · post hoc clarification and diagnostics

Added after seeing the results and @siriusfreak's review on
[#3785](https://github.com/DenisSergeevitch/whales2human/pull/3785).
The original plan above stands. These details transcribe the linked
implementation. The extra summaries below are exploratory.

### Reconstructing the panel

Follow [paired_context](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_context.py)
and [paired_quiet](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_quiet.py).
Read S19A in CSV order, strip two Tag characters, use decimal TsTo
and add ICI1 through ICI(nClicks−1) for the end (empty gaps outside
3–41 clicks). A requires Focal 1.0 and Whale 1. B requires Focal 0.0
and a nonempty Whale other than 1. Other roles are unknown.

Compare all cross-tag rows with equal counts, at least two gaps,
all gaps positive and corresponding gaps within 0.002000000001 s.
Mark both members of every A/A match disputed before clock screening.
For 078a/c, 090a/b, 091a/b respectively require second minus first
time within 0.5 s of −2466.838, −1449.715, −2000.202 s at both
start and end. Reject edges sharing either endpoint with another
edge, then require A/B in either direction and some A on each stream,
reject disputed endpoints and require five clicks.

Process each pair in listed order, first tag as A then reverse.
Require identical truth values on both tags for b>a, d>c, b+c>a+d,
b+d>a+c in gap order a,b,c,d. From all such links in this direction
(before reference, coverage or spacing screens), take the latest B
end with both ends 0–60 s before or at their respective current starts,
breaking ties by earlier B CSV line. Skip if absent.

For S06 v2 prh10 depth p use [S06 repairs](../../tools/s06.py)
at 10 Hz, zero-based ticks. Linearly interpolate across inclusive
faults padded by ten samples each side, extending the first good
value back to tick zero. Fault seconds are 078a [0,1.2] and 3999.1,
090b [0,1.0], 091b [0,1.1]. Truncate at 35570, 36143, 36851,
32480, 31520, 29540 s respectively in tag order above. Keep only
[0,35538), [0,36143), [0,36851), [0,32423), [0,31504),
[5373,29500) s respectively. Mask ticks 163460 on 078c and 64320
on 091a without shifting time.

Sort by t=floor(10×(B end+1)), then B line. Set s=floor(10×(A start−1)).
Require finite samples throughout A [s−99,s] and B [t−199,t+50],
inclusive. Keep the first eligible case then require t at least 50
ticks after the last retained t within direction. Form consecutive
50-tick blocks as above. A speeds are r then q, B's last two before
follow-up are u then v (positive deeper).

### Forecast and score

Use [rowreset](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py)
and [motion-donor](https://github.com/loglapa/whales2human/blob/fbc7e35446eefda4749b030e1a9ef6f5bca12893/experiments/motion-donor/run.py).
On B subtract 0.5^(n/5) times the reference feature from the current
feature. Sum n over all B rows starting in [reference end,current start),
including coincident rows separately. Accumulate clicks from each start
using its gaps, keeping only clicks before current start. Each row adds
one plus squared span divided by sum of squared successive gaps
(one for zero span, zero for empty). For each other date take the
first minimum squared Euclidean distance in (r,q,u,v) in panel order.
Substitute only its current feature, retaining target history and motion.

In parent order the ten features are natural logs of sum S of gaps,
b/a, c/b, d/c, (b+c)/(a+d), (c+d)/(a+b), (a+c)/(b+d), then range,
sum of absolute successive differences and |a−d|+|b−c| each divided
by S. Multiply each adjusted feature by each absolute magnitude
from q,r,q−r,v,u,v−u,q−v,r−u,(q−r)−(v−u),h where h is final A
minus final prior B median depth. Multiply by the batch sign of
v,q,v−u,q−r,q−v,r−u,h,qv,(q−r)(v−u),hv respectively (zero stays
zero). Thus 2729 uses sign(q), log(d/c) and |q−v|.

From B's last prior median take successive changes to the five future
medians. Cumulate positive, negative magnitude, absolute and signed
changes for descent, ascent, total and net respectively. Baseline J
uses five constant steps v. For each predictor z and output Y fit on
authentic other dates with equal date weight and equal cases within
date. Add z times 0.8 E[z(Y−J)]/E[z²] to J, using slope zero for
denominator ≤1e−12. Keep slopes fixed for substitutions. Support flags
(denominator and adjusted feature variance >1e−12 and both signs
in each training fold) do not filter this audit.

Clip the first three cumulative measures below at zero. Difference
each curve from zero then step to step, giving D,A,T,N. At each step
compute down=max(0,D+T+N)/3 and up=max(0,A+T−N)/3. Keep only the
larger, down on ties, and recumulate all four measures. Score L as
above after this projection.

### Additional printed checks

For full 2729 count exact triple-zero predictions by date and support,
and outside case L by exact sign. Divide each outside sum and the
third 078 score by three times the full date count. Across batches
take four-second ascent (zero-based column 8 every 20), count exact
inside zeros and apply the original signed verdict among full L>0.
For 2729 alone classify free slack ≤ each of 1e−8, .0016, .0018,
.002, .01 and .02 m/s as inside. Repartition full L with original
weights and fixed forecasts. These thresholds do not alter the LP.
