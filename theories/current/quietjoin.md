# The longest pooled gap was 19.60 ms shorter with both tracks’ endpoints fixed

T-789 · [#789](https://github.com/DenisSergeevitch/whales2human/pull/789) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan f3365b9](https://github.com/weals-theater/whales2human/commit/f3365b9c8e4179f3211035f5280ddcac32b9a8d5) · [Replay](../../experiments/README.md#longest-gaps-with-fixed-endpoints) · [Independent code](../../experiments/quietjoin_check.py)

**New whole-coda search.** On the other date, 29 April 2014,
[the SALLY and TBB overlap](#another-wearer-pair-gives-a-longer-maximum-on-both-receivers)
has a longer maximum on both receivers. A 1.917 ms pulse discrepancy
limits source confidence. [The WhAM search](#can-the-april-29-audio-be-located-in-wham)
could not authenticate the recording. A further TBB and SAM example
also goes in the opposite direction. No general reduction established.

**Earlier fixed-window test.** One further pair has [cross-tag support](#does-the-sign-survive-on-the-other-receiver) in six
windows. Both overlapping cases keep their sign on both receivers. The
[14-date comparison](#does-the-reduction-transfer-to-dominica-codas)
missed the 5% criterion. The [two May dates](#a-transfer-to-coda-recordings-off-dominica)
passed the planned rotation test narrowly. The [intact-rhythm
challenge](#what-if-the-replacement-is-a-real-sequence) failed.
Neither collection establishes a second sparring event.

## What changed after we fixed the edges?

The longest gap between observed marks from either track averaged
147.61 ms. Reordering the intervals inside each track while keeping
its first and last marks in place gave 167.21 ms. The observed
maximum is 11.72% shorter. The [planned test](../../experiments/quietjoin-plan.md)
passes for these plots. This is **one pair in one day**, and the
measurement does not establish that one whale adjusted to the other.

The question was selected from a [50-question screen](https://github.com/weals-theater/whales2human/blob/a71fabdbc766bb13d2e644805f23e63ad7711af3/experiments/fresh-50/README.md).
Our previous calculation closed each two-second window into a circle
and shifted one track. The maximum including the closing gap averaged
163.10 ms versus 179.07 ms across 999 shifts, with 11 as short or
shorter. Exact integration gave 178.80 ms, a reduction of 8.78%.
Dropping the closing gap from the score gave 11.47% reduction in the
simulation. Shifting still allowed a window edge to become an internal
gap. All these scores were known before the present test.

## One day's plots

[Berkenbaum et al. S130](../../SOURCES.md#s130-mauritius-sparring)
reported overlapping tracks for Ali and Daren off Mauritius on
4 May 2023, recordings 081356 and 085452. We use the same detector
as [#195](https://github.com/DenisSergeevitch/whales2human/pull/195),
following [#130](https://github.com/DenisSergeevitch/whales2human/pull/130)
and [#137](https://github.com/DenisSergeevitch/whales2human/pull/137).
[#319](https://github.com/DenisSergeevitch/whales2human/pull/319)
concerns coincidence and [#678](https://github.com/DenisSergeevitch/whales2human/pull/678)
concerns the next track and delayed arrival. We measure the longest
interval separating neighboring marks **after pooling both tracks**.

The four v1 energy panels supply 676 marks. The first grid starts
at each panel's first labelled tick. Of 34 complete nonoverlapping
two-second windows, 16 contain at least three marks from each track.
These windows contain 448 marks. No interval to the edge of a
window enters the score. An unmarked interval cannot establish silence.

We independently rotate each track's list of gaps by every possible
integer offset, including zero, then rebuild the times from the first
mark. Every list retains its final mark, number of marks, duration
and gap distribution. Each window contributes its observed and
expected maximum. Windows have equal weight inside a panel, then
panels receive equal weight. The procedure rearranges timestamps
within windows without changing assigned tracks.

| Scene | Windows | Observed ms | Expected ms | Reduction | Reduction omitting scene |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 | 6 | 125.62 | 149.01 | 15.70% | 10.58% |
| 4 | 4 | 105.15 | 124.47 | 15.52% | 10.85% |
| 8 | 3 | 221.49 | 241.07 | 8.12% | 13.75% |
| 9 | 3 | 138.18 | 154.29 | 10.44% | 12.11% |

Thirteen windows improve and two tie. Scene 3 at 34–36 s is a
counterexample, 150.74 ms observed against 135.22 ms expected.
At 44–46 s in the same scene, the values are 131.90 and 202.92 ms.
Scene 8 at 14–16 s gives 144.45 ms either way.

## How much survives?

Six of 9,999 joint draws give a mean at least as short. An
independent calculation on integer pixel columns enumerates all
2,686 within-window combinations. It then convolves their discrete
distributions, retaining multiplicity and counting ties. The exact
fraction is .000206. This is conditional on the chosen rotation
model and the original assignments. It is not a population
significance test.

Moving the origin by .25 through 1.75 seconds in quarter-second
steps gives reductions of 13.84%, 11.93%, 10.41%, 11.43%, 5.92%,
8.15% and 11.67%. Each grid retains all four panels and 15 to 17
windows, with many of the same marks. The time scale is 18.84 to
28.89 ms per pixel. In 199 uniform half-pixel perturbations of
individual marks with window selection repeated, the middle 95%
of the differences spans 13.39 to 20.00 ms. This tests readout
precision only.

Rotating a list can splice two previously distant intervals
together. As an extra **post hoc** control, keep each track's
whole gap list or reverse it, with equal probability. Both choices
preserve neighboring gap pairs up to direction. The expected
maximum falls to 162.36 ms. The observed value is 9.09% shorter. The exact
lower tail is .00269. Reversal can still alter speed trends.

## Limits

The independent calculation shares the same plot detector. No
validated timestamps entered this result. In the
[#137 review](https://github.com/DenisSergeevitch/whales2human/pull/137#pullrequestreview-6431635585)
the authors' timings changed a related selection. Direction and
video assisted track assignment, but timing itself also contributed.
Missing clicks, overlapping marks and echoes cannot be resolved here.
The rotations do not control for shared acceleration or a common
event in the scene. The conditional alignment of two plotted
tracks supports no inference about hearing, intent or who moved
next. The decisive check needs validated marks, independent track
assignment and other encounters.

## Four timing checks on the Mauritius figure

In the [T-130 review](https://github.com/DenisSergeevitch/whales2human/pull/130#pullrequestreview-6431604142)
@DenisSergeevitch reported four times in `20230504_081356_validated_clicks.csv`,
track 4, indices 152, 154, 156 and 159. [S130](../../SOURCES.md#s130-mauritius-sparring)
v1 page 37 labels track 4 in scene 3 as Daren. Each reported time
matches exactly one plotted Daren stem within one pixel, all
different. The largest discrepancy was 0.581 pixels. The last time
moves from 35.00808 to 34.99713 s, changing the count in the shifted
window starting at 35 s. No window eligibility changes on any grid.

[Replacing just those four estimates](../../experiments/quietjoin_review.py)
gave **147.61 against 167.18 ms** on the primary grid, with 6 of
9,999 draws as short or shorter. All seven shifted grids retained
a 5.92–14.08% reduction. This post hoc sensitivity uses the review
values. We could not verify the full CSV or every track assignment.

## Does the reduction transfer to Dominica codas?

**The effect was smaller and changed sign with the grid.** In
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) the
longest pooled gap averaged **244.07 ms against 249.50 ms** under the
same cyclic control. This 2.18% reduction misses the
[5% transfer criterion](https://github.com/weals-theater/whales2human/commit/2d1a775a9a604263a1e7b2a24b573818c8b1f8f7).
It was positive, so the planned verdict is **inconclusive**. These
encounters are independent of Mauritius but test a different vocal
context. All dates have been used in other studies.

### Which calls qualified?

From 3,933 rows on 23 tags, keep the tag with most valid wearer
calls on each of 14 dates. The day of year in every tag agrees with
its date after normalizing the month names. Exclude 838 rows whose
recording key lacks a suffix. This leaves 2,233 rows in 152 recording
segments. Reject windows touched by an invalid interval list, a
duplicate start in that segment or a conflicting claim by another
wearer on that date (same length and every interval within 2 ms).
We use the labelled duration to veto an invalid call's span.

Count full two-second bins from time zero on the tag clock, inside
the first and last reconstructed marks in each segment. The primary
grid gave 3,281 windows. Vetoes removed 83. Another 2,467 lacked
exactly two marked codas, 187 lacked the specified wearer and other
roles and 221 had fewer than three marks on at least one track.
**323 windows** in 70 segments remain, with 3,322 marks in 645 codas.
Row 175 spans two retained bins. We compare 5,606 joint rotations.
Each date gets equal weight after averaging within date.

| Date | Windows | Observed ms | Rotations ms |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 18 | 243.84 | 241.43 |
| 2014-04-24 | 7 | 317.87 | 355.10 |
| 2014-04-29 | 6 | 233.02 | 225.20 |
| 2015-03-02 | 66 | 288.75 | 285.81 |
| 2015-03-19 | 13 | 327.14 | 331.68 |
| 2015-03-26 | 70 | 284.06 | 290.08 |
| 2015-03-31 | 42 | 259.68 | 272.82 |
| 2015-04-01 | 24 | 195.51 | 204.47 |
| 2015-04-07 | 8 | 175.22 | 176.24 |
| 2015-04-10 | 28 | 211.28 | 208.93 |
| 2016-04-12 | 17 | 246.73 | 246.28 |
| 2016-04-24 | 2 | 183.69 | 168.33 |
| 2016-05-12 | 12 | 177.07 | 202.05 |
| 2016-05-13 | 10 | 273.08 | 284.55 |

The gap was shorter in 144 windows, longer in 126 and tied in 53.
Rows 175/176 at 7,182 s gave 461.57 against 337.24 ms. Rows 2126/2127
at 13,084 s gave 232.07 against 382.30 ms. Row numbers count the header.
Reversing each list with probability one half gave 248.20 ms.
Only 170 of 9,999 joint rotation draws were as short or shorter.
That tail measures conditional alignment of the assigned marks.
Across dates only 8 of 14 improved. The 95% date bootstrap interval
for the reduction in milliseconds was **−0.92 to +12.66**.

Deleting one date at a time gave reductions of 1.24% to 2.75%.
Shifting the grid in quarter-second steps gave 1.91%, 1.04%, 0.14%,
−0.53%, −0.006%, 0.21% and 0.26%. Each shift retained all 14 dates.
In 199 perturbations of starts by up to 50 microseconds, all retained
323 windows. The middle 95% of reductions was 5.430 to 5.436 ms.
This checks rounding only.

### When can we identify the pair?

- Requiring overlapping marked spans leaves 278 windows on 14 dates,
  227.38 against 232.26 ms. For non-overlapping spans the longest
  gap cannot change under these rotations.
- With at least three 1–10 ms pulse spacings in each full coda and
  medians separated by at least 0.1 ms, 217 windows on 13 dates give
  254.75 against 261.82 ms. Pulse spacing can vary with aspect and
  propagation path. It cannot establish individual identity.
- Six windows on **1 April 2015** support opposite focal credits on
  sw091a and sw091b, with wearer IDs 5759 and 5726. We matched each
  coda uniquely across tags using at least four marks, every interval
  within 1 ms and both copies within 1.5 s of the modal whole-second
  clock offset supported by at least five matches. Only sw091a enters
  the score, 211.56 against 216.32 ms. Four windows tie. The two
  overlapping cases are S19A rows 2615/2614 and 2684/2685 on A,
  2706/2705 and 2754/2755 on B. Two tags still give one encounter.

There are ten named wearer IDs plus the unknown code 9999. Some
wearers recur. The other local role can pool animals. Recorded marks
and pulse intervals do not verify direct arrivals or exclude echoes,
missing marks, shared acceleration or annotation effects. The
calculation establishes neither silence nor a listener response.
An [independent recount](../../experiments/quietjoin_audit.py)
agrees on all 2,658 window selections and 46,393 rotations over eight
grids. A replication still needs other identified sparring pairs.

## A transfer to coda recordings off Dominica

In two days of [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings)
the selected overlapping codas also had shorter pooled gaps. They
passed the [planned comparison](../../experiments/quietjoin_may_plan.md)
by a narrow margin. **Two additional checks weaken the evidence.**
These recordings are independent of Mauritius. The 2018 tag
excerpts were already studied in this repository. Focal and nonfocal
marks distinguish local roles. They cannot establish the identities
or number of pairs, or reproduce the setting of male sparring.

| Date or comparison | Clips | Windows | Observed ms | Rotations ms | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 May 2018 | 8 | 33 | 216.61 | 233.44 | 7.21% |
| 23 May 2018 | 4 | 7 | 296.34 | 311.01 | 4.72% |
| Equal dates, equal clips per date | 12 | 40 | 256.47 | 272.23 | 5.79% |
| Replace times by nearby audio peaks | 12 | 40 | 256.31 | 272.14 | 5.82% |
| Interpulse intervals differ by ≥0.50 ms | 6 | 11 | 261.00 | 278.86 | 6.40% |

The 27 clips contain 758 rows and 4,421 marks. Of 1,849 complete
two-second windows, we excluded 1,607 without exactly two rows, 84
without opposite roles and 78 without three marks each. The 80
remaining windows gave a 1.43%
reduction. Excluding disputed sheets as in [T-11](../failed/overlap.md)
left 65 windows and a 2.45% reduction. Six full rows matched
other-tag gap patterns, none among these windows. Seventeen windows
lacked overlapping spans. Two had a different row's mark within
5 ms. Six more lacked acoustic support at one or more marks.

The FLAC peak test passed at 428 of 435 tested marks. Searching
30 ms later passed at 16, with no whole window passing. The 40
retained windows contain 377 marks. Peaks support the presence
of local energy but cannot settle source assignment or direct paths.
The longest pooled gap was shorter than the rotation mean in 27
windows and longer in 13. In sw140b clip 11 at 98–100 s, rows
27 and 28 gave 399.18 against 278.27 ms. Conversely in clip 13
at 58–60 s, rows 19 and 20 gave 183.03 against 345.93 ms.

Of 9,999 joint draws, 444 gave a mean as short or shorter (plus-one
tail .0445). Omitting any clip left a 3.71–10.95% reduction. Shifting
the grid by .25 through 1.75 s gave 3.88%, 8.03%, 6.51%, 3.60%,
5.71%, 1.34% and 3.96%. Each grid retains both dates.

A [second calculation](../../experiments/quietjoin_may_check.py)
matched all 40 windows and both score sets, checking the totals
over 553 local rotation combinations. With 999,999 fresh draws the tail was .0483.
The following diagnostics were **post hoc**.

- Some rotations bring the tracks closer than the 5 ms guard
  permits in the observations. Retaining the 469 qualifying
  combinations gave 270.42 ms and a tail of .0681.
- Retaining or reversing each gap sequence, preserving adjacent
  intervals up to direction, gave 268.79 ms and a tail of .1109.
- Equal window weights within each date gave 273.42 versus 292.10
  ms, tail .0090. The planned clip weighting gives a single window
  in three different clips on 23 May one eighth of the total weight
  apiece.

All these tails are conditional on the chosen rearrangements.
Two dates cannot supply a population interval. Structural rhythm
within a coda, overlap-dependent detectability and assignment
remain plausible explanations.

## What if the replacement is a real sequence?

Our [post hoc challenge](https://github.com/weals-theater/whales2human/blob/ff9670debe3c948ea4f1abb9b37c82a9af52d2dd/experiments/interval-atlas/paired/protocol.md)
reuses the two Dominica collections after seeing the rotations.
A rotation can break the natural order of a coda. We kept the
wearer sequence and both endpoints of the other track. We replaced
the interior of the latter with an actual sequence of the same
in-window count from another recording segment that day, linearly
rescaled to the original span. Require overlapping spans in both
target and donor windows on the zero grid. Use all eligible donors,
then average by window within segment, by segment within day, and
equally by day. This changes the eligible subset and the S19A
weighting, so compare within rows only.

| Sample and donor | Windows | Segments | Dates | Links | Observed ms | Replacement ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A same date | 225/278 | 58 | 10 | 2,660 | 228.64 | 228.26 |
| S04 same date | 40/40 | 12 | 2 | 224 | 256.47 | 266.00 |
| S19A other date | 275/278 | 65 | 14 | 17,972 | 227.99 | 228.58 |
| S04 other date | 21/40 | 12 | 2 | 86 | 259.73 | 251.39 |

**The prediction of a shorter maximum in both collections fails.**
For S19A the same-day advantage is −0.38 ms and ranges from −1.07
to +0.67 ms on omitting each date. S04 gives +9.52 ms with +0.43
and +18.62 on separate dates. Using other-day donors changes
the sign on the smaller eligible May sample. These comparisons
keep observed rhythms intact up to scaling. They still borrow
the endpoints from the actual pairing. Repeated donors do not
add encounters. Synthetic positions may violate the original
close-mark or signal criteria. We verified the means by a
second calculation using integer cross-products and exact
fractions. The difference on the original Mauritius panels
remains descriptive. A convincing transfer requires other
identified sparring pairs with timing-independent assignment.

## Does the sign survive on the other receiver?

**Yes for the two witnessed overlaps in this one encounter.**
We [fixed this diagnostic](https://github.com/weals-theater/whales2human/commit/e92ea0a49a2dfc1f84be5d62d9f0c43945a96545)
after seeing the S19A result on sw091a. On 1 April 2015 the two
wearer IDs in the retagged table are 5759 (TBB, sw091a) and 5726
(SAM, sw091b). We used only the six pairs with matching patterns
and opposite credits described above. We kept the click ordinals
selected in the first recording when scoring their counterparts
in the second. The second recording has its own times. No alignment
of clocks or reselection on its grid enters the score.

| A rows | B rows in corresponding order | Marks | A observed / control ms | B observed / control ms | Spans overlap on both |
| --- | --- | --- | --- | --- | --- |
| 2615 / 2614 | 2706 / 2705 | 5 + 3 | 73.950 / 93.289 | 73.957 / 93.337 | Yes |
| 2673 / 2674 | 2743 / 2744 | 4 + 5 | 297.658 / 297.658 | 297.167 / 297.167 | No |
| 2684 / 2685 | 2754 / 2755 | 5 + 5 | 64.700 / 73.919 | 60.400 / 70.514 | Yes |
| 2689 / 2688 | 2759 / 2758 | 5 + 5 | 353.149 / 353.149 | 357.933 / 357.933 | No |
| 2691 / 2690 | 2761 / 2760 | 5 + 5 | 248.523 / 248.523 | 253.617 / 253.617 | No |
| 2695 / 2694 | 2765 / 2764 | 5 + 5 | 231.357 / 231.357 | 236.150 / 236.150 | No |

The two overlaps retain the direction on both receivers. In the
other four, the order of the within-track intervals cannot affect
the longest gap, so these four ties provide no evidence of alignment.
Matching the entire interval pattern across tags favors agreement
between receivers. This checks sensitivity to the second recording
geometry. It adds no independent observations to the 14 dates,
does not resolve the failed donor test and does not replicate the
Mauritius sparring context.

## Another wearer pair gives a longer maximum on both receivers

**A second date supplies one counterexample under the annotation
rule. Its source assignment is uncertain.** On 29 April 2014 the
deployment labels are SALLY (sw119a, 6052) and TBB (sw119b, 5759).
TBB also appears in the previously studied pair with SAM on
1 April 2015. The new comparison adds one date to the two-receiver
overlap check, within the already used Dominica archive. It cannot
supply a new sparring encounter or two entirely different animals.

### Search beyond two-second bins

[Plan before the whole-coda search](https://github.com/weals-theater/whales2human/commit/2b5bf039e18765f6818d96afcd6f63dcd11dfd30)
· [Commands](../../experiments/README.md#t-789-whole-coda-search)
· [Independent recount](../../experiments/quietjoin_pairs_check.py).

On all 14 [S19A](../../SOURCES.md#s19a-retagged-deployment) dates
we allowed any explicitly nonfocal local role, searched both directions
and kept complete codas of three or more clicks. A link is one coda
on two tags. A reciprocal pair requires two links, with a different
wearer credited for each coda. We used the [T-297](pair-range.md)
clock screen. Equal counts and every interval within 2 ms identify
candidate copies. The unique most common whole-second clock offset
needs at least five matches. Require unique links within 1.5 s of
that offset. The control offsets 30 s away gave no links.

Of 3,933 rows with 22,365 declared marks, 3,919 had complete
positive intervals and at least three clicks. Five of ten same-day
tag combinations met the clock requirement. Of 368 candidate links,
329 lay in a qualifying offset band and all 329 were unique. The
focal screen rejected 167 links, other wearer claims removed four
and competing marks within 2 ms removed 20 more. Of 138 retained
directed links, 85 credited the first tag and 53 the second.

| Tags | Unique links | Close pairs | Overlap on both | Reciprocal overlaps before quality checks | Kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| 078a/c | 9 | 1 | 1 | 0 | 0 |
| 090a/b | 176 | 27 | 22 | 0 | 0 |
| 091a/b | 60 | 15 | 4 | 4 | 3 |
| 119a/b | 75 | 4 | 2 | 1 | 1 |
| 133a/b | 9 | 0 | 0 | 0 | 0 |
| Total | 329 | 47 | 29 | 5 | 4 |

Close starts fall within 2 s on either receiver in one recording
per view. Of those 47 pairs, 19 had reciprocal labels before
quality checks. The five with spans overlapping on both receivers
include 091a rows 2630/2631 and 091b 2721/2722, lost to competing
marks. The remaining four have distinct wearer IDs, no third
annotated row touching the combined span and at most 2 s of marks
on each receiver. No retained pair reuses a call. Missing annotations
and unobserved echoes are still possible.

### Four whole-coda comparisons

Rows count the header. Columns give observed maximum and mean of
all independent within-coda cyclic gap rotations in ms, separately
on each receiver. Each receiver uses its own clock.

| S19A rows on A | Rows on B, same order | A observed / mean | B observed / mean | Shorter on both |
| --- | --- | ---: | ---: | --- |
| 119a 3509/3510 | 119b 3604/3605 | 350.411 / 333.015 | 350.417 / 332.686 | No |
| 091a 2614/2615 | 091b 2705/2706 | 83.166 / 94.975 | 83.181 / 95.026 | Yes |
| 091a 2675/2676 | 091b 2745/2746 | 73.466 / 72.353 | 74.029 / 72.631 | No |
| 091a 2684/2685 | 091b 2754/2755 | 64.700 / 73.919 | 60.400 / 70.514 | Yes |

On 119 the three-click coda falls entirely inside the second gap
of the five-click coda. The longest gap is the first one, already
over before the shorter coda begins. Four of eight rotations tie
the observed maximum and four shorten it on each tag. This defeats
the shorter-gap prediction for that marked pair. Only one additional
date qualified against the planned minimum of three, so transfer
remains **inconclusive**. Requiring four clicks and a gap match
within 1 ms leaves 313 unique links and only the three 091 overlaps.

The original two 091 overlaps keep their direction. The first now
uses five plus five marks instead of five plus three. The additional
091 pair also gives a longer maximum. The six original window
comparisons above stay as scored. The other four nonoverlapping
windows cannot qualify in this design.

### How credible is the source assignment?

Median interpulse intervals (IPI) in ms use at least three values
between 1 and 10 ms per call. The order follows the row pairs above.

| A rows | A medians | B medians | Within-tag contrast ≥0.10 ms, same sign on both |
| --- | --- | --- | --- |
| 3509/3510 | 2.833 / 3.317 | 2.917 / 5.233 | Yes |
| 2614/2615 | 3.083 / 2.900 | 3.117 / 2.867 | Yes |
| 2675/2676 | 2.925 / 3.000 | 3.033 / 3.067 | No |
| 2684/2685 | 2.883 / 3.108 | 2.892 / 3.100 | Yes |

The 119 three-click medians differ **between receivers by 1.917 ms**.
The planned contrast within each recording passes even with that
large disagreement. As a post hoc check the [T-81](two-tag-order.md)
start-lag rule gives 400.3 vs 401.6 ms. The 1.3 ms difference falls
below its 4.410 ms allowance. Only 091 rows 2684/2685 clear this
additional rule. Echoes, sensor orientation or a spurious assignment
remain possible. The 119 example challenges the timing pattern under
the stated labels. It cannot confirm that those animals produced
both series or heard one another.

### What other records contribute

- A separate decimal enumeration on S19A gave the same four pairs
  and scores. A **post hoc** check of [Gero and DSWP's AllCodas,
  S81A](../../SOURCES.md#s81a-april-annotations) recovered the same
  four from 3,948 rows with catalogue IDs. Workbook rows
  3527/3522 and 3617/3633 agree with S19A on the 119 roles, counts,
  starts, intervals and IPI values at the tabulated precision.
- [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
  provides a coverage check. Of 3,840 rows on 13 dates, 3,826
  qualified by length and intervals. Of 335 unique links, 30 pairs
  overlap on both tags and four survive the role and quality checks.
  Rows 3415/3416 and 3510/3511 describe the 119 case. These two
  tables and S19A reuse the same recordings.
- [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) supplied
  847 rows with 4,939 marks in 30 sheets including three duplicate
  views used only for this search. Two of 68 same-day cross-tag
  clip combinations met the clock screen. The 22 unique links
  yielded just one close reciprocal pair on 20 May 2018. Its marked
  spans did not overlap, consistent with T-81. On 23 May the sample
  has only one tag. This count does not establish absence of other
  animals. We still need further dates with independently identified
  sources, reliable pulse measurements and concurrent audio.

## Can the April 29 audio be located in WhAM?

After observing the pulse discrepancy we [registered an archive
search](https://github.com/weals-theater/whales2human/commit/ba4b15de19da6ae46abdba2a3c785bb52449b99d).
Using the [S07 WhAM clips](../../SOURCES.md#s07-wham-clips)
and the [T-81 peak detector](../../experiments/two_tag_audio.py),
we tried every detected peak on all 2,634 channels of 1,501 files
as the first of eight marks reconstructed separately for each tag.
We required distinct peaks in the same channel for all marks.

**Neither complete pattern matched within 0.15 ms.** The five-click
track alone matched 10 files for A and 12 for B. None of those
hits came from the 438 channels at 120 kHz. Even a five-click
match cannot authenticate the three-click track that needs checking.
The known positive examples in clips 1258 and 1260 were recovered
on both channels at this tolerance.

| Files at 1 ms tolerance | Original | Reversed | Later call delayed 30 ms |
| --- | ---: | ---: | ---: |
| sw119a, 120 kHz | 6 | 3 | 5 |
| sw119b, 120 kHz | 5 | 2 | 3 |
| sw119a, all rates | 46 | 42 | 48 |
| sw119b, all rates | 44 | 41 | 47 |

At 0.15 ms neither decoy matched either eight-mark pattern.
At 1 ms the controls also produce many candidate offsets. The
archive lacks a verified tag and date link for this event. Missed
peaks, channel selection, a cut through the event or annotations
at a different point in a pulse could prevent retrieval. This
search cannot decide whether the two source labels are right.
We need the original two recordings around 2895.448 s on
sw119a and 1025.2874 s on sw119b with their time references.

## How close was a third date?

**The March obstacle is attribution.** In the 31 March 2015 recordings
from PINCHY and FORK, 22 of 27 close pairs overlapped on both tags.
None credited both wearers reciprocally. The one reciprocal pair
without overlap had a gap of 1,259.8334 ms on the limiting tag and
failed the 2 s combined-span limit. These are catalogue labels.
Neither the source of a disputed coda nor hearing is established.

[Plan frozen before calculating margins](https://github.com/weals-theater/whales2human/commit/39a7a9c2c3dae94b73e643bb1312e596b73d4fa7)
· [Replay](../../experiments/README.md#t-789-annotation-limits).
This exploratory audit reuses the [S19A](../../SOURCES.md#s19a-retagged-deployment)
links above. #715 asked whether overlap reversed across receivers,
#747 and #768 compared pulse evidence, and #774 and #877 tested
constraints from depth and travel time. Here we ask how many focal
entries would have to change, or how far apart the boundaries were,
to meet two necessary conditions for the original overlap test.

For each tag use the later start minus the earlier end. Take the
larger value across receivers. Strict overlap needs a negative
value. Shifting either entire coda by up to 1 ms in either direction
can bridge a positive gap strictly below 2 ms at most. This is a
sensitivity limit chosen from the matching rule. The size of the
actual timestamp error is unknown. Compare the four row-level focal
flags to both possible reciprocal assignments. Charge one for
each different or missing flag. A change of flag alone cannot
supply a missing identity.

The table covers the 47 close pairs from 329 unique links. Each
entry shows the result before / after holding the other exclusions
fixed. These remove competing marks within 2 ms, overlapping third
series, invalid recording keys, existing wearer conflicts and spans
over 2 s. A dash indicates no such comparison. The remaining tag
combination 133a/b had no close pairs.

| Tags | Close | Overlap | Fewest flag changes in overlaps | Closest reciprocal miss in ms |
| --- | ---: | ---: | ---: | ---: |
| 078a/c | 1 / 0 | 1 / 0 | 1 / – | – / – |
| 090a/b | 27 / 13 | 22 / 13 | 1 / 1 | 1259.8334 / – |
| 091a/b | 15 / 12 | 4 / 3 | 0 / 0 | 119.5583 / 119.5583 |
| 119a/b | 4 / 2 | 2 / 2 | 0 / 0 | 441.5083 / – |

- The closest reciprocal miss anywhere was rows 2686/2687 and
  2756/2757. Moving both calls by 1 ms each adds **zero pairs**.
  On 31 March the reciprocal miss was 2231/2232 and 2518/2519.
- Of the 13 March overlaps left after other exclusions, nine
  are a single focal flag away and four require two changes.
  For example 2037/2038 and 2322/2323 give flags 01 and 00.
  Row 2322 would need a wearer credit. All nine such rows on
  sw090b have IDN 0. Original synchronized sound and a reliable
  assignment to FORK would be needed to check those cases.
- On 078a/c, rows 1352/1353 and 1479/1480 would need one change.
  Row 1354 comes within 0.0395 ms of 1353, and third rows 1354
  and 1481 touch the combined spans. On 091a/b even the existing
  reciprocal overlap 2630/2631 and 2721/2722 remains excluded.
  The minimum competing separations are 0.0144 and 0.0500 ms.
- Allowing one flag change per pair gives 21 possible overlaps
  before exclusions and 14 afterwards, including the original
  four. Adding the timing allowance leaves those counts unchanged.
  Outside 091 and 119 this gives at most two dates before exclusions
  and only 090 afterwards. This optimistic bound ignores identity
  repair and possible row sharing. **No new pair qualifies.** The
  four retained pairs and original pooled-gap scores stand.
  The earlier requirement of three new dates remains unmet.
  A second arithmetic check from raw decimal fields reproduced
  the margins and edit counts on all 47 pairs.

### Further archive checks

The [S28V](../../SOURCES.md#s28v-caribbean-repertoires) workbook from
Vachon et al. contains 18,063 FULL rows. All 23 recording prefixes
beginning with sw occur in S19A. The table has counts and intervals
but lacks within-recording onset and focal fields. A prefix match
does not identify an individual call. Additional channels also need
distinct wearers. The [Jacobs et al. localization data](https://data.mendeley.com/datasets/msvscjgtfp/2)
use a vertical array, and the [CETI birth study, Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13022504/)
reports one underwater hydrophone. Neither measurement supplies the
missing simultaneous two-wearer credits. This search does not exclude
unpublished records or future releases.

## Could WhAM locate the March overlaps?

**No complete match at the planned 150 µs tolerance.** We searched
all 1,501 WhAM clips for the nine March overlaps that were a single
wearer credit away from reciprocal labels. We cannot assign any of
the disputed calls to FORK. The previous four reciprocal pairs and
their scores stand.

[Plan before the search](https://github.com/weals-theater/whales2human/commit/d5782b33910fb385d4aac85518c75030598ef1ee)
· [Commands](../../experiments/README.md#march-overlap-audio-search)
· [Clock locators](../../experiments/quietjoin_march_locators.py)
· [Search code](../../experiments/quietjoin_march.py)

### What the tags identify

[Tønnesen et al. S196T](../../SOURCES.md#s196t-tag-inventory)
list PINCHY (5560) and FORK (5151) on 31 March 2015 in
[Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5).
In [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment),
sw090a has the PINCHY wearer credit and sw090b has FORK. The wearer
name alone cannot identify every caller. In the
nine candidate pairs the disputed sw090b rows still have IDN 0.

For example, S19A rows 2037/2038 are in sw090a001_5117, starting
at 5138.6318 s on its deployment clock. Their other views, rows
2322/2323 in sw090b001_3663, begin at 3688.8266 s on a different
clock. The locator prints all 18 windows, recording names, coda IDs
and bounds from the earliest start through the last annotated mark.
These are search windows. A UTC conversion or audio file offset
would require an additional clock map.

The corresponding [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
files sw15_090aprh10.mat and sw15_090bprh10.mat are available.
Both passed [the sensor checksums](../../experiments/translator/sensors.sha256).
They contain A, Aw, M, Mw, fs, head, p, pitch and roll at a sampling
rate of 10 Hz. Neither file contains the acoustic waveforms. The
[WhAM release](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
contains numbered WAV clips with no explicit link to these deployment
times. Its [dataset card](https://huggingface.co/datasets/orrp/DSWP)
describes a mixture of tag and hydrophone excerpts.

### All marks on each receiver

From each tag separately, pool and sort the marks of both overlapping
calls. The 18 templates have 10 to 13 marks each. Scan all 2,634
channels of [Paradise et al. S07](../../SOURCES.md#s07-wham-clips),
including 438 at 120 kHz. Apply the T-81 bandpass and peak detector.
Anchor the first mark to a detected peak and require a different,
successively later peak for every other mark. Compare with reversing
the whole template and with delaying the later call by 30 ms.
Two independent timing checks agreed. One checks nearest peaks
and assigns them forward, the other works backward using inclusive
integer sample bounds. Both use the same detected peaks.

At 150 µs there were zero target or decoy matches. No candidate
remained to check on a second channel or against a neighboring call.
The positive controls recovered [S01](../../SOURCES.md#s01-dominica-dialogues)
rows 56 and 58 in clips 1258 and 1260 respectively on both channels
within 1 ms of 0.5 s. These single-call controls cannot establish
sensitivity to longer, overlapping calls.

At **1 ms** the search becomes nonspecific. Each row counts unique
files, channels and templates with a match, then the sum of
template–channel–anchor matches. Files, channels and positions
can represent the same sound many times.

| Rate | Pattern | Files | Channels | Templates | Matches |
| --- | --- | ---: | ---: | ---: | ---: |
| All | Observed | 73 | 131 | 18 | 69,365 |
| All | Reversed | 86 | 149 | 18 | 70,230 |
| All | Delayed | 73 | 124 | 18 | 57,526 |
| 120 kHz | Observed | 27 | 39 | 4 | 97 |
| 120 kHz | Reversed | 36 | 54 | 6 | 169 |
| 120 kHz | Delayed | 26 | 33 | 6 | 90 |

The search cannot exclude a clipped excerpt, weak marks, echoes
or different timing precision. To test these assignments we still
need original tag channels tied to the two clocks and evidence
about the speaker independent of the disputed labels. This source
check adds no biological encounter or evidence of hearing.

## Can one coda identify a March clip?

T-789 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

**Neither apparent match from the nine disputed overlaps identifies
a recording.** The [previous search](#could-wham-locate-the-march-overlaps)
found no complete two-call pattern within 150 µs. At 1 ms even
reversed patterns matched in 86 files against 73 forward. A short
clip might contain a single coda and cut off its companion. We
[fixed a separate search](https://github.com/weals-theater/whales2human/commit/f0479af26a5d2868048931ff32a1e3357dca8732)
before scoring single calls and kept the earlier result.

### Which recordings qualified?

Use the 31 March 2015 annotations of [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment).
Of 333 sw090a rows, 332 qualified. Of 295 sw090b rows, 293 qualified.
Require a recording key with an underscore, positive intervals and
at least five marks, allowing shorter codas for the disputed calls.
All 36 individual views from the nine overlaps qualified with at
least five marks. The 625 qualifying rows can include several views
of the same event. Row numbers here count the header.

Scan all 1,501 [Paradise et al. WhAM files, S07](../../SOURCES.md#s07-wham-clips).
Of 2,634 channels, 1,153 have a [T-81 peak](../../experiments/two_tag_audio.py)
within 2 ms of the presumed 0.5 s crop position. Require a different
successive peak within 150 µs of each offset. Check the first five
marks and then the complete coda, comparing the same calls with
interval order reversed. Forward and backward peak assignment agree.
Both [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
controls, rows 56 and 58 in clips 1258 and 1260 respectively,
pass on both channels with starts within 1 ms of 0.5 s.

| Timing | Marks | Distinct rows | Files | Row, file and channel combinations | Disputed rows |
| --- | --- | ---: | ---: | ---: | ---: |
| Forward | First five | 21 | 16 | 24 | 2 |
| Reversed | First five | 33 | 19 | 33 | 2 |
| Forward | Whole call | 19 | 16 | 22 | 2 |
| Reversed | Whole call | 28 | 18 | 28 | 2 |

A lead requires the **same complete call on both channels** with
anchors within 1 ms, plus at least three common companion marks on
both channels. Use the paired call for disputed examples and the
nearest other start in the same recording elsewhere. Check only
marks inside the clip and more than 2 ms from all selected marks.
No complete call, forward or reversed, passed the two-channel test.

- In 493, channel 2 matched row 2180 on sw090a at zero-based sample
  24017. None of the five covered marks from its companion row 2181
  matched. Channel 1 matched another row, 2214, and reversed row 2307.
- In 494, channel 1 matched row 2330 on sw090b at sample 24010.
  Two of five covered marks from row 2331 matched. Reversed row 2468
  matched at that same anchor.

These rows belong to different overlaps. Reversal fits and competing
placements limit specificity. A different crop origin, a weak mark,
an echo or clock error could also hide a real match. The
[timing replay](../../experiments/README.md#march-single-coda-search)
makes no manual assignments.

### Does the spectrum support clip 493?

**No.** The single-channel timing fit for row 2180 fails all
three [spectral checks fixed after the timing scan](https://github.com/weals-theater/whales2human/commit/bbe1b7186762332ea677debaa4b1a9d006bac3f5).
The five clicks score .780344 against coda 7107. We required .85,
a rank of 14 or better among 1,316 reference codas and first place
among the 299 with the same five automatic labels. Its ranks are
94 and 79. This weakens the case for retrieving the same waveform.

We joined the [S19A](../../SOURCES.md#s19a-retagged-deployment)
marks to [Beguš and Sprouse's S182C spectra](../../SOURCES.md#s182c-click-spectra)
and [Beguš et al.'s S58B labels](../../SOURCES.md#s58b-spectral-labels)
by coda number. The other disputed fit, row 2330 in clip 494, is
coda 7263. It has no reference in either spectral table used here.
Row 2330 is local role 3 with ID zero. FORK names the wearer.
Neither 493 nor 494 appears in the [47 earlier inferred links](../../experiments/recipient/wham.csv).

On [Paradise et al.'s WhAM excerpts](../../SOURCES.md#s07-wham-clips)
use channel 2 and the first five marks. Keep the timing anchor 24017
in 493. The controls use the nearest T-81 peak within 1 ms of 0.5 s.
Repeat both controls after resampling to 48 kHz. At 120 kHz for
analysis, locate the largest absolute sample within 150 µs of each
expected mark. Use the [published 3.5 ms window](https://www.biorxiv.org/content/10.1101/2025.06.09.658556v1.full)
and normalize the 34 power bins between 2 and 10 kHz separately per
click. Average the five sums of square roots of corresponding power
fraction products. A value of one means identical normalized shapes.

| Clip | Coda | Input kHz | Score | Rank overall | Rank within first five labels |
| --- | ---: | --- | ---: | ---: | ---: |
| 1258 | 4985 | 120 | .997709 | 1/1316 | 1/742 |
| 1258 | 4985 | 48 simulated | .997742 | 1/1316 | 1/742 |
| 1260 | 4987 | 120 | .998135 | 1/1316 | 1/742 |
| 1260 | 4987 | 48 simulated | .998149 | 1/1316 | 1/742 |
| 493 | 7107 | 48 | .780344 | 94/1316 | 79/299 |

Both controls begin with five a labels. Coda 7107 has five i labels,
with individual scores .739, .780, .813, .760 and .809. The controls
are two examples from the same deployment. Their resampled versions
test rate conversion only. They cannot establish sensitivity to
overlap or a different receiver. Decimal timing, direct Fourier
sums and distances between square-root spectra reproduce the peak
positions, scores and ranks in the [replay](../../experiments/README.md#clip-493-spectral-check).

The two disputed WAV headers report stereo 48 kHz. [Sharma et al.](https://www.nature.com/articles/s41467-024-47221-8)
describe stereo 120 kHz DTag audio. The [WhAM card](https://huggingface.co/datasets/orrp/DSWP)
includes other recording systems and lacks per-file provenance.
Neither the rates nor the failed comparison can rule out another
recording of the same event. No date, caller credit or encounter
has been added.

## Are clips 493 and 494 centred on the proposed March calls?

**The observed file lengths disagree with that placement.** A different
catalogue sequence describes the lengths of the two files and all ten
immediate neighbors. The competing acoustic test at 0.5 s also failed.
This follow-up uses [Sharma et al. S01 DominicaCodas.csv](../../SOURCES.md#s01-dominica-dialogues),
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) and the full
[Paradise et al. S07 archive](../../SOURCES.md#s07-wham-clips), all based
on Dominica Sperm Whale Project recordings.

### Which cuts reproduce the planned crop?

[First plan](https://github.com/weals-theater/whales2human/commit/ccad1102943a1394ba5ea978e2a7bf6f81bf7b3e)
· [Replay](../../experiments/README.md#competing-crop-placements)

Count a half-second margin on each side and allow two samples
of error in the resulting length. The coda numbers and gaps for
both proposals agree with S19A. Signed error is file duration less
one second and the proposed coda duration.

| Clip | Proposed coda | Call duration, s | File duration, s | Error, ms | Pooled power check |
|---|---:|---:|---:|---:|---|
| 493 | 7107 | .901600 | 2.164708 | +263.108 | Fail |
| 494 | 7263 | 1.276763 | 2.222500 | −54.263 | Fail |
| 1258 | 4985 | .393050 | 1.393050 | 0 | Pass |
| 1260 | 4987 | .309833 | 1.309825 | −.008 | Pass |

Even bypassing length, neither March proposal passed on either
channel. Both controls passed on each. The [T02 test](../../experiments/recipient/wham.py)
requires power at least 100 times the median within 2 ms of each
expected mark, with peak timing errors spanning at most 1 ms.
Apply it after summing powers across channels. Reject a fit when
reversal or a cyclic shift of its intervals also passes. Require
one retained file per entry and one retained entry per file.

Of 8,719 S01 entries, 936 fell outside five to ten clicks and five
failed the gap or duration check. This left 4,380 early and 3,398
later entries, including 602 on 31 March 2015. Counts are file and
catalogue entry pairs across 1,501 files. No March 31 pair passed
the pooled test, even with extra allowance for rounded durations.

| Length allowance | Length fits | March 31 length fits | Pooled | After decoys | Unique |
|---|---:|---:|---:|---:|---:|
| Two samples | 2,211 | 52 | 347 | 345 | 345 |
| Plus 0.5 ms | 14,244 | 785 | 374 | 371 | 328 |

Summing gaps in place of the reported duration removed one length
fit under the first rule and preserved all other counts. Of the
345 strict leads, 196 were at 44.1 kHz on eight dates in 2005,
22 at 96 kHz on 15 February 2007 and 127 at 120 kHz on 2 March 2015.
There were **zero at 48 kHz**, the rate of both disputed clips.
The lack of a power match at that rate has unknown sensitivity.

### A sequence from February 2010

Two length-only matches for 493 were 1317 and 1337, and for
494 they were 788 and 1318. The consecutive pair 1317 and 1318
suggested a candidate sequence before the [second plan](https://github.com/weals-theater/whales2human/commit/e52f336792698231ead01362dd8ea34f4abe1838).
Holding the ID difference at 824, we predicted the durations of
488–492 and 495–499. All ten were within two samples. Of 9,837
other complete forward and backward alignments in the older table,
none matched more than one neighbor. All twelve entries in that
sequence carry the date 12 February 2010. This is a check of the
catalogue order and crop lengths only.

For each proposed call fix its endpoints. Compare the actual gap
order with every permutation using mean log power at interior
marks relative to median power. Larger is better. The table gives
the number of assignments as good or better, counting the original
and ties within 1e−10. The origin here remains 0.5 s.

| File and candidate | Assignments | Pooled rank | Channel 1 | Channel 2 |
|---|---:|---:|---:|---:|
| 493, 1317 | 720 | 606 | 569 | 522 |
| 494, 1318 | 720 | 291 | 279 | 295 |
| 493, 7107 | 24 | 2 | 2 | 4 |
| 494, 7263 | 24 | 14 | 14 | 12 |
| 1258, 4985 | 40,320 | 20 | 20 | 20 |
| 1260, 4987 | 24 | 1 | 1 | 1 |

Both older candidates missed the top 1% gate. Ranks across different
click counts and durations are descriptive. The second plan described
both controls as five-click records. Coda 4985 actually has nine.
The full result above retains all nine clicks.

### Can neighboring files fix the timing?

[Third plan](https://github.com/weals-theater/whales2human/commit/0a368bed4a1014cbc2a3d1639a01a93e37c2a1b8).
Without using 493 or 494, fit one common onset on the ten neighbors
by scanning 0.002 to 0.998 s at 0.1 ms steps. Average the log scores
over all marks in a file, then across files. No two of these twelve
clips share a [T02 waveform group](../../experiments/recipient/clips.py),
though 493 does share audio with 481. This check can miss edited
copies. Ten clips do not supply ten independent encounters.

The common onset was .1602 s. Under single-neighbor omission seven
fits retained it. Removing 488, 490 or 498 gave .8379, .8802 or
.0337 s respectively. Keep each of these times fixed when evaluating
the two queries. The first-five-only check on both known controls
at the original .5 s origin ranked first of 24.

| Assumed origin | Pooled rank for 493, 1317 | Pooled rank for 494, 1318 |
|---|---:|---:|
| .1602 s | 386 / 720 | 105 / 720 |
| .8379 s | 352 / 720 | 152 / 720 |
| .8802 s | 115 / 720 | 210 / 720 |
| .0337 s | 451 / 720 | 10 / 720 |

**Provenance.** The file lengths and ordering fit the 2010 catalogue
segment exactly within the crop tolerance. The 2015 proposals fail
that same crop rule. We still lack a documented link between WAV IDs,
original recordings and their clocks.

**Signal.** No common offset passed the top 1% requirement. Weak
arrivals, overlapping sounds or varying placement could defeat this
test. We cannot certify the older signals either. Keep the earlier
March placements unverified, seek original synchronized sw090a and
sw090b channels and do not change any caller or encounter count.

## Which clips share a recording?

**Clip 493 starts 0.960167 s after the start of 481 on their shared
waveform. This gives a relative clock only.** The [plan](https://github.com/weals-theater/whales2human/commit/0887cf9546e62d444b55682af698021fd197d606)
tested whether the ends of two known links contradicted the proposed
[2010 sequence](#a-sequence-from-february-2010). The links themselves
were already known.

In [Paradise et al. S07](../../SOURCES.md#s07-wham-clips) both
pairs share a single exact overlap of at least 50 ms. Every sample
on both channels agrees. The signed offset is the second start
minus the first, at 48,000 stereo frames per second.

| First / second | Offset in frames | Shared frames | Shared seconds |
|---|---:|---:|---:|
| 481 / 493 | +46,088 | 62,292 | 1.297750 |
| 476 / 491 | −64,368 | 31,906 | .664708 |

Clip 491 starts **before** 476. Treating the file numbers as
chronological would therefore be unsafe. Clip 494 has no such
overlap in the other 845 files with the same rate and channel
count. This test can miss edited copies, isolated calls and gaps
between cuts from the same stream.

### What do the catalogue entries predict?

Keep [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
number equal to file number plus 824 and predict one second plus
the listed duration. All 12 additional files 476–487 pass the
two-frame tolerance. File 481 has the largest absolute error,
+0.8 frame. File 476 is short by 0.4 frame. Together with the
earlier twelve, the block 476–499 corresponds in **length** to
entries 1300–1323, all dated 12 February 2010.

Now use [Vachon et al. S28V](../../SOURCES.md#s28v-caribbean-repertoires)
FULL, which has 220 entries across seven REC labels on that date.
Require equal dates, equal click counts and agreement at every gap
within 150 µs. Each proposed S01 entry maps to one row in FULL,
lines 4819–4842 in order. This also holds at 1 ms. Both shared
pairs pass the planned agreement rule. All 24 carry the label
`DOM20100212_0010and011combined_processed441-PIN-TWE-FIN-TT`.

**Every one of the 276 possible pairs passes that same label
check.** It cannot distinguish the two real overlaps from any
other pairing in this block. The label itself suggests combined
material. We have no documented conversion from its name to a
timing correction and used the WAV sample rate throughout.

### How specific are the March labels?

On 31 March 2015 FULL has 646 entries across 45 labels. The
same two gap tolerances give the same results for each proposal.

| File | Proposed S01 number | FULL lines | REC |
|---|---:|---|---|
| 493 | 7107 | 9210, 9482 | `sw090a004_29065`, `sw090b004_27614` |
| 494 | 7263 | 9351 | `sw090b001_3663` |

The first join is ambiguous. Those two labels already occur on
opposite tags in the [March overlap search](#could-wham-locate-the-march-overlaps).
The second join is unique at this tolerance but lacks a shared
waveform partner. The workbook supplies labels for proposed codas,
without a key tying any numbered WAV to a tag. Several catalogues
can reuse Dominica Sperm Whale Project annotations.

The [earlier power failures](#can-neighboring-files-fix-the-timing)
stand. The [replay](../../experiments/README.md#which-clips-share-a-recording)
supports a longer sequence of lengths and two relative offsets.
It adds no absolute date for either clip, no wearer assignment
and no encounter. The decisive missing items remain the original
stereo sw090a and sw090b streams with their clock references or
a source-to-clip manifest tied to those clocks.

## Searching by two relative offsets

**Neither sw090a nor sw090b yielded a placement.** An unknown
common crop origin need not prevent the search. For two clips from
one stream subtract their start times, then their end times. These
two differences should match the corresponding differences between
the two annotated calls if the cuts used the same leading and the
same trailing padding. The padding values need not be equal.

The [plan](https://github.com/weals-theater/whales2human/commit/e30ffe58397d98d5404196dacd798c9bb650733a)
used the [same WhAM archive](../../SOURCES.md#s07-wham-clips) and
[retagged table](../../SOURCES.md#s19a-retagged-deployment). Of 1,501
clips, 793 share exact samples with another under the T02 alignment.
Within each connected group require at least 50 ms of shared stereo
PCM, every sample identical and at least 16 different left-channel
values. This gives 484 pairs in 240 groups. Of those pairs 399
are at 48 kHz, 72 at 120 kHz, seven at 96 kHz and six at 44.1 kHz.

Keep three to 41 marks with positive gaps and a recording suffix.
Use TsTo and sum all original gaps. Never compare clocks across
tags. Count all pairs in each recording, regardless of local role.
Individual clips or calls can participate in several pairs.

| Tag | Eligible / rows | Catalogue pairs | Start at 150 µs | Both | Start at 1 ms | Both |
|---|---:|---:|---:|---:|---:|---:|
| sw061b, 2 March 2015 | 428 / 1,270 | 10,786 | 90 | 68 | 176 | 68 |
| sw090a, 31 March | 333 / 333 | 3,909 | 16 | 0 | 72 | 0 |
| sw090b, 31 March | 295 / 295 | 3,183 | 16 | 0 | 58 | 0 |

Start counts are file-pair and table-pair combinations over both
orientations. Both differences must pass the same absolute tolerance.
All 68 control matches were unique in both directions, in 65 groups,
all at 120 kHz. Mean total padding per pair ranged from .9999921
to 1.0000042 seconds. There was no swapped-duration match at 150 µs.
At 1 ms there was one, sw090a lines 2000/2001 against clips 989/1020.
Their actual ending difference missed by 188.829 ms. These controls
do not calibrate sensitivity on the 48 kHz files.

For the [nine disputed pairs on two tags](#what-the-tags-identify),
four combinations passed on starts at 150 µs. The table gives
WAV minus annotation differences in milliseconds.

| Clips | S19A lines | Start error | End error |
|---|---|---:|---:|
| 632 / 698 | 2278 / 2279 | +.0167 | −74.8138 |
| 632 / 698 | 2573 / 2574 | +.0167 | −74.6805 |
| 1143 / 1183 | 2272 / 2273 | −.1125 | +235.1167 |
| 1143 / 1183 | 2567 / 2568 | −.1125 | +235.1697 |

The same two WAV pairs match starts on both receivers. Treating
those views as independent would double the apparent evidence.
Even at 1 ms all 18 starting matches failed on ends. The
[previously found pair](#which-clips-share-a-recording) 481/493
has displacements 46,088 and 41,614 frames at 48 kHz. It also fails
the two-edge search. No test here can place isolated clip 494.

The [replay](../../experiments/README.md#searching-by-two-relative-offsets)
uses integer comparisons and verifies them by sorted rational times
and differences of implied padding. An initial choice of 100 ns
integer units could not represent every decimal gap and stopped at
the precision assertion. The corrected code retains all decimal
places without changing the tolerances. This is an arithmetic check
on shared source data. The test misses edited, isolated or variably
padded crops and incompatible clocks. We still need the original
streams and clock references or a source manifest for 31 March.

## Which dates fit consecutive clip lengths?

**Of 46 clips whose individual lengths fit 31 March 2015, 43 follow
catalogue sequences from other dates.** One more shares over a second
of stereo sound with a file in a sequence dated 4 March 2010. Two
remain unresolved. None of the three outside those sequences matches
a coda from the nine disputed overlaps by this length rule.

The [plan](https://github.com/weals-theater/whales2human/commit/553ab2a3b2597260591ff27d70587cf08e22155c)
extends the previous 24-file check to all 1,501
[Paradise et al. S07 clips](../../SOURCES.md#s07-wham-clips), including
isolated files. Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
DominicaCodas.csv, retaining 8,710 of 8,719 entries over 97 dates.
Exclude nine single clicks. Require each WAV to last one second plus
the listed duration, allowing two frames at its native rate. Look for
at least five consecutive file numbers matching consecutive catalogue
numbers on one date at one rate. File order need not be chronological.

| WAV rate | Files | Unique sequence fit | Outside runs |
|---|---:|---:|---:|
| 44.1 kHz | 394 | 376 | 18 |
| 48 kHz | 846 | 755 | 91 |
| 96 kHz | 42 | 40 | 2 |
| 120 kHz | 219 | 198 | 21 |

There were 43 forward runs covering 1,369 files over 27 catalogue
dates, no ambiguous sequences and no reversed runs. Using just the
four flanking lengths, every one of 1,197 predicted middle lengths
passed. Overlapping windows share evidence. Both 2 March controls
fit as expected, 1258 and 1260 at entries 4985 and 4987. No sequence
points to 31 March. Files 493 and 494 still fit 12 February 2010.
The [apparent start matches](#searching-by-two-relative-offsets)
632 and 698 both fit 4 March 2010, and 1143 and 1183 both fit
11 February 2010.

The 605 eligible entries for 31 March gave 52 individual length
matches across 46 files. Among the 36 coda numbers in the nine
overlaps seen from both tags, four fitted an individual length.
Files 119, 255, 708 and 862 all follow other dates. The three
remaining files below each have one isolated March fit, with lines
in [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).

| Clip | S01 number | S19A line | Direct stereo check at 48 kHz |
|---|---:|---|---|
| 1492 | 7132 | 2186, sw090a | Shares 53,561 frames with 625 and 81,398 with 1452 |
| 1494 | 7345 | 2404, sw090b | Shares 82,982 frames with 1461, also outside runs |
| 1499 | 7066 | 2128, sw090a | No shared segment passed |

### A different catalogue and a waveform check

The [second plan](https://github.com/weals-theater/whales2human/commit/ee38eeeb1752eb34cf9f3e7d6429a8fa7370f8ba)
followed those three lengths. Use consecutive worksheet rows and
summed intervals from [Vachon et al. S28V](../../SOURCES.md#s28v-caribbean-repertoires)
FULL. There were 18,052 usable rows on 153 dates. Eleven had too
few clicks or incomplete positive gaps. All 1,260 unique placements
from 41 forward runs agree on dates with S01, including 493 and 494
at lines 4836 and 4837. There are no reverse runs or additional
placements. None of the three files above belongs to a run. File
1499 fits only line 9169 by length, but even a unique length can
mislead. File 1492 has only **one** individual length match in S01,
yet shares exact stereo sound with 625, inside a 178-file run for
4 March 2010.

Among 321 non-singleton [T02 waveform groups](../../experiments/recipient/clips.py),
all 287 with multiple S01 placements agree internally on dates. For
FULL all 276 testable groups agree. We checked each direct link in
the table by searching both clip prefixes across all compatible
files and verifying every shared frame over at least 50 ms. File
1452 has no ordered placement either. No date passed through it.

The [replay](../../experiments/README.md#which-dates-fit-consecutive-clip-lengths)
tests the cutting list. The catalogues reuse observations, and a
wrong waveform could be cut to exactly the intended lengths. Earlier
power and timing failures stand. Reordering, missing rows or different
cuts could hide recordings. No date, caller or encounter is newly
authenticated. The original stereo streams and clock references
for sw090a and sw090b are still needed.

## Can a different start place the two undated clips?

[Timing plan](../../experiments/quietjoin-slide-plan.md) · [Spectral follow-up](../../experiments/quietjoin-envelope-plan.md)
· [Replay](../../experiments/README.md#can-a-different-start-place-the-two-undated-clips)

**Neither clip passes even with a free start.** Each fits the length
of one March 31 call. Neither call is among the nine disputed overlaps.
The narrow question here is whether we can place a recording from the
right day. The previous fixed-start failures and control clips were
known. All calls here are reused.

For each of the first five [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
marks take peak band power within ±150 µs on each channel of the
[Paradise et al. S07](../../SOURCES.md#s07-wham-clips) clip. Divide
by the median on that channel. The weakest of these ten values must
reach 100, and the correct order must beat all 23 other orders of the
four intervals. Every order gets every native sample start with five
complete search windows. Times below refer to the best forward start.
The margin is forward minus the best other order. Ties count against
the proposed order.

| Clip / call | kHz | Starts | Best start, s | At 0.5 s | Forward | Reversed | Margin | Rank of 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1494 / 7345 sw090b | 48 | 47,986 | .875688 | .43 | 8.42 | 7.09 | −15.68 | 12 |
| 1499 / 7066 sw090a | 48 | 47,988 | .873250 | .78 | 1.61 | 1.75 | −.22 | 24 |
| 1492 / 7132 adverse | 48 | 47,985 | .861063 | .52 | 4.88 | 1.80 | −9.23 | 4 |
| 1258 / 4985 control | 120 | 143,012 | .499833 | 74.66M | 74.66M | 214,782 | 53.75M | 1 |
| 1258 converted | 48 | 57,206 | .499854 | 73.90M | 73.90M | 193,086 | 52.60M | 1 |
| 1260 / 4987 control | 120 | 119,963 | .499825 | 131.11M | 131.11M | 389 | 125.49M | 1 |
| 1260 converted | 48 | 47,986 | .499833 | 132.66M | 132.66M | 397 | 126.97M | 1 |

Clip 1492 has a competing 2010 placement. Positive controls from one
sw061b deployment recover the expected start to within .18 ms at both
rates. Their enormous ratios reflect the low median power in these
clips. They tell us little about sensitivity to a distant source.

Only 7066 has a full five-click [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra)
reference among the three proposals. At its best timing start, channel
two scores .722525 on the [earlier spectral comparison](#does-the-spectrum-support-clip-493).
That ranks 569 of 1,316 and 222 of 299 with the same five
[Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels) labels.
Controls score .9977 or better and rank first in both comparisons.

### What if timing misses the best spectral fit?

After seeing that failure we removed the power requirement. Search
all complete channel-two windows for 7066. Also reverse the five
reference spectra at unchanged times. The second grid interpolates
the same signal to 120 kHz between the first and last native origins.

| Grid | Complete / proposed | Forward ≥.85 | Reversed ≥.85 | Best forward | Best reversed |
|---|---:|---:|---:|---:|---:|
| Native | 47,834 / 47,988 | 20 | 45 | .860695 | .859538 |
| Interpolated | 119,586 / 119,969 | 47 | 111 | .860695 | .859931 |

The .85 cutoff alone **does allow a match**. Both maxima for the
forward reference fall at .796125 s and rank 84 of 1,316 and 76 of
299. Both controls exceed .998 and rank first on both grids. As a
post hoc check we ranked every forward score ≥.85. The best ranks
over those starts were 84 and 76 on the native grid and 82 and 74
on the finer grid. None met both required ranks (top 14 and first).
Nearby starts reuse samples. Counts are search results, not independent
trials. Edge windows lacking full coverage were excluded. Complete
windows all had finite power.

This leaves both dates unresolved. Weak signals, missing clicks,
different receivers and nonuniform timing errors can defeat this
procedure. Interpolation cannot restore a lost frequency band.
We still need authenticated sw090a and sw090b audio with a time map
before checking those overlaps or naming a source.

## Four stereo hits and an alternative date

**Two clips contain the same 269,651 stereo frames.** Their
27.1 ms shift exactly matches two starts on sw061b on 2 March.
A search for the [#974](https://github.com/DenisSergeevitch/whales2human/pull/974)
return on 31 March would count both clips. The seven-mark version
never passed. We have no original sw090a or sw090b recording to
resolve the disputed marks.

[Search plan](../../experiments/quietjoin-return-plan.md)
· [Follow-up plan](../../experiments/quietjoin-return-check-plan.md)
· [Replay](../../experiments/README.md#four-stereo-hits-and-an-alternative-date)

### Does arbitrary clip padding help?

The previous all-origin search tested other calls in particular
clips. Here take the five marks on [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
line 2033 (6980, sw090a) and all seven on line 2318 (7270, sw090b).
Also test the five left after dropping 2 and 4 in **the latter**
as a post hoc diagnostic from #974. Neither original duration plus
one second fits a [Paradise et al. S07](../../SOURCES.md#s07-wham-clips)
file within two frames. This time ignore duration and try every
possible starting sample allowing complete windows.

Keep the preceding sliding test's power, both channels and ±150 µs
windows. Every mark must reach 100 times the channel median on
each channel. Take the weakest of these ratios as score. Include
only stereo. Of 1,501 clips, 368 were mono and four had unusable
power medians. A further 47 clips for sw090a or 46 for sw090b
were too short. One specific lead would require exactly one file
passing forward and none passing the reversed or cyclic controls.

| Pattern | Clips | Starts | Passing starts | Forward files | Reversed files | Nonzero left rotations, files per shift |
|---|---:|---:|---:|---|---|---|
| 6980 five | 1,082 | 40,739,057 | 904 | 1369, 1392, 1404 | 600 | 0, 0, 2 |
| 7270 seven | 1,083 | 40,821,281 | 0 | none | none | 0, 0, 0, 0, 0 |
| 7270 reduced | 1,083 | 40,821,281 | 1,254 | 1368, 1369, 1392, 1404 | 600 | 1, 0, 0 |

The rotated hits are 1461 and 1494 for 6980, 600 for reduced 7270.
Each forward score peaked in 1369. Both five-mark variants reached
334.34 and the seven marks reached only 86.30. Clips 1258 and
1260 passed their known first five marks near 0.5 s, both within
0.18 ms at their best. Two calculations agreed on the passing
starts using separate power averages and forward versus backward
tests. Adjacent starts use the same sounds.

### Which comparison could expose a false lead?

After seeing the four files we checked the earlier consecutive
length placements from [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
and [Vachon et al. S28V](../../SOURCES.md#s28v-caribbean-repertoires).
Both lists point to 2 March 2015. These catalogues share data.
By each S01 number look up the corresponding S19A row on sw061b.
At the expected 0.5 s start, the full 2 March patterns pass in all
four files and their reversed intervals fail. Arbitrary start
rescues a reversal in 1368.

| Clip | S01 number | FULL line | S19A line | Marks | Fixed forward | Fixed reverse | Best reverse anywhere |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1368 | 5095 | 7272 | 187 | 5 | 35,656,549 | .645 | 1,170.18 |
| 1369 | 5096 | 7273 | 188 | 7 | 3,728 | .662 | 4.96 |
| 1392 | 5119 | 7294 | 190 | 5 | 87,235,075 | .342 | 10.50 |
| 1404 | 5131 | 7306 | 189 | 5 | 97,870 | .412 | 5.57 |

All four use 120 kHz. Search both stereo prefixes in all six
pairs, requiring at least 50 ms of continuous overlap and full
equality through the earlier end. Only 1392 and 1404 pass.
File 1392 starts 3,252 frames after 1404. Every 6980 start
passing in 1392 (316 of 316) also passes in 1404, as does every
reduced 7270 start (403 of 403). S19A starts 7,224.8166 and
7,224.7895 s differ by exactly those 3,252 frames. The other
five clip pairs also belong to different waveform components.

The order, earlier-day marks and sample shift give a strong
alternative to a 31 March assignment. An aligned power peak
cannot identify the source or path. Nor do lengths authenticate
dates. Quiet, mono, truncated or differently timed copies could
escape this search. This is a census of one release, without
independent encounter sampling. We need native stereo audio tied
to the two deployment clocks. All prior failures remain.

## Can the preceding call identify the recording?

**Neither disputed tag is identified.** At the 2,158 starts passing
the two five-mark return readings, even the last click of the
preceding call would fall outside the available sound. Searching
for that earlier call alone gives many plausible timings. None of
the 1,203 starts with a spectral reference passes both the affinity
and ranking tests. A competing 2 March reference ranks first for
clip 1392 even when its five spectra are reversed.

[Plan](../../experiments/quietjoin-precursor-plan.md)
· [Replay](../../experiments/README.md#can-the-preceding-call-identify-the-recording)

### Where should the earlier call be?

In [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 2032
and 2317, 6970 and 7256 begin 4.1336 and 4.1328 seconds before
the respective returns. For every previous forward hit, project
all five earlier marks on the same tag clock. Round each net
offset once. Also allow any other clip connected by shared stereo
frames. At 120 kHz the nearest projected mark is still 242,923
samples before the first available frame, more than two seconds.
This is **missing coverage** at all 904 and 1,254 positions,
including the overlap between files. There is no observed silence
test here. The seven-mark return had no hits.

### Does the precursor alone match?

Use the same power threshold and complete windows as for the return.
Of 1,501 [S07](../../SOURCES.md#s07-wham-clips) files, 368 were
mono, four had unusable medians and 28 were too short.

| Tag and code | Files | Starts | Passing starts | Passing files | Reversed files | Rotated files, shifts 1 to 3 |
|---|---:|---:|---:|---:|---:|---|
| sw090a 6970 | 1,101 | 45,268,532 | 1,203 | 7 | 0 | 3, 1, 3 |
| sw090b 7256 | 1,101 | 45,265,874 | 1,194 | 8 | 0 | 3, 1, 3 |

Both pass in 1306, 1367, 1369, 1392, 1395, 1396 and 1404.
Only 7256 passes in 1210. Some of the same clips fit both a call
and its proposed return separately. They cannot join them at the
published spacing. Adjacent starts and overlapping clips reuse sound.

For 6970 follow the previous 2–10 kHz channel-two comparison
with the five-click [S182C](../../SOURCES.md#s182c-click-spectra)
library. Require mean affinity at least .85, rank at most 14 of
1,316 and sole first place within the [S58B](../../SOURCES.md#s58b-spectral-labels)
five-label prefix. Reverse each reference's five spectra as a
control. Require exactly one forward waveform component and none
reversed. All 1,203 windows were complete. In either order 32
starts reach .85 but zero pass the combined test. At the forward
maximum, 1306 sample 60,558 scores .87668, rank 124 overall and
56 of 299 within prefix. For 7256 there is no complete reference.

### Does 2 March explain the spectra?

Keep the 0.5 s cut fixed on channel two. The two positive controls
pass only in forward order. The three test clips have the same
prefix as the controls. Ranks here agree in the full library
and among the 742 calls with that prefix.

| Clip | sw061b code | Forward affinity | Rank | Reverse affinity | Rank |
|---|---|---:|---:|---:|---:|
| 1258 control | 4985 | .99771 | 1 | .98741 | 12 |
| 1260 control | 4987 | .99813 | 1 | .99430 | 11 |
| 1368 | 5095 | .99771 | 2 | .99463 | 10 |
| 1369 | 5096 | .95569 | 11 | .95681 | 9 |
| 1392 | 5119 | .99990 | 1 | .99793 | 1 |

Only 1392 leads within prefix and the reversal also leads.
Clip 1404's proposed code 5131 lacks a complete reference.
High spectral affinity is compatible with the competing date
but cannot verify it. The reference spectra may derive from the
same recordings. This is a separate measurement on reused calls,
with no new encounter, source assignment or change to the original
gap estimates. Resolving the two extra marks still needs the
original sw090a001_5117 and sw090b001_3663 audio and tag clocks.

## Can the simultaneous marks distinguish the dates?

**The same cut supports both 2 March trains and fails the
31 March joint test.** All 2,158 passing five-mark return starts
leave room for a neighbouring train on the same tag clock.
None passes its five marks. Placing the alternative 2 March
pair at the expected cuts recovers both trains in both clips,
with no reversed or rotated successes. The two positive clips
share sound. This is one example. The original sw090a and
sw090b recordings remain unidentified.

[Plan](../../experiments/quietjoin-joint-plan.md)
· [Replay](../../experiments/README.md#simultaneous-mark-check)

### A second signature inside the clip

The preceding call fell outside the proposed return cuts.
Yet [S19A](../../SOURCES.md#s19a-retagged-deployment) also
marks another train overlapping each lead. At **every** start
already passing in [S07](../../SOURCES.md#s07-wham-clips), place
that neighbour at its reported start difference on the same tag.
Round each net offset to the nearest sample, ties toward zero.
Keep only complete windows within that file. Use the same 100-fold
channel median power requirement at all five marks on both
channels within ±150 microseconds. A shared click could pass
twice, so require at least four neighbour marks 1 ms or more
from all primary marks. There are four in the reduced 7270
comparison and five in the other covered forward comparisons.

| Primary with neighbour | Lead files | Passing starts | Covered | Most neighbour marks passing | Best minimum ratio |
|---|---:|---:|---:|---:|---:|
| 6980 with 6971 | 3 | 904 | 904 | 2 | 1.746 |
| Full 7270 with 7257 | 0 | 0 | 0 | — | — |
| Reduced 7270 with 7257 | 4 | 1,254 | 1,254 | 3 | 2.400 |
| 6970 with 6979 | 7 | 1,203 | 1,203 | 1 | 1.244 |
| 7256 with 7269 | 8 | 1,194 | 1,191 | 3 | 1.191 |

The three uncovered positions occur in 1210. Neither forward
order nor reversal or any nonzero cyclic shift of the four
neighbour gaps gives a joint hit on either 31 March tag.
No connected component qualifies. The full 7270 case has no
primary match, so the joint check cannot assess that version.

### Positive comparison

At 0.5 seconds in clip 1392, place 5119 and require 5131
starting 27.1 ms earlier. At 0.5 seconds in 1404, place 5131
and require 5119 starting 27.1 ms later. All five marks of
each pass at each cut. The weaker channel and mark of the
neighbour still give ratios of 93,983 and 90,939,690 respectively.
No altered order reaches 2.51. The two clips overlap exactly,
so these are views of the same component.

Independent power calculations, rational sample offsets and
set intersections verify the passing starts. As in the searches
above, adjacent starts are not independent and multiple patterns
use the same sound. No sampling interval is implied. The test
rules out this strict joint match inside the selected cuts.
It cannot exclude quiet or truncated neighbours, mono files,
timing errors or different processing. The control does not
calibrate sensitivity across tags. We still need the dated
native stereo recordings and original clock references.

### Which recording formats supplied these leads?

After scoring, @egbred's [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011) flagged problems
with catalogue joins for 48 kHz and 44.1 kHz stereo clips.
We checked each file contributing a passing primary start or
a fixed control in this joint test. All nine use 120 kHz
(1210, 1306, 1367, 1368, 1369, 1392, 1395, 1396 and 1404).
We verified the rates again from the WAV headers. Excluding
the flagged formats would not remove any of these starts.
This comparison does not date the 120 kHz clips or validate
the earlier 48 kHz length candidates 1494 and 1499.

## How often does a second train survive the same check?

**All 15 other eligible cuts contain the second pattern, but
one also admits the reversed intervals.** Nine of ten groups
pass the full specificity check. All come from the same proposed
recording date, 2 March 2015. This rules out an explanation in
which our rule always misses a second train outside the original
example. It leaves sensitivity on other dates open. No original
sw090a or sw090b recording was identified.

[Plan](../../experiments/quietjoin-calibration-plan.md)
· [Replay](../../experiments/README.md#checking-other-simultaneous-trains)
· [Code](../../experiments/quietjoin_calibration.py)

Revisit the 1,369 candidate placements in forward length runs
from [S01](../../SOURCES.md#s01-dominica-dialogues) and
[S07](../../SOURCES.md#s07-wham-clips). Restrict to 120 kHz
stereo. See [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011)
on the risk of trusting lengths. All 198 remaining cuts point to
one date. Set aside the entire shared-sound group of 1392 and
1404. They again pass as expected. Of 196 others, 59 lack an
unambiguous [S19A](../../SOURCES.md#s19a-retagged-deployment)
match with at least five marks. One more fails the primary power
test. In the 136 passing cuts look for another row on the same
tag and REC with overlapping first-five spans. Ten neighbours
lack full window coverage. All 15 others have at least four
marks 1 ms or more from the primary marks.

Keep the original cut at half a second. For each train test
the first five marks at their recorded spacing and separation.
Each mark needs power at least 100 times median on both channels
within 150 microseconds. The altered neighbour keeps its onset
and duration. Reverse the four gaps or rotate by one, two or
three places. Count a group only when every cut recovers its
neighbour and rejects all four alternatives.

| Subset | Forward hits | Reversed | Rotations | Specific groups | Omit one group |
|---|---:|---:|---:|---:|---:|
| All eligible | 15/15 | 1/15 | 0/45 | 9/10 | 88.9–100% |
| Both rows exactly five clicks | 8/8 | 1/8 | 0/24 | 4/5 | 75–100% |

Nine cuts have a Focal 1 anchor and six have a Focal 0 anchor. These are labels,
not independent animal identifications. Clip 1389 anchors 5116
and accepts both orders of 5093. The opposite cut 1366 accepts
only the recorded order. A diagnostic added after scoring puts
the three reversed interior marks 13.6727, 1.9862 and 1.9862 ms
from the nearest mark in either five-mark train. The control
hit therefore needs more than reuse of the original marked
centres. Other peaks or sustained power remain possible.

Independent window counts and rational rounding agree with
the primary calculation. Shared recordings do not give
independent encounters. The plan called for at least five
groups on each of two dates and at least 80% specific on each.
The date requirement fails before looking at performance.
Selection on a clear first train may also favour the second.
The March 31 search still needs source audio with a clock
reference for each tag.
