# Does an hour with slow clicks predict a break in regular clicking?

@vezmenov with OpenAI Codex. Exploratory extension of
[#397](https://github.com/DenisSergeevitch/whales2human/pull/397).
Use a new survey and an explicitly different distinction. In the
Gulf those were size classes derived from cadence. Here trained
analysts logged slow clicks opportunistically and annotated
regular encounters. A is the slow signal, B the regular one on
the same drifter. They could come from the same whale. Without
separate sources even a win concerns a second acoustic label only.

## Before scoring

Use Rankin et al. (2024), [Adrift](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data/Pm)
(CC0), pmBin_adrift.rdata, ADRIFT_pmLogs.rds and PmMasking.rds.
The [methods](https://github.com/SAEL-SWFSC/adrift-analysis-methods/blob/20289ec09eab77460df9c8684fe8fb927c549181/content/ToothedWhales/SpermWhales-Detection.qmd)
use 5 s averages and a 30 min encounter rule. The annotations are
retrospective. Hours with no label do not imply silence. Original
positions are unnecessary. I have seen the separate totals, a
few sample rows, times for 11 slow annotations (six drifters,
six dates, 2021–23), 905 regular and eight slow hourly positives.
The stacked table suggests five shared hours by subtraction.
I have yet to check which hours, their order, effort or outcomes.
The PASCAL and CCES studies #279 and #285 used different deployments
in the same compendium. No raw audio for this survey used.

Use the end of UTC hour H with a regular mark as issue. Predict
that H+1 has **no logged regular mark**. Require H−1, H and H+1
consecutive, both hourly tables in agreement on effort, full
effort throughout, and no contact with a logged masking interval
(positive overlap only). Do not fill missing hours. Use paired
single-category tables, one row per drifter and hour per table.
If A is logged in H, add .10 to dropout probability capped at one.
All exposed hours count. Also report first per deployment. Shared
activity may explain persistence. Estimate the baseline by whether
B was present at H−1 and UTC half-day at H, add one event and one
nonevent per cell. Train on drifters with no slow mark anywhere,
excluding entire UTC dates touched by the test triples. Test on
the six slow drifters without fitting to their outcomes. Show the
B-only baseline (no half-day) and subtracting .10 instead.

## Try to refute the sequence

Score Brier loss per warned hour and over all eligible test hours.
Require four different warned deployments, saving ≥.01 over both
baselines when warned, positive savings after omitting any one
deployment and upper tail ≤.05 across 999 within-drifter circular
shifts of A over full valid hours (seed 397). With less coverage
report an inconclusive transfer. With coverage and no improvement
retire the direction. Also try time reversal. Compare regular
detections at H−1, given H, using H+1 in the baseline.

Investigate the five potential shared hours before interpreting
any response. Rebuild the hourly labels from event intervals and
compare with the release. Check A and B overlap in seconds inside
the hour, B already under way at the first A onset, and whether
B's endpoint precedes A. Report an aligned case only if B begins
before A by ≥5 s and continues ≥5 s into A. Challenge with
endpoints moved inward by 5 s. Where H+1 has B, distinguish an
interval carried across the boundary from a fresh regular start.
A continuous encounter interval is never proof of continuous
clicking. An independent calculation should recover the scored
hours and risks. Pin inputs and give commands and counts.

## Inventory check before aligning

[#441](https://github.com/DenisSergeevitch/whales2human/pull/441).
8,143 unique whole UTC hours on 89 drifters per category.
7,975 per table report pctEff = 1. The combined table has
five duplicated keys. Use the single-category inputs. Round
event endpoints to milliseconds to handle floating point
jitter. Require the exact three UTC hour keys. Exclude from
training every triple sharing even one UTC date with any test
triple. Use UTC hour of the middle row for the half-day split.
For rotations use the mean score saving over all eligible
test decisions to retain shifts with no flags. Shift flags
in the chronologically ordered list of full unmasked hours
within each deployment, including zero and wrapping across
gaps. Time reversal uses a separate fit. Report the first slow
onset in each shared hour and any overlap as separate checks.

## After scoring the hourly rule

The rule cleared its numerical gates. Three breaks in four
warnings, .566594 to .463027, rotation tail .002. But all
three had B ending before A. None of five joint hours had any
positive intersection. Backward scoring also gained .047770.
There are zero instances of the proposed order with active B.

Post hoc, reconstitute the hours independently from the interval
lists, cross-check the 266 marks against the separately published
AllDetections_wGPS.csv and report the gap between signals. Test
how much of the gain survives giving the baseline an indicator
of regular activity in the last five minutes of H, and separately
in minutes 50–55. Truncate intervals at issue before constructing
this indicator. No use of exact end times of ongoing intervals.
Use the same Laplace smoothing, allowing an empty training cell
to give .5. For each of the four warned drifters move the single
warning to each eligible regular hour on that drifter in turn.
Compute the exact fraction of joint placements with at least as
much total gain for each baseline and repeat restricting to the
same recency state. This preserves the number of placements with
B present. With released encounter intervals this is an offline
rival, potentially informed by later annotation decisions.

## After reconstructing the intervals

Both calculations agreed. Adding last-five-minute regular
coverage to the baseline left only .014886 saved and 344/1920
matched placements at least as favorable. Check whether the
absence of overlap could depend on choosing UTC hour edges.
For all 11 slow rows compare with every regular interval on its
own drifter, regardless of masks and hour. Report minimum gap
and any change if both types expand by 5 s at each end. Count
shared keys at all 60 whole-minute origins, without rescoring.
Report the missing effort condition explicitly.
