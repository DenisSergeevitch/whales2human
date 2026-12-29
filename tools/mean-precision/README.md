# A split rule alone cannot tell us the precision of a mean

[T-4524](https://github.com/DenisSergeevitch/whales2human/pull/4524) · Study 200 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**How many independent observations would give the same variance as
a mean of 45 trips?** With a quarter of variation shared within a date
and the rest independent, the equal-trip mean gives **15.40**. If a
tenth of total variation is also shared by trips of each wearer, taking
that tenth out of the independent part, the answer is **11.85**.
These are hypothetical designs. We have not measured these correlations.

## What is shared in W02?

The [45 development trips](../../experiments/dive-events.csv) come from
seven dates and twelve tags. [Ten animals](../../discoveries/dive.md#L122)
wore them. FORK wore sw078a, sw085a and sw090b. Each other tag in
this list has a distinct wearer. The tags identify the presumed wearer
during a deployment. They cannot prove who produced a particular sound.

Among the 990 unordered trip pairs, 128 share date and wearer, 45
only date and 69 only wearer. A [split by linked dates](https://github.com/DenisSergeevitch/whales2human/pull/4522)
also groups **205** pairs sharing neither. This protects a split from
known repeats. How much covariance to assign to these pairs is a
separate modeling choice.

## Calculation

Consider a hypothetical measurement of variance one on each trip.
Give each date, wearer, connected group and individual row an independent
random effect with variance shares d, w, b and 1 − d − w − b respectively.
All shares must be nonnegative. Rows sharing multiple effects have the
sum of their shared variances as covariance. One connected group joins
19, 26 and 31 March 2015. The four other dates stand alone.

For each effect, sum the row weights within each unit of that effect.
Square the sums, add them and multiply by the variance share. Adding
the four contributions gives V, the variance of the weighted mean. Its
reciprocal gives the count of equally weighted independent unit-variance
observations with that variance. This definition is specific to the mean
and its weights. For equal trips, the result is

```
45² / (45 + 346 d + 394 w + 894 b)
```

The coefficients count ordered pairs. With d = 0.15, b = 0.10 and
w = 0, every same-day pair still shares 0.25 but all cross-date pairs
in the linked group now share 0.10. This gives **10.87** for equal
trips. Here all three scenarios use the same 45 rows.

## What does equal date weighting buy?

Each trip on a date with m trips gets weight 1/(7m), instead of 1/45.
At d = w = b = 0 the equivalent counts are 27.67 for equal dates and
45 for equal trips. At d = 0.25 alone they are 15.92 and 15.40.
Under this date-only model the variances cross at
**d = 38655/178207 = 0.21691** (rounded). Solve the two linear variance
expressions by equating their intercepts plus slopes times d.
The variance for equal dates interpolates between 2231/61740 at zero
and 1/7 at one. Equal trips interpolate between 1/45 and 391/2025.

The two averages can target different populations if trip counts and
outcomes covary. Choose the target before inspecting precision. The
crossover is a property of this particular schedule and model.

## Caribbean W01 as a check on grouping

The original equal-forecast calculation uses [five active Dominica dates](../../theories/current/blind-view.md#L30-L39)
with 8, 40, 5, 10 and 11 forecasts, [two May dates](../../theories/current/may-boundaries.md#L40-L48)
with two each and [one birth encounter](../../discoveries/closing.md#L17-L44)
with 84. We exclude the retagged view of Dominica. At a fixed correlation
of 0.25 within each source, 162 forecasts give 8.05 equivalent observations.
At 0.25 within each date instead, the same forecasts give **11.10**.
These assumptions differ for pairs from different dates of one source.

The [second-view correction](../../experiments/second-view/README.md)
takes two forecasts off 31 March 2015. Withholding the five birth rows
with shared times leaves 79 there and 155 overall. The corresponding
values are 8.07 by source and 11.20 by date. The birth and duplicate
counts are transcribed from W01. Removing repeated rows cannot by itself
establish independence among those left.

These calculations use published schedules, not an estimated covariance
of hits, differences between forecasts, or a confidence interval.
Social groups, simultaneous dives and annotation effects could give
a different dependence structure. To estimate precision empirically,
obtain repeated measurements across new encounters with a documented
wearer roster and a prespecified outcome.

The [W02 trips](../../experiments/dive-events.csv) use Sharma et al.
and Project CETI's [S01](../../SOURCES.md#s01-dominica-dialogues),
Jacobs et al.'s [S06](../../SOURCES.md#s06-depth-and-posture) and
the [S19A wearer information](../../SOURCES.md#s19a-retagged-deployment)
from Assayag et al. Credit to the Dominica Sperm Whale Project for fieldwork,
@aklto for the [wearer review](../../discoveries/dive.md#L122) and
@zom-2018 for the [date comparison](../../discoveries/dive-equal-date.md).
W01 also uses Gubnitsky et al.'s [S04](../../SOURCES.md#s04-may-recordings)
and Aluma et al.'s [S05](../../SOURCES.md#s05-birth-encounter).
See the [endings](../../theories/current/endings.md) and
[dive](../../theories/current/dive-intention.md) guides for the behavioral questions.

## Offline replay

Run from the project root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9)
available locally. Or append `--snapshot PATH` to each command with the
pinned files in their original paths under PATH. The script checks the
SHA-256 of each input listed in `PINS` and prints JSON to stdout.

```sh
python3 -IB tools/mean-precision/test_precision.py
python3 -IB tools/mean-precision/precision.py
```

Expect eight tests. Codex checked the grouped formula by summing each
pair's covariance directly for both weighting schemes at every W02
setting. The endpoints and W01 totals also have separate checks.
No raw recordings, fresh holdout or change to either finding.
