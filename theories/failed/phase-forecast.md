# T02 · Does rounding to a quarter cycle help time the next start?

**Rounding the midpoint forecast to quarter periods increased error in
all three samples.** Randomly shifting the grid produced errors of
similar size. This test concerns a forecasting rule. It does not test
whether the animals' starts are phase-locked. The broader question of
[shared rhythm](../current/shared-rhythm.md) remains open.

[Plan and prior exposure](../../experiments/phase-forecast-plan.md) ·
[Replay](../../experiments/README.md#t02-quarter-cycles) ·
[Return clock](../current/return-clock.md) ·
[Changes of lead](sustained-lead.md)

## What is known at the forecast time?

Use five alternating starts X0 Y0 X1 Y1 X2. X is one local non-wearer
role and Y the wearer. At X2, predict the delay to Y2 **conditional on
Y being the next eligible mark**. Require Y1 to have finished. X2 could
still be sounding when Y2 starts. All times are arrivals at one recorder.
Roles and quality screens are retrospective. The forecast uses only
start times available through X2. It does not predict who calls next.

Let P be Y1 minus Y0 and Q be X2 minus X1. Predict a start at Y1 plus
(P + Q)/2, floored at X2. Round the remaining delay to the nearest
multiple of Q/4, including zero, ties up. Compare on identical windows
against the continuous prediction and Y1 plus P with the same floor.
Repeating the previous lag Y1 minus X1 is an additional benchmark.

| Sample | Files / dates | Windows | Own period | Previous lag | Continuous | Rounded | Rounded minus continuous, dropping any one date |
|---|---:|---:|---:|---:|---:|---:|---:|
| S19A development | 15 / 6 | 54 | 437 | 462 | 374 | 513 | +76 to +170 |
| S19A later | 6 / 4 | 13 | 638 | 615 | 271 | 373 | +35 to +170 |
| S04 May | 10 / 2 | 23 | 486 | 373 | 422 | 503 | +13 to +149 |

Errors in ms, averaged within date then equally across dates. The
ranges show date sensitivity. They are not confidence intervals.
Removing the busiest date gives 357 → 513, 315 → 350 and 362 → 374 ms.
In May the previous lag also beats the continuous forecast. Common
tempo and persistence could make a midpoint useful without either
animal following a signal.

## How much does the grid origin matter?

[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/409#pullrequestreview-6433170967)
independently recovered the original forecasts and suggested a random
grid. This follow-up uses our exact windows throughout. The review's
rougher reconstruction used different scores. All prior outcomes and
the review were known. The first public commit 185a887 disclosed earlier
work. It was not a preregistration. We recorded the [follow-up](../../experiments/phase-forecast-plan.md#review-follow-up)
in cbc1dce1 before running these controls.

Keep each continuous prediction, observed target and step S = Q/4.
Replace the grid through X2 with points at (k + U) S after X2, for
integer k and U uniform on [0, 1). Round to the closest point, then
floor at zero. Use one U per group of overlapping windows in each
of 20,000 draws, keeping actual call times fixed.

| Sample | Dates / overlap groups | X2 grid, ms | Random median [central 95%], ms | Draws as good or better |
|---|---:|---:|---:|---:|
| Development | 6 / 24 | 513 | 476 [375, 590] | 14,576 / 20,000 (72.88%) |
| Later | 4 / 6 | 373 | 401 [242, 643] | 8,167 / 20,000 (40.84%) |
| May | 2 / 12 | 503 | 513 [387, 652] | 8,897 / 20,000 (44.49%) |

The intervals describe random grids on these recordings. No sample
met the planned lower-tail cutoff of 2.5%. Sharing U across an entire
date gave 71.78%, 40.66% and 49.54%. Drawing it separately per window
gave 74.60%, 40.43% and 43.57%. These fractions compare grid origins.
They are not probabilities that the animals coordinate.

For one forecast, shifting a lattice uniformly adds a uniform error
between −Q/8 and Q/8 before flooring. Integrating the absolute error
over that interval gives mean losses of 479, 420 and 514 ms. The
expected increases from rounding alone are 104, 149 and 92 ms,
compared with the observed 139, 102 and 81 ms. Neither a favorable
nor an unfavorable effect of the particular origin is clear.

## How much evidence is separate?

Count the **12 dates** as the main units of comparison. Connect any
two scored six-mark windows in a file if they share a mark, including
chains of such overlaps. The 90 windows form 42 groups. In order,
30, 7 and 11 windows overlap an earlier window. Different groups can
still share the same encounter.

| Sample | Day code (windows / groups) |
|---|---|
| Development | 061 (34/13), 078 (3/2), 085 (5/4), 090 (8/2), 106 (2/2), 114 (2/1) |
| Later | 091 (6/2), 097 (4/2), 100 (1/1), 115 (2/1) |
| May | 140 (16/7), 143 (7/5) |

Rounding lost on 10 of 12 dates. Four dates have only one or two
windows. The two wins were 085 (655 to 637 ms) and 100 (447 to
345 ms, one window). Giving each overlap group equal weight within
each date also increased error in each sample (397 → 547, 267 → 375
and 470 → 579 ms). Day 061 supplies 34 of the 54 development windows.

## An apparent fit can disappear on the next turn

We noticed three starts close to one eighth in the previously studied
[two-tag episode](sustained-lead.md#two-receivers-and-a-failed-match)
on day 091. After excluding that entire date, rounding to eighths
instead of quarters still raised error from 374 to 431, 315 to 451
and 422 to 457 ms (54, 7 and 23 windows). This was exploratory.

Searching both directions turned up an unusually regular stretch on
sw061b00. Rows 788, 790 and 792 arrived at 87.823%, 87.826% and
87.850% of the time between the surrounding wearer starts. **Each
fraction needs the following start.** Row 794 was at 97.494%.

| Next wearer row | Observed delay | Continuous | Quarter | Eighth |
|---|---:|---:|---:|---:|
| 791 | 475 | 1085 | 1009 | 1009 |
| 793 | 528 | 280 | 0 | 537 |
| 795 | 96 | 571 | 1066 | 533 |

The eighth forecast missed by only 9 ms at 793 and by 437 ms at 795.
These selected cases belong to the development sample. No inference
about the prevalence or significance of tight runs follows from them.

## Coverage and limits

Use the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment)
by Assayag, Gero, Paradise and Diamant from the Dominica Sperm Whale
Project and the [S04 worksheets](../../SOURCES.md#s04-may-recordings)
by Gubnitsky et al. All dates had been examined. Use one S19A tag per
date, screening conflicting wearer assignments against all tags first.
The [development dates](../../experiments/README.md#which-recordings-count)
use fixed tags sw061b, sw078a, sw085a, sw090a, sw106a, sw114b and
**sw119b** from our earlier sample. The largest binary Focal count
rule applies only on the remaining dates (ties by tag name), giving
sw091b, sw097a, sw100b, sw103a, sw115b, sw133a and sw134a.

**Correction to the May description.** The one-tag rule applies only
to S19A. S04 includes both May 20 tags and the May 23 tag. We used
all 27 launch sheets. Only sw140b numbers 19, 21 and 26 are omitted
from the original inventory as overlapping views. We cannot exclude
other overlap. The eight sw140b sheets 7, 8, 28, 30, 31, 33, 36 and
38 lack binary Focal labels. Of 19 fully labelled sheets, 15 contain
both roles. The 44 candidate prefixes come from 12 sheets and 23
scored windows from 10. The May non-wearer category pools animals.

| Selection check, original screens held fixed | Windows | Continuous → quarter, ms |
|---|---:|---:|
| Development with sw119a in place of sw119b | 55 | 360 → 534 |
| May without sw140a (six windows) | 17 | 513 → 594 |
| May without sw140b_Coda_27 and sw143a_Coda_8 | 20 | 382 → 471 |
| Both May exclusions | 14 | 454 → 546 |

Apply exclusions in the table order. Count exact alternating prefixes
after role validation. A mark or bout conflict means any change of
S19A Bout, disputed wearer credit, length outside 3–12 clicks, start
within 2 ms of another click, or internal gap **at most 10 ms**.
The [replay](../../experiments/README.md#t02-quarter-cycles) specifies
the copy and link tests. In sw100b001_19092, row 3088 has a 14.4221 ms
gap. Rows 3087–3091 pass that screen but Y1 ends 202.5 ms after X2
starts. A 20 ms cutoff would instead count this under mark conflicts.
This explains the reviewer's 11/6 versus 10/7 split for the later dates.

| Selection, in order | Development | Later | May |
|---|---:|---:|---:|
| Five consecutive alternating role labels | 160 | 41 | 44 |
| Exclude mark or bout conflicts | 26 | 10 | 4 |
| Exclude bad links or possible copies | 14 | 5 | 8 |
| Y1 still underway at X2 | 47 | 7 | 4 |
| File ends | 2 | 1 | 0 |
| Next mark or link fails screens | 7 | 2 | 1 |
| Another role next | 10 | 3 | 4 |
| Scored | 54 | 13 | 23 |

No scored window on 119, 103, 133 or 134. Missing annotations cannot
establish silence. Screen possible copies by interval agreement.
Echoes, uncertain labels, movement and path delays remain possible.
No localization or proof of hearing. These observations cannot identify
a message, response or common clock. Test a history-only forecast on
new encounters with localized speakers and documented coverage before
drawing conclusions about coordination.
