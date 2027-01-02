# Can timing alone put the clicks back together?

@weals-theater with OpenAI Codex · 25 December 2026 · exploratory

[The 116 starts, #2887](https://github.com/DenisSergeevitch/whales2human/pull/2887)
found unusually uneven pooled intervals on 39 pairs with comparisons.
They reuse controls. In [#1382](../../theories/failed/coda-1382.md)
both ends and lengths were given in artificial mixtures.
[#2163](../../theories/current/id-blindpartition.md) separated eight
marks by spectrum. Take real superpositions on the same dates as
[#2357](../../theories/failed/answering-alone.md). If two locally
smooth rhythms produce the unevenness, stripping all memberships and
minimizing changes in tempo should recover BOTH full rows, including
where odd/even order fails. A second test asks whether two smooth rows
are enough evidence of two animals. A late incomplete copy of a single
train can have the same property.

Retrospective partition at the last **supplied** mark. The union is
given, including its boundaries, with no clutter or search for missed
marks. Neither lengths nor either ending is given separately. No
caller, listener, behavior or causal order inferred. We know the old
aggregate results, seven priorities, stereo rule and parent studies.
We have not scored these partitions or controls. No training, fresh
holdout, discovery or translation check claimed.

## Data and candidate construction

Use the SHA-256 in [inputs](../inputs.sha256) for all named tables.
From [S19A](../../SOURCES.md#s19a-retagged-deployment) Assayag et al.
DSWP aab40e2, use one tag per date from #2357, 061b 078a 085a 090a
091a 097a 100b 103a 106a 114b 115b 119a 133a 134a. Same 14 dates in
2014–16. Strip sw. Reapply [their code](../answer-or-together/score.py).
Start at TsTo seconds and add positive ICI1 onward until nClicks, a
nonpositive gap or 40 gaps. Require Focal, 1 vs pooled 0. Remove any
other row sharing a mark within 1 ms inclusive with ANY wearer row
on its tag, or having equal nominal length and number of gaps with a
wearer row within 2 s and all corresponding gaps within 10 ms. Join
successive starts through 30 s after the running latest end and keep
spans at least 25 s with at least two of each role. Require 65 spans,
2,559 rows and 116 wearer/other pairs starting strictly under 150 ms
apart within a span. Recheck the count before scoring. No identity
use of local numbers. Include the 70 lacking a cross-mark distance
in [1,20) ms as a separate display. List #2887 priority other lines
383,1941,2246,2251,3112,3131,3298. CSV header line 1.

Require complete rows, >=3 clicks in each, 6–14 total (smallest with
a pace change on both sides, exact enumeration budget) and strictly
increasing union after rounding individual absolute times to nearest
microsecond. Keep the full 116 denominator for coverage. Use the same
gates on every near pair on the 17 [S04](../../SOURCES.md#s04-may-recordings)
sheets of #794. Of the 27 launch workbooks take sheet zero, skip
header, require all column B codes numeric 0 or 1, remove 140b clip 27
and 143a clip 8. Take nonblank times from column E on in order, 1 as
wearer, no cross-file links. May 20 and 23 2018 separately, 8 near
pairs expected. Reused dates, separate collection.

## One primary comparison

Input is a sorted vector of integer microseconds. Let labels begin
with 0 and try every binary word with >=3 of each, starts strictly
under 150000 apart. Cost L is the sum within tracks of absolute
natural log ratios of adjacent inter-click gaps, divided by total
marks minus four. All gaps included. Choose the minimum, breaking
ties after rounding cost to ten decimal places by lexicographically
smallest word. EXACT means every membership agrees up to a global
swap. Count failure to decode as a miss. Two comparators on the
same inputs: alternating 0101... and the split minimizing the pooled
sum of squared fractional deviations of gaps from their own track
mean, divided by total marks minus two, same tie rule. This second
rule favors constant tempo as in #1382 but has no anchors.

Score the mean within-date exact fraction, averaging dates equally
over supported dates. Require >=8 dates, >=50 pairs, >=50% exact and
at least 10 percentage points over BOTH baselines with a positive
advantage over both on every one-date omission. This is a utility
gate for sorting, not a significance test. Insufficient coverage is
inconclusive. Missing any performance gate retires the proposed
advantage here. Show counts, ties, 10,000 supported-date bootstrap
percentiles 2.5/97.5 (NumPy default_rng seed 2887), omit 090a+091a
together, losses/gains, unweighted and partial accuracy after the
better global swap. No hypothesis family of p-values. All other
contrasts below are diagnostics and cannot rescue this rule.

## When to ask for a second track

R is #2887's median absolute log ratio of adjacent pooled gaps after
discarding the first gap. Provisional alert if R >= 0.40 and best
L <= 0.25 (large changes vs small ones, operational choices). Veto
the alert when the shorter predicted row has >=90% and >=3 marks
matched in order to distinct marks on the other with a common signed
lag within ±2 ms per match. Try either direction, no lag cap. For
exactness sweep possible lag intervals, no fit by eye. This veto is
deliberately favorable to the competing explanation. Report both
rules. Scores before veto are the default provisional alerts.
An alert is a prompt for review. A clean timing test of two sources
would have to reject single-source controls, including copies.

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.,
  DSWP and CETI DominicaCodas.csv 7228c8e. Use 2005–12 rows through
  key 4930 (check year at end of Date), any type including noise,
  6–10 marks and all declared gaps positive. Start at zero. Report
  alerts for all, also only those that could pass the start test
  (second mark before 150 ms). Separate NOISE, collapse repeated
  microsecond gap vectors by date. These are annotated singles.
- S19A controls on the same 14 tags regardless of Focal: complete
  6–14 mark rows with no other annotation overlapping their closed
  span within REC. Apply the same possible-start comparison. Check
  Hamming errors and exact sorting after removing each mark in turn
  from the real pairs, retaining cases with >=3 per side and near
  starts. Report pair-average and worst-case results.
- Inspect the seven priorities, examples of changed labels, and the
  S07 cases in detail. Use #914's original delay rule as a comparison
  on its subset (one date), then test individual click assignments
  without the row labels. Include a single-source delayed-copy test.
  A follow-up note will specify sound processing before scoring it.

## What could this study detect?

This can disprove exact recovery, and one known single-source false
alert defeats a claim of guaranteed specificity. Even perfect agreement
with retrospective annotations cannot identify a caller. Simulated
controls measure recovery under the stated construction only. No
independent listener outcome or minimum biological effect is estimated.
Retain misses and unsupported groups. A second implementation will
reconstruct the primary comparison blind to the new code. A field test
would require recordings with independently localized sources, echo
paths, missed marks and continuous background detections.

## Timing and stereo cross-check before scoring

S07 DSWP 120 kHz, Paradise et al. a2e5d6d. Use the same
[delay code](../stereo_caller_label.py) and clip join as
[#914](../../theories/current/stereo-caller-label.md), no new
recording. This test uses measured directions conditional on
supplied onset times. Report the original pair class from median
delay per row, threshold >4 µs and three clicks each. Join clips
as below. Keep every accepted click's position to associate its
delay with the decoded membership, the supplied membership and
alternation. T-914 windows use row start to locate a clip, reject
any competing row mark in [−3,3) ms on the tag, peak ±240 frames
with 1200 frames of edge clearance, then the amplitude and correlation
gates below. For each partition require three measured clicks per
side. On comparable pairs report whether EVERY measured click of one
track is >4 µs to the same side of EVERY click of the other. Also
report the gap at zero and median separations as sensitivity. Compare
on common support. No ground truth, no inference about direct paths.

Historical dates normalize / to - and parse day first. Use one
earliest row per date and rounded vector regardless of type. Show the
same two-coordinate alert before/after the copy veto with and without
NOISE (upper case substring). For missed marks apply deletions to
eligible test pairs. Omit newly ineligible deletions. All decoding
and controls use sorted times rounded after accumulation. No score
for an impossible start. Suppressions apply to alerts only.

## Stereo challenge with a known partial copy

Can the timing alert and T-914 direction test both fire on two paths
made from the **same five cutouts**? Does a partial-copy check catch
the error? Paths are known by construction. One cutout might itself
include several arrivals. The experiment measures neither natural
echo frequency nor whale identity.

**Before scoring.** We know the T-914 and #2887 stereo results,
#2524 possible copy offsets and #2456 planted short-delay results.
The new mixtures are unscored. #2456 tested links near 8–10 ms.
Here we use longer delays, one missed pulse and a decoder given only
detected times. Expect some timing alerts in both arms, more joint
alerts with the channel shift. One strict success falsifies absolute
specificity in this construction. A failure to find one cannot
establish specificity.

**Inputs.** Verify the 220 hashes in
`experiments/stereo-caller-label.sha256` for S19A and S07. Use
T-914's sequence join of lines 2–219 to clips 1204–1422 excluding
1390. Require stereo 120 kHz and duration plus 1 s within 2.5 frames.
Include 1390 in T-83 exact PCM overlap grouping. One previously
studied date on sw061b, 2 March 2015.

* Take every complete mapped row with at least five marks. Test its
  first five without substitutions. Each needs 28 ms crop margin
  and no other mark within 28 ms inclusive in its REC, including
  its own other marks. Use all positive-gap prefixes on sw061b for
  competitors. Map to nearest frame at 0.5 s plus elapsed row time.
* As in T-914, filter with a fourth-order 2–45 kHz Butterworth
  bandpass, SOS forward and backward. Center each pulse on the first
  maximum summed absolute channel amplitude within ±240 frames of
  the mark. Require raw absolute amplitude below .999 in ±60 frames,
  filtered peak on each channel within ±3 frames above ten times its
  median absolute filtered amplitude, and an interior T-914 M1 lag
  peak with normalized correlation ≥.70 on [−60,60). Use all passing
  rows. Also tally just the lowest passing clip ID per component,
  chosen before mixing.

**Plant.** Take both raw channels in [−80,80] frames inclusive at
each center. Scale each cut with one common gain for its channels
to peak absolute amplitude .5 to favor detection. Preserve the five
center spacings. Pad 50 ms before and 150 ms after. Add independent
Gaussian background per channel at SD .001 using NumPy PCG64 seeded
by 2887000 plus clip ID, reusing the same background across arms.
Add a copy at .4 times the direct amplitude delayed by 50, 58 or
67 ms on the left, omitting click three or five. On the right use
the same delay or one extra frame (8.33 µs). Sum in floating point
without clipping. Twelve trials per row. Save no audio.

**Blind measurement.** Give the peak finder only the mixed waveform.
Reapply the bandpass. Use SciPy `find_peaks` on summed absolute
filtered amplitude, height ≥.05 and distance ≥240 frames. For nine
detections pass only sorted times rounded to integer microseconds to
`run.decode`. No planted positions, lags, levels, clip IDs or arm
labels enter the decoder. Measure M1 on the mixture at detected peaks
using the same quality gates. Require ≥3 accepted peaks in each
decoded track for a comparison. Flag median lags differing by >4 µs.
Missing measurements abstain.

**Audit.** After inference require exactly nine peaks within 12 frames
of planted left-channel centers in sorted order. For strict success
require the original direct/copy partition up to label exchange.
Require starts <150 ms apart, no between-track marks ≤1 ms apart
and no between-track gap in [1,20) ms. The full-rhythm copy screen
cannot fire on a 5/4 partition. Require both decoder alert and
direction flag. Show losses from attempted mixtures through detection,
eligibility, partition, alert and direction. Separate arms, delays
and omissions. Count strict successes where the no-shift arm also
recovers the eligible partition and alert with measurable direction
but stays at or below 4 µs. Give the first strict success if any.
Count distinct donors and components. Repeated trials are dependent.

**Partial copies.** Apply `run.copy_veto(times, labels)` to decoded
tracks. Require order-preserving one-to-one matches to one signed
delay within ±2 ms, ≥3 matches and ≥90% coverage of the shorter
track. A range of differences ≤4 ms fits. Report remaining strict
successes. Given true partition recovery all four copied clicks must
match by construction and the 12-frame tolerance, a positive control
for suppression. Separately count joint alerts on eligible decoded
tracks including wrong partitions, before and after suppression.
A successful veto does not identify a real pair as a copy.

## Follow-up after the first scores, 25 December

The first counts (first.txt, check.txt, echo.txt) show 46/110 exact,
below the date-average recovery gate. The agent's first controls
showed 9 alerts on 990 historical singles. In the engineered stereo
test 25 correctly split joint alerts were caught by the copy check.
**22 joint alerts survived when the partition was wrong.** These
counts were known before choosing the next check. The original verdict
stands. Add a deliberately different way to flag a partial copy.
No change to the decoder, thresholds, or eligibility after seeing
the scores. Complete the original acoustic and deletion diagnostics.

A wrong partition can hide the lag. Before using any labels, search
the sorted union for disjoint pairs of marks consistent with **one**
delay from 20 to 150 ms inclusive, error at most 2 ms per pair.
Either mark can be an early or a late arrival but no mark may be used
twice. Require at least three pairs, leaving at most one unpaired
mark. Use exact maximum matching or exhaustive search at the lag
interval endpoints. Reject an alert if either this or the first veto
fires. Print both separately on the real pairs, isolated rows, and
the same stereo trials, also before conditioning on exact placement
of all nine detections. Count donors. When placements pass, the
second veto must catch all the planted examples by construction.
What matters is how much else it vetoes and what gets through when
the planting key is hidden.

**Separate timing challenge.** Take S01 years 2005–12 through key
4930 as before but require exactly five clicks, no NOISE and
four positive gaps. Keep the first occurrence by date and rounded
gap vector in file order. For each row make a 5+4 union by adding
a shifted train without click 3 or 5. Take its times from the same
row, or from the next retained row in cyclic order with a different
date. Try 37, 83 and 121 ms. Also stretch every added gap by 1%,
rounding elapsed times to nearest microsecond before adding the lag.
This tests path change beyond the fixed-lag example. No random jitter.
Compare both the exact copy and the cross-date case, including the
stretched versions of each. Keep strictly increasing unions whose
true inter-row distances are all at least 20 ms. Show full counts,
alerts and suppression among alerts. Also apply the new matching
test to every eligible union regardless of alert. Demand >=90%
flagging of eligible unstretched same-row unions and <=5% flagging
of eligible unstretched other-date unions as a useful narrow check.
These are engineered inputs. Report the average of within-anchor-date
rates as a sensitivity and include both loss of the middle and last
mark. Reuse of rows and dates rules out a binomial interpretation.
This cannot establish natural specificity. The rule targets one
nearly complete copy only. Two or more unpaired marks, another
path, or faster change can evade it.

## Second follow-up after the fixed-lag and real direction checks

Results in controls.txt, paths.txt and echo.txt were known first.
The constant-lag union test catches 14999/14999 exact copies, but
only 2862/14447 stretched by 1%. The cyclic next-date control reuses
the same donors. Median direction passes 10/13 even under simple
alternation, while complete separation passes none there. Test
these vulnerabilities directly. These are stress tests chosen
after the scores. No revision of the initial recovery verdict.

1. Before any partition, fit a delay changing linearly. For matched
   marks x < y require |(y−x) − (a + b(x−t0))| <= 2000 microseconds
   where t0 is the earliest supplied mark, a is in [20000,150000]
   microseconds and |b| <= .0125. Demand disjoint marks, at least
   three edges, at most one unmatched mark as before. Also allow
   two unmatched as a stress. Enumerate all choices, prune infeasible
   partial sets, compare with another solver. This is a time-warp
   sensitivity, not a bound on ocean physics. Test all 116 and 8
   complete near-start unions including long ones, no size cut on
   the copy check. List actual matches. Also test all eligible
   artificial 5+4 mixtures from the first follow-up (same/cross, both
   rates, both omissions). Recheck the false veto fraction using a
   one-to-one other-date control: sort retained anchors by day then
   key, circularly shift by floor(n/2) positions. If any dates
   match, report them and omit. Count distinct donors. Compare
   exact fixed and affine flags. Report recovery after small timing
   errors: same source, shifts 37,83,121 ms, slopes −0.0065 and
   +0.0037 applied to the second row only, lost click 3 or 5,
   independent integer jitter uniform on [−500,500] µs per mark
   of both rows. NumPy default_rng(2895), file order, slope then
   lag then loss then 5+4 jitters, round before jitter. Repeat
   adding the same jitter and slope to a distinct-date control
   (one-to-one mapping, draw separately immediately after each same
   source case). Keep the same 20 ms inter-row screen. Count timing
   matches only, no decoder in these last challenges. Exact recovery
   is built in for jittered single copies within the assumed envelope.
2. On the same common stereo pairs in paths.txt, condition on the
   accepted clicks. For each pair enumerate all alternative partitions
   satisfying the decoder constraints, excluding the supplied word,
   with three measured marks on each side. Give the fraction passing
   median vs every-click separation >4 µs, also preserving the
   unordered nominal sizes. Average fractions over pairs. Repeat on
   pairs with every mark measured. This measures how many alternative
   allocations can pass a proposed check, not the probability two
   biological sources were present. Preserve the original table at
   T-914, including the one repeated rounded time on line 106 which
   is outside these pairs.

## Final diagnostic after seeing the competing assignments

On 13 usable pairs the median comparison passed on 1,865 of 2,868
competing words, the full separation on four. On the eleven complete
pairs the latter still passed on two alternatives. Does a *unique*
assignment survive a second estimator? This question follows the
M1 results. Reuse the M1 peak locations and the M2 calculation from
[T-914](../stereo_caller_label_posthoc.py), eightfold interpolation,
time-domain correlation, quadratic peak, correlation >=.70, no
boundary peak. No new sound. Take only the same eligible S07 unions
with every click measured, no separate track lengths. No partitions
if coverage is incomplete. For each estimator sort the clicks by
delay. A partition passes if a cut after >=3 marks with >=3 left
has a strict adjacent delay gap >4 µs, and the two starts in time
are <150 ms apart. Compare all such cuts with full enumeration.
Report ambiguity and disagreement with the supplied labels. Keep
only cases having one and the same unique partition under both
estimators, without the supplied labels or counts. Stress a ±1 µs
error per mark by requiring that same cut at >6 µs in both.
No accuracy gate or new validation. This is a diagnostic for choosing
which labels to recheck. The timing and delay controls share mark
locations with the annotators and every sound comes from one tag.
Stop after this check. Additional classifiers require new evidence.
