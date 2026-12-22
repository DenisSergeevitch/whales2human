# Does ship noise favour a repeat of the last coda?

[T02](shared-rhythm.md) · [#1084](https://github.com/DenisSergeevitch/whales2human/pull/1084) · @rtalyutin with OpenAI Codex · 2026-12-22

**Inconclusive.** Pooling seven dates makes repeats look more common in
ship-labelled stretches (118/160 versus 295/442). Almost the same
advantage holds for the coda **two** steps back. Even the date-balanced
advantage of the last over the earlier coda grows when we move the noise
labels to the wrong trial. The separate date goes the other way.

[Earlier work](../failed/slower-restatement.md) tested slower returns
after a short interjection. Here we allow any duration, compare two
forecasts for the same return, and test whether the actual intervening
rhythm adds information. All encounters have been studied before.

## One return, two baselines

At the first recorded click of C, predict its rhythm from the same
annotated role's last coda A, or the one before that, P. Require the
same click count and every corresponding gap, divided by the coda's
duration, to agree within a factor of 1.15. Each return scores +1 for
A alone, −1 for P alone, zero for both or neither. C's count is an
outcome. This conditions on a recorded return after a pause of 0.1–10 s.
It cannot estimate the probability of a return.

We stratified by A's URN flag from [Diamant et al.](../../SOURCES.md#s82r-recording-identifiers).
Their [method](https://doi.org/10.1016/j.ecoinf.2026.103881) uses audio
before and after the coda to detect vessel noise. A positive flag
does not measure masking at a particular click, and 0 means no detection.
The label can include later audio, so neither forecast uses it as input.
We use relative times on one recorder, never absolute time across tags.

| Day | URN 1, N / A hits / P hits | URN 0, N / A hits / P hits | Score difference, points |
| --- | ---: | ---: | ---: |
| 2014-04-16 | 16 / 10 / 10 | — | — |
| 2014-04-24 | 16 / 10 / 12 | — | — |
| 2014-04-29 | 13 / 10 / 9 | 3 / 3 / 3 | +7.69 |
| 2015-03-02 | 73 / 58 / 51 | 219 / 122 / 97 | −1.83 |
| 2015-03-19 | 8 / 4 / 3 | 39 / 18 / 16 | +7.37 |
| 2015-03-26 | 15 / 9 / 6 | 113 / 92 / 85 | +13.81 |
| 2015-03-31 | 19 / 17 / 15 | 68 / 60 / 57 | +6.11 |
| Separate 2016-04-12 | 8 / 6 / 5 | 11 / 10 / 7 | −14.77 |

Across all seven development days the raw change in A matches was
+7.01 points, versus +7.88 for P. The difference was −0.87 points.
Pooling only the five days with both labels gives +2.57. The
[planned](../../experiments/noise-repeats-plan.md) equal-date contrast
on those days was **+6.63** (128 versus 442). A matches actually fell
from 74.30% to 71.17% while P matches fell further, from 68.87% to 59.11%.
These are different weightings of unevenly sampled days.

The core bar of +5 points, four mixed dates and 30 per arm was met.
Leave out any one date and the effect stays positive (+4.84 to +8.75).
Two of 32 whole-date sign flips reached the observed contrast or higher.
This is a descriptive symmetry check with five dates. Adjacent triples
share calls and exposure is clustered.

| Planned check | Mixed dates | Positive dates | Points |
| --- | ---: | ---: | ---: |
| No shared focal rows, 250 triples total | 5 | 1 | +0.91 |
| Similar onset spacings | 5 | 3 | +3.88 |
| Only tags with release flags | 4 | 3 | +6.76 |
| Contrast within 7 mixed groups, then average by date | 3 | 2 | +7.08 |
| Rotate A's noise label forward one trial within date | 5 | 4 | +11.04 |
| Separate date, 19 triples | 1 | 0 | −14.77 |

The disjoint comparison missed the two-positive-day requirement.
The rotation moved only 28/602 labels, yet beat the observed score.
It tests timing specificity weakly because labels persist. The separate
date also missed. No claim about how shipping changes communication follows.

## Did another start in the gap matter?

For each noise class we compared the score with and without a nonfocal
start between A's last click and C. The difference between these two
contrasts was **+20.54 points** across the four complete dates. This
compares a change from +6.92 to +27.53 points for URN 1 with a change
from +6.99 to +7.05 for URN 0. These are signed scores.
Requiring 100 ms inside each boundary gave +16.69. Missing marks do
not establish silence. A start in the gap can continue through C.

| 2015 date | URN 0 without / with | URN 1 without / with | Interaction, points |
| --- | ---: | ---: | ---: |
| Mar 2 | 100 / 119 | 33 / 40 | +3.83 |
| Mar 19 | 22 / 17 | 1 / 7 | +23.38 |
| Mar 26 | 87 / 26 | 13 / 2 | +37.67 |
| Mar 31 | 51 / 17 | 16 / 3 | +17.28 |

[After seeing the scores](../../experiments/noise-repeats-challenges.md)
we separated A (+15.50) and P (−5.04). Pooling the same dates gave
+4.70. Removing any one focal row left +8.02 to +33.04 where all dates
survived (759/762 deletions). Removing one group left +11.12 to +33.88
(69/71). Rows 6238–6240 support a whole cell on 19 March.

The timing test is more damaging. On 2, 26 and 31 March the original
+19.59 fell to +1.43 without reused focal rows. Marking the **previous**
pause instead gave +35.59. Rotating other-start flags forward within
groups gave +38.86. These checks differ on only 41/602 flags. Rotating
backwards gave +16.03 against +14.83 on its three common dates. Rotating
noise labels gave +8.29 on the original four dates (−10.59 including
a newly eligible day). The five groups with four cells gave −16.26
after averaging within dates first. One six-trial group scored −200.
The separate date gave +30, mostly from fewer P matches (A +6.67,
P −23.33). The data do not isolate the last pause.

## Whose rhythm matched the return?

We [specified this follow-up](../../experiments/noise-repeats-shape-plan.md)
after seeing the start analysis and before comparing B's rhythm with C.
[Count copying](https://github.com/DenisSergeevitch/whales2human/pull/422)
and [opening tempo](https://github.com/DenisSergeevitch/whales2human/pull/355)
are different targets. Here A and the intervening nonfocal coda B must
have **equal counts and different normalized shapes**. Forecast C using
each complete shape. A coincidental match to both is possible under
the tolerance. No restriction is placed on C having the same count.

Of 602 triples, 357 lacked a start in the gap, 39 had several, 5 failed
left clearance and 140 failed right clearance (100 ms each). One B failed
its interval screen, 24 had different counts and 16 already matched A.
All **20** remaining A,B pairs had five clicks each. The minimum was
30 on at least four dates. The separate 19 yielded zero (11 absent,
6 failing right clearance, one count mismatch and one similar shape).

| Development subset | N | Only A | Only B | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| All eligible | 20 | 11 | 2 | 3 | 4 |
| Clearance ≥200 ms | 15 | 8 | 1 | 2 | 4 |
| Disjoint subset | 7 | 5 | 1 | 1 | 0 |
| URN 1 | 8 | 4 | 0 | 2 | 2 |
| URN 0 | 12 | 7 | 2 | 1 | 2 |

B minus A averaged −70.83 points across six dates (−45 pooled).
In chronological order the six differences were −100, −100, −25, 0,
−100 and −100 points. Three dates supplied one case each. Omitting one date gave −85 to −65.
**Insufficient coverage.** Both B-only wins were on 2 March 2015,
worksheet A/B/C lines 5263/5331/5264 and 5850/5864/5851.
Compare A alone at 8350/8362/8351, both at 5126/5144/5127 and neither
at 5127/5145/5128.

One clue merits a new test. On 17 eligible comparisons, B matched C
5 times against 1 for another B rotated within date and count
(+25 points averaged across 2, 19 and 26 March). Rotation can change
whether A and the substituted B disagree. After scoring, we therefore
tried every alternative B in the 20 cases from the same date and count
that still disagreed with the target A. Summing the per-target mean
matches gave 0.775 expected matches versus 5 observed on 16 targets.
Restricting to the same group left 10 targets (5 vs 0.5). All five
hits had only one eligible local alternative each. These are descriptive
decoys, not exchangeable random assignments.

We also compared B to the earlier P. Of 20, B matched C alone four
times, P alone zero, both once and neither 15 times. **All four**
differences come from 2 March (C lines 5127, 5264, 5269, 5851).
Take that date away and the directional contrast disappears. Unequal
time gaps and local persistence could explain it. Neither this lead
nor the sparse rotated comparison establishes a response.

## Audit and next test

[Reproduce the analysis](../../experiments/README.md#noise-and-immediate-repeats)
from the [S82R workbook](../../SOURCES.md#s82r-recording-identifiers).
The [plan](../../experiments/noise-repeats-plan.md) lists all dates,
tags and rules. No other S01 dates were scored. Only one tag per day was scored.
We screened for disputed focal assignments on other tags. The development sample has 830
distinct focal rows in 79 Tag/REC/Bout groups. The separate date has
33 in six groups. Of 759 candidate development windows we rejected
19 for invalid intervals in P or A, 31 for disputed focal credit, 20 near a suspected
release and 78 for spacing. C's interval check rejected another 2/162
URN 1 and 7/449 URN 0 windows. Of 25 separate windows we lost
two for prior gaps, three for spacing and one of nine URN 1 targets.

These are annotation roles. The duplicate screen compares other focal
tags on the same day. It cannot resolve echoes, changing callers or
propagation delays. Release guards are missing on sw090a and sw103a.
Depth, movement, actual audibility and missed calls remain uncontrolled.

On new encounters, test the fixed equal-count disagreements on
independently localized pairs. Compare B against the focal animal's
own A and a different B from the same bout that still disagrees with A.
Require at least 30 such opportunities across four dates, matched depth
and pause duration, and a noise measurement ending before B. Preserve
the +5 point and leave-one-date-out criteria. Report the earlier P check
by date before claiming direction. No new sample has been scored.
