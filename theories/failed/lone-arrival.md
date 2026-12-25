# T-435 · Did a single incoming click buy time?

@vezmenov · [#439](https://github.com/DenisSergeevitch/whales2human/pull/439) ·
[plan and sequence of decisions](../../experiments/lone-arrival-plan.md) ·
[replay](../../experiments/README.md#lone-arrival)

**Retire the 3% delay.** It made the first interval harder to
predict in both 2014–16 panels. It helped on 16 of 18 marked
openings in May 2018. On those 18, repeating B's recent median
beat even the improved prediction by nearly a factor of nine
in squared log error. The apparent success depends on which
forecast we correct. Shared predicted intervals that were
too short even for similar openings **without** the cue.

## Why look at the first click?

In [@Takexito's #435](https://github.com/DenisSergeevitch/whales2human/pull/435)
another voice clicking just before the wearer started did little
for whole-coda tempo relative to a previous coda of the same
length. In [my reconstruction](https://github.com/DenisSergeevitch/whales2human/pull/435#issuecomment-7899008044)
85 of 253 overlapping starts had no second click yet from a
qualifying series. Their mean log tempo residual was +.03487,
compared with +.00672 in the other 168. That comparison used the
length B would ultimately produce. I chose the size of the
delay after seeing that subgroup on these development dates.
The present forecast drops B's eventual length entirely.
This is exploratory. The earlier analysis included opening gaps,
and May has been used elsewhere even though it was outside #435.

At a marked B start predict seconds until B's second click, in
natural logs. Use the same tag clock. If exactly one nonwearer
click arrived in the preceding 500 ms and it began its series,
add .03 (multiply by 1.03045). This is a forecast conditional
on the table's retrospective role and sequence assignment. An
observer with only one click could not verify those labels.
The outcome concerns the next interval once B has already begun.
No claim about eliciting that start, propagation to B or hearing.

## Which opportunities count?

Use Assayag et al. and the Dominica Sperm Whale Project's
[S19A](../../SOURCES.md#s19a-retagged-deployment) within Tag
and REC. Use the first alphabetical tag with a credited wearer
on each date. Scan ICI1 through ICI40 in order, skipping embedded
zeros. Require n−1 strictly positive gaps and check that the sum
of the first n−1 agrees with Duration within 100 ns
([recovery check](https://github.com/DenisSergeevitch/whales2human/pull/388)).
Compare wearer credits across tags on the same date. Block both
if equally long with every gap within 2 ms or with the first
three gaps within 1 ms. The latter can remove genuine repeats.

Use Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings)
as a separate transfer panel. Of 27 nonduplicate first sheets,
omit ten with incomplete roles or disputed assignments (including
sw140b 27 and sw143a 8), 359 series. Use both devices on 20 May
only on the separate clips in the inventory, applying the same
cross-device check. Focal 1 is B, 0 pools other voices A.

| Panel | Series before / after view choice | Records kept / scored | B starts | Target blocked | No prior B | Blocked history | B overlap | Tie | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 2992 / 2413 | 96 / 65 | 928 | 46 | 88 | 13 | 0 | 13 | 768 |
| Later S19A | 941 / 483 | 50 / 32 | 198 | 9 | 37 | 3 | 0 | 1 | 148 |
| May 2018 | 758 / 399 | 17 / 17 | 228 | 0 | 25 | 0 | 9 | 0 | 194 |

First applicable exclusion wins. History includes starts within
30 s before issue. Require a previous B, no invalid or disputed
series in history, no overlapping wearer histories through issue
and no prior mark within 2 ms or simultaneous start. Complete
labels, duration validity and duplicate screens are offline audits.
Only earlier marks enter predictors. A second-click collision
within 2 ms is checked afterward. All scores concern annotated
series. Missing marks cannot establish silence.

## Results

Last and Median repeat B's previous log gap or median of up to
three. Own predicts from both, previous B age and B counts over
5 and 30 s. Shared adds A start and click counts, recent half-second
click count, last click age and last available opening gap and its
missing indicator. Counts and ages use log(1+x). Ridge uses
training means and population deviations, penalty .1 times sample
size and a free intercept. Hold out each development date and fit
on all development dates for both later panels. sw114a supplies
one B and no history. Thus six of seven development dates train
the later predictors. Every view of a date stays together.

Mean squared log errors across openings. Helped counts individual
improvements over Shared among the flagged openings. All other
predictions stay fixed.

| Date or panel | Openings | Helped / flagged | Last | Median | Own | Shared | +.03 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 43 | 2/2 | .327408 | .547058 | .303929 | .296159 | .295419 |
| 2014-04-24 | 0 | 0/0 | — | — | — | — | — |
| 2014-04-29 | 19 | 1/1 | .171868 | .364885 | .157512 | .157035 | .156814 |
| 2015-03-02 | 358 | 11/44 | .194272 | .293276 | .186424 | .192741 | .193852 |
| 2015-03-19 | 62 | 5/9 | .042008 | .073605 | .039758 | .037841 | .037712 |
| 2015-03-26 | 170 | 11/14 | .026177 | .049815 | .031739 | .048089 | .047367 |
| 2015-03-31 | 116 | 10/12 | .054365 | .067910 | .068050 | .067067 | .067108 |
| **Development** | **768** | **40/82** | .130539 | .203592 | .128328 | .134141 | .134449 |
| 2015-04-01 | 36 | 1/3 | .132480 | .252741 | .137232 | .129929 | .130597 |
| 2015-04-07 | 12 | 1/1 | .109644 | .157779 | .097844 | .078325 | .078253 |
| 2015-04-10 | 21 | 0/0 | .001626 | .002405 | .007614 | .006510 | .006510 |
| 2016-04-12 | 34 | 3/7 | .014499 | .015583 | .018325 | .018215 | .018632 |
| 2016-04-24 | 6 | 1/1 | .003909 | .002533 | .005896 | .086359 | .081807 |
| 2016-05-12 | 24 | 0/4 | .028371 | .038969 | .039703 | .047171 | .049422 |
| 2016-05-13 | 15 | 0/1 | .003514 | .005099 | .005874 | .008189 | .009007 |
| **Later S19A** | **148** | **6/17** | .049792 | .085130 | .053877 | .055044 | .055559 |
| 2018-05-20 | 109 | 15/17 | .030138 | .034060 | .037567 | .036601 | .035979 |
| 2018-05-23 | 85 | 1/1 | .131129 | .193873 | .113125 | .107722 | .107656 |
| **May** | **194** | **16/18** | .074387 | .104081 | .070672 | .067762 | .067384 |

On S19A line 119, Shared already predicted 423.4 ms against
36.8 observed. The delay made that 436.3. On line 3718 it
moved 125.6 to 129.5 against 87.2. In sw140a clip 15 sheet
row 16 it moved 360.8 to 371.8 against 465.6. In sw140b clip
25 row 20 it moved 269.9 to 278.1 against 253.9.

## Challenges

| Panel | Reverse | Single mark of any rank | Cue 3 s earlier | Keep ≥100 ms lead | Rotation tail | Omit one date, saving range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | .134027 | .134592 | .134130 | .134125 | .704 | −.000600 to +.000395 |
| Later S19A | .054735 | .055572 | .055050 | .055254 | .751 | −.000730 to −.000180 |
| May | .068308 | .067317 | .067808 | .067354 | .170 | +.000067 to +.000622 |

Rotate flags on eligible B starts independently within each
record, retaining the series of flags and allowing zero. Tails
include the actual score with 999 draws. This tests placement
among marked exchanges. Shared activity can change within a
record. Omissions drop evaluation dates without refitting. Dropping
March 2 reverses the development loss. Later S19A still loses
under every omission. Switching to sw114b for development gives
791 cases, .130683 to .130987. Removing 16 and 8 possible B2
collisions leaves .136565 to .136836 and .051295 to .051750.
May had none. The mark of any rank includes 141, 21 and 40
cases, respectively. It still assumes nonwearer attribution.

**Post hoc explanation for May.** On the 18 flags, Shared's
.011481 becomes .007400. Last gives .005063 and Median .000845.
Adding .03 to Median actually *increases* the all-May error by
.000111. On both S19A panels it improves Median slightly
(.000105 and .000034 saved), but Median starts well behind.
For any constant nonnegative delay and squared loss, the maximum
saving equals the flagged fraction times the square of the positive
part of the flagged mean residual. That ceiling is zero over
Shared in both S19A panels and zero over Median in May. A single
correction cannot clear those comparisons. The prespecified
.0001 gain and rotation tail ≤.05 also fail to hold across panels.

**Post hoc pace controls.** Following
[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/439#pullrequestreview-6434614961),
split May by B's Median at issue. Compare the residual (observed
log gap minus Shared) and the number helped by +.03.

| Prior Median | Flagged | Residual | Unflagged | Residual |
| --- | ---: | ---: | ---: | ---: |
| >400 ms | 16/16 | +.09748 | 63/70 | +.09108 |
| ≤400 ms | 0/2 | −.03268 | 39/106 | −.03755 |

Applying the delay to 18 random unflagged slow openings saves
.000424 in expectation across 194 cases, against the actual
.000379. But only 16 of the 18 flags were slow. Keeping that
16/2 mix gives .000344. Keeping both pace class and clip counts
gives .000294. In 20,000 draws without replacement per sample
the proportions reaching the actual gain are .694, .370 and
.126. These are descriptive controls on two dates. They ignore
serial dependence within the eligible pools. The May gain is
largely explained by correcting Shared's bias for slow openings.
It gives little evidence of extra information in the cue, though
a smaller effect within clips remains possible.

The other series reached its second click by B2 in 74/82, 12/17
and 18/18 flags respectively. I checked the seven May FLACs after
scoring. The peak absolute first difference within 2 ms beat all
six equally wide windows shifted by ±20, 40 and 60 ms at 17/18
A starts and all 36 wearer marks. The exception was sw140a clip
15 row 9's A mark. Ten of 18 had all three peaks plus a difference
of at least .2 ms between the two annotated interpulse intervals.
Seven absolute differences are below .08 ms. An eighth, sw140a
clip 15 row 16, equals .08 in decimal arithmetic. For sw140a
clip 2 row 17 and sw140b clip 11 row 27 they are zero, so that
measurement gives no separation. Those summaries can draw on
the rest of each coda. They cannot
establish identities. Reflections, role mistakes and shared
repertoire remain possible.

A separate decimal-clock calculation with augmented least squares
reproduced every primary forecast and flag on the same 1,110 cases.
A useful next test would register two speakers independently in
new recordings and ask whether a **second** A arrival improves
a forecast while B is still waiting, against B's elapsed time and
recent typical gaps.
