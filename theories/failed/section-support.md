# T02 · Turn and call

**The prediction lost on four of five later dates.** We expected a
stronger link between a smaller turn and a later call after a steady
opening by another voice. The average gain on seven development dates
did not carry to the five later dates. This record supplies the earlier
scores requested in the [review of #849](https://github.com/DenisSergeevitch/whales2human/pull/849#pullrequestreview-6444121790).

@ZabelinK with OpenAI Codex · exploratory · 2026-12-21 ·
[Shared rhythm](../current/shared-rhythm.md) ·
[Methods note](../../experiments/section-support.md) ·
[Original design-check plan](../../experiments/section-support-plan.md)

## Earlier prediction

Issue 100 ms after another voice's third click. X is one if the first
three within-click pulse intervals span at most .09 ms, zero otherwise.
This exploratory cutoff comes from [#685](https://github.com/DenisSergeevitch/whales2human/pull/685),
chosen after looking at the data. Use the corrected pulse-code exclusions.
M is one if the angle between the wearer's forward axes at issue and two
seconds later is smaller than the corresponding angle over the preceding
two seconds. W is any marked wearer start in (2, 6] seconds after issue.
The axes give no bearing to a source. The assigned roles and coverage
checks use annotations and later information.

Compare two forecasts of the four M,W outcomes. Keep each predicted
action probability fixed. Starting from the fitted log odds ratio, add
(X − training mean of X) × log 3, giving dates equal weight. Compare
with the unchanged forecast. The goal was at least +.001 nats per case
on both panels, positive after each date omission and after spacing,
better than reversing the direction and positive with the baseline
association split by prior turn. The original prediction used all cases.
The later methods note emphasizes spacing after review.

| Panel | Cases | M | W | Both | Planned | Split baseline | Reverse |
|---|---:|---:|---:|---:|---:|---:|---:|
| Seven earlier dates | 597 | 301 | 140 | 71 | +.007396 | +.005435 | −.015879 |
| Five later dates | 104 | 44 | 14 | 4 | −.030069 | −.034426 | +.020576 |
| Earlier, spaced | 359 | 180 | 92 | 45 | +.018508 | +.019370 | −.023805 |
| Later, spaced | 65 | 25 | 12 | 3 | −.032697 | −.032434 | +.020782 |

Positive means higher log probability of the observed outcome, averaging
cases within date and then dates equally. On the five later dates the
planned gains were as follows.

| Tag | All | Spaced |
|---|---:|---:|
| 097a | −.036631 | −.059689 |
| 100b | −.020408 | −.021717 |
| 103a | −.010620 | −.016285 |
| 115b | +.023466 | +.025466 |
| 134a | −.106150 | −.091261 |

Removing any one later date left a negative mean, from −.04345 to
−.01105 on all cases and −.04724 to −.01806 after spacing. Using sensor
data one second earlier or later gave +.011614 and +.006820 on all later
cases, +.021442 and −.000299 after spacing. The forward shift can use
future information. Neither these stress tests nor the reversed gains
validate another direction. The result depends on alignment, and shared
activity or imperfectly calibrated action probabilities can affect the
score. The dates and tracks were already studied.

The earlier forecast changed **predicted** association. The
[follow-up](../../experiments/section-support.md) holds **observed**
pairwise counts fixed within sections. Its power bounds apply only to
that conditional test. They do not explain away this failed forecast.

## Optional replay of the main scores and selected controls

Use CPython 3.13 and the unchanged [S19A](../../SOURCES.md#s19a-retagged-deployment)
table in `$DATA/S19A/retagged.csv`. The Dominica Sperm Whale Project
collected the recordings. Assayag, Gero, Paradise and Diamant provided the
retagged table at `aab40e2` (link only, separate terms unclear). Also
supply the twelve [S06](../../SOURCES.md#s06-depth-and-posture) v2 PRH
files by Jacobs and colleagues, CC BY 4.0, under `$DATA/S06`. See the
[names and hashes](../../experiments/section_motion.py) and the
[forecast implementation](../../experiments/section_forecast.py). No
manual annotation. No source files included.

Use the same opening, collision and spacing rules as the methods note.
Earlier tags are 106a, 114b, 119b, 061b, 078a, 085a and 090b. Restore
061b's three sections following [#366](https://github.com/DenisSergeevitch/whales2human/pull/366).
Keep 30 seconds clear of earlier release limits. Remove ambiguous
wearer credit. Require finite pressure, heading and pitch from four
seconds before issue through two seconds after. Use the floor of
sample rate times seconds, with sample zero at zero.

Fit only on development dates, excluding all dates of the held wearer.
Group unknown wearers together. Standardize training covariates and fit
separate ridge logistic forecasts for M and W, giving dates equal total
weight. Use pulse and click spacing, both roles' recent activity, depth,
pitch and prior turns. Estimate the baseline association using inner
held-wearer predictions on the training data. For the split version
estimate it separately above and below the training median turn, ties
in the lower group. Refit for each roster and clock.

~~~sh
python3.13 -I -B experiments/section_forecast.py --test
python3.13 -I -B experiments/section_forecast.py "$DATA"
~~~

Expect six lines, spaced then all for each shift (0, −1, +1 seconds).
Each score vector lists planned, split baseline and reverse in that order.
The replay was checked against the earlier saved date scores. This
retrospective record was added after the counting note. The original
local plan preceded the forecast scores. It was never a public registration.
