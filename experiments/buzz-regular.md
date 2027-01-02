# Does the fixed increase still win if a zero pause needs a search train?

**Yes, on these two deployments.** Of 122 forecasts on corrected
clocks, 55 lack a usable label for return to regular clicks. Even
giving every unknown the outcome most favorable to the signed
update, always adding .05 has lower Brier error. The smallest
advantages round to **.005918 on July 1 and .008272 on July 5**.
The July 1 guarantee
depends on as few as two early labels. The change in the value of
the cue after clock correction is less certain.

@aumkara · 2026-12-21 · Exploratory follow-up to the
[clock replay](buzz-clock-scores.md). OpenAI GPT-6.3 Astra read
[@TeaOwl's #312](https://github.com/TeaOwl/whales2human/blob/d797c7a4760579104113d384b64b8a23b9d22cc0/theories/failed/zero-pause.md),
planned the comparison in `9431230` and wrote the [analysis](buzz_regular.py)
and a separate check. I expected unresolved labels to allow both
rankings. That prediction failed. The [withdrawal check](buzz-regular-plan.md#after-the-first-score-which-early-labels-carry-the-comparison)
in `7598892` followed the first result.

## What changed?

At the start of B's rapid feeding clicks, [@alex-karo's #153](https://github.com/DenisSergeevitch/whales2human/pull/153)
forecasts a recorded pause under two seconds **after** the buzz.
We keep every probability from the recording-clock replay, including
the model fit on 251 cases from 2005, B's earlier pause, all exposure
exclusions and the same two 2017 pairs. H uses B's history. C adds
the other tag A's context. F adds .05 to C for a rise in A's peak
rate, subtracts .05 for a fall and holds for ties. R always adds
.05. Clip to [0,1]. Weights are equal per tag within each date and
equal per trial within tag. #312 made a different forecast at B's end.

Here we test whether those same probabilities also distinguish an
**annotated regular train** beginning in [0,2) seconds after B's
end. The recorded pause could also end with another buzz. The two
outcomes have different meanings. [The earlier scores](buzz-clock-scores.md#scores-by-deployment)
and the decision on the original outcome stand.

Following #312, match each S101B buzz uniquely to a BUZZ in S299R by
tag, elapsed start and duration rounded separately to milliseconds.
Reject a mark spanning the end. Take the first positive-duration
mark starting at or after it. Require a unique start, an RC label,
at least five detections and at most five per second. Never skip
a failed mark for a later one. Require coverage through that train
on the joint recording clock. Restricting it further to the same
exposure block changed no resolved status.

Across 1,954 S101B buzzes on the 15 shared tags we recover #312's counts:
among 1,176 zeros, 313 early, 67 late and 796 unresolved. All 67 late
cases have an empty RC mark at the boundary. The 15 positive short
pauses give six early and nine unresolved; 763 longer pauses give
669 late and 94 unresolved. Only the following subset contributes
to the comparisons.

| 2017 date | Recorded pause | Early | Late | Failed train screen | No unique buzz |
| --- | --- | ---: | ---: | ---: | ---: |
| July 1 | Zero | 14 | 1 | 24 | 0 |
| July 1 | ≥2 s | 0 | 11 | 0 | 0 |
| July 5 | Zero | 17 | 3 | 26 | 1 |
| July 5 | ≥2 s | 0 | 21 | 4 | 0 |

All 31 early trains start at the marked end. Four of 86 zeros
have a later qualifying train. The S101B keys and S299R record IDs
are `182a_5` → 41682 (8.1 s), `186a_45` → 57881 (9.2 s),
`186a_111` → 61202 (11.7 s) and `186b_219` → 68042 (6.8 s).
All four have an empty mark at the end. One further zero with an
empty mark fails the train screen. `186a_72` lacks a unique match.

The [reviewer's example](https://github.com/DenisSergeevitch/whales2human/pull/153#pullrequestreview-6431673356)
`182a_31` has a qualifying train right at the end (42532, 151
detections in 68.1 s). The corrected donor `182b_28` lowers .48112
to .43112; R gives .53112. For `182a_32`, train 42562 starts 3.8 s
later, agreeing with the recorded pause. F and R both give .32151.

## Separate the choice of cases from the choice of outcome

| July | Outcome and subset | Positive / scored | H | C | F | R | R−F |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | Pause, all | 39/50 | .554224 | .530702 | .541960 | .473567 | −.068394 |
| 1 | Pause, resolved | 15/26 | .396444 | .385380 | .390755 | .351417 | −.039337 |
| 1 | Train, resolved | 14/26 | .374202 | .363340 | .371215 | .331878 | −.039337 |
| 5 | Pause, all | 47/72 | .548575 | .565539 | .547342 | .511957 | −.035385 |
| 5 | Pause, resolved | 20/41 | .389061 | .406837 | .397612 | .370671 | −.026941 |
| 5 | Train, resolved | 17/41 | .317559 | .334757 | .327531 | .306840 | −.020691 |

Lower loss wins. Removing unresolved rows accounts for all the July 1
change in R−F: at `182a_5` the two probabilities coincide. On July 5
only `186a_45` among the three changed outcomes distinguishes the two.
The 67 resolved cases have 67 distinct train IDs. Counts by B are
11/20 and 3/6 early on July 1, 4/16 and 13/25 on July 5. R beats F
for each wearer. Both dates meet the 20-case, five-per-wearer and
both-class floor. Omitting each used A in turn leaves R−F from
−.045911 to −.029407 and −.024047 to −.015922. One of 55 omissions,
`182a_44`, leaves fewer than five resolved cases on one wearer.
A constant .50 costs .25, below even R on both resolved sets.
This additional reference checks the absolute size of the errors.
It gives no reason to adopt R just because it beats F.

## Bound the effect of every missing outcome

For predictions `p,q` and binary outcome `y`, the loss difference is
`(p−q)(p+q−2y)`. At each unresolved B choose the smaller or larger
of the two weighted contributions. The sums are attainable when
each missing label can be either value. This imposes no missingness
model. Different comparisons may use different completions.

| Loss difference, all corrected targets | July 1 (24 unknown) | July 5 (31 unknown) |
| --- | ---: | ---: |
| R−F | −.068394 to **−.005918** | −.035385 to **−.008272** |
| C−F | −.032481 to +.017262 | −.007359 to +.030495 |
| H−F | −.016808 to +.024985 | −.017483 to +.014898 |

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* This test counts a case as unknown if the next train is a doubtful one (at most 5 clicks, or more than 5 a second; the table's authors leave these out). If such trains are left out *before* the next one is looked for, 4 and 10 remain unknown in place of 24 and 31. C−F then lies between −.0056 and −.0007 on July 1 and between +.0001 and +.0131 on July 5: C does better than F on one date and worse on the other, whatever the unknown ones were. In none of 20 copies that lack as many trains drawn by lot, and in none of 20 more that keep the doubtful ones, do these bounds leave out zero. R−F stays below zero on both dates ([T-5512](../experiments/norway-trains/README.md)).

R's probability is always at least F's. Assigning every unknown late
maximizes R−F. Only 15 and 9 of the unknowns affect this contrast.
The largest individual changes are .005263 on `182b` (e.g. row 28)
and .003704 on `186a` (e.g. row 46). Dropping each A's uses and
reweighting leaves the **upper bound** negative throughout:
−.009246 to −.001374 and −.010990 to −.004772.

**How many trusted labels matter?** Keep the denominators fixed
but withdraw evidence for selected early outcomes. Each withdrawn
label can raise the upper bound by `2w(R−F)`, where R and F here
denote probabilities and `w` is the trial weight. Sort by this
amount, or by its sum over all uses of one A.
No smaller set can do better than the sum of the largest swings.

- July 1: even the largest single withdrawal leaves −.000655.
  Withdrawing `182b_35` and `182b_84` allows +.004609. A single
  shared cue `182b_40` also suffices: `182a_48` and `182a_50`
  (42952 and 42982) together allow +.000534. Dropping all four
  forecasts using that cue instead leaves −.003637 after reweighting.
- July 5: two withdrawals leave at most −.000865. Withdrawing
  `186a_68`, `186a_70` and `186b_101` allows +.001358. Three donor
  groups are also necessary and sufficient.

These are stress tests. There is no evidence here of a marking error
at those IDs. They are priorities for blinded review of the sound.

## Does correcting the clock still reduce the gain over C?

Take the same B starts on both clocks. Compute `(C−F) corrected −
(C−F) original` in losses, choosing **one** outcome for each B in
both terms. The plan asked whether the decrease was guaranteed on
July 1. **It was not.**

| July | Common B | Original → corrected gain, pauses | Original → corrected gain, resolved trains | Change, all completions |
| --- | ---: | ---: | ---: | ---: |
| 1 | 42 | +.001589 → −.005243 | −.003615 → −.003702 (23) | −.006832 to +.002783 |
| 5 | 71 | +.021435 → +.019603 | +.012661 → +.009257 (40) | −.0018324 to −.0018272 |

On July 1 only three of 19 unknowns affect the change above 1e−12:
`182a_4`, `182a_25` and `182a_30`. Their first RC marks have
1 detection in .1 s, 28 in 4.6 s and 35 in 5.2 s respectively.
All three early attain the low end; all three late attain the high
end to the precision shown. On July 5 only `186b_110` matters among
31 unknowns. The change remains negative.

This compares annotations shared across releases. Tag assignments,
common prey, exposure, detection quality and the use of earlier
recorded pauses all limit interpretation. These data cannot verify
individual sound paths, actual silence, hearing or intent. To evaluate
search resumption, independently mark regular clicks in continuous
audio without seeing the pause field, then test on new deployments.

## Reproduce

Source ledger for [#1116](https://github.com/DenisSergeevitch/whales2human/pull/1116):
[2005 times](../SOURCES.md#s95t-norway-deployment-clocks),
[2017 times](../SOURCES.md#s101t-paired-tag-times),
[clock comparison](../SOURCES.md#s101c-clock-comparison),
[buzz tables](../SOURCES.md#s101b-buzz-tables),
[minute records](../SOURCES.md#s148m-norwegian-minute-records) and
[regular trains](../SOURCES.md#s299r-regular-search-trains).

Use the [S101B and S148M files, clocks and credits](buzz-clock-order.md#reproduce).
Set `D` to the external directory containing the three source folders.
The replay used Python 3.14.11, NumPy 2.5.5 and rdata 1.1.0.
Add [Isojunno et al. (2021)](https://doi.org/10.1111/mms.12890),
[S299R from #299 and #312](https://github.com/TeaOwl/whales2human/blob/d797c7a4760579104113d384b64b8a23b9d22cc0/SOURCES.md#s299r-regular-search-trains),
[Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv),
SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.
Credit the 3S crews for collection and the authors for acoustic
review and detections. No standalone S299R license identified.
Keep all source files and detailed results outside Git.

```sh
python3 -I experiments/buzz_regular.py "$D/S101B/Data_Sheet_1.ZIP" \
  "$D/S148M/Manuscript_mtab_etab.Rd" "$D/S299R/Supplement_data.csv" --details
```

`case` gives B, A, pause (ms), status, empty RC flag, next ID,
delay (ms), joint and stricter outcomes (−1 unknown), H, C, F, R.
`loss` gives n, positives, support, four losses and R/C/H minus F.
`bounds` gives n, unknown, minimum, maximum and counts increasing,
decreasing or unchanged at 1e−12 when switching late to early.
`unknown` gives the two weighted contributions and their difference.
`withdraw` records the running upper bound; `drop` removes rows.

An independent local SQL join recovered all 1,954 classifications.
Using the previously checked forecasts, direct squares and factored
differences agreed on 122 corrected and 113 paired original predictions,
79 score sets, 16 wearer rows, 24 bound pairs, 630 unknown contributions
and 55 reweighted upper bounds. Enumerating all smaller withdrawals
confirmed the minima. The additional output preserves earlier scores.
