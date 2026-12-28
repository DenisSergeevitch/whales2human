# Continuing the listener's pace beat all 20 learned forecasts

T-3492 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3492)

**Retire all 20.** On 81 calls, continuing the listener's recent
vertical speed gave 20.07 cm mean absolute error. The best timing
model gave 21.36 cm. It beat the learned average correction (23.33 cm)
by an amount rarely seen after shifting the click patterns. Yet on
every date, leaving the original speed forecast alone did better.

## Why the comparison matters

[The fixed paths in #3488](https://github.com/DenisSergeevitch/whales2human/pull/3488)
might have imposed the wrong size, sign or timing. This time, two
dates supplied the corrections for the third. We rotated through
all three test dates. This is exploratory reuse of known outcomes.

We predicted five one-second median depths relative to the latest
median, starting one second after the listener annotation ends,
floored to tenths. Persistence projects the speed between the first
and last medians of the previous five seconds. The intercept adds
the average error learned for each future second. Each timing model
adds a further correction from one timing feature multiplied by a
movement variable. Training dates have equal weight. Scaling and
fitting use training cases alone. The [plan](../../experiments/paired-residual-plan.md)
gives the ridge regression and decision rules frozen before scoring.

Cycle 19 used the longest minus shortest click gap divided by total
duration, standardized on training dates and multiplied by current
vertical speed. Errors in centimetres, lower is better.

| 2015 test date | Calls | Persistence | Intercept | Cycle 19 |
| --- | ---: | ---: | ---: | ---: |
| March 19 | 4 | 22.88 | 27.51 | 25.32 |
| March 31 | 50 | 17.88 | 18.50 | 18.72 |
| April 1 | 27 | 19.45 | 23.99 | 20.03 |
| Equal dates | 81 | 20.07 | 23.33 | 21.36 |
| Equal calls | 81 | 18.65 | 20.78 | 19.48 |

On S19A lines 2448 → 2160, cycle 19 saved 20.27 cm against
persistence. On 2257 → 2544 it cost 26.36 cm. Both were on March 31
with opposite listener tags. The best model beat the intercept on
51 calls and lost on 30. It gained 1.98 cm over that weak comparator,
less than the 3.26 cm cost of adding the intercept in the first place.

## All 20 cycles

The features describe duration, opening and closing gap ratios,
middle versus outer gaps, or gap dispersion. The multipliers are
one, direction of motion, signed speed or change in speed. MAE and
gain over the intercept are in cm, weighted equally by date.
The rotation fraction compares each gain against the **best** gain
after retraining all 20 models with jointly shifted features within
tag. Six of 499 shifted maxima reached cycle 19's gain, giving
7/500 with the planned adjustment. Rotation can disturb dive phase.
This diagnostic is conditional on these dates.

| Cycle | Feature | Multiplier | MAE | Gain | Rotation | Decision |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 01 | duration | one | 25.814 | -2.480 | 1.000 | retire |
| 02 | duration | sign | 25.084 | -1.750 | 1.000 | retire |
| 03 | duration | speed | 22.216 | +1.118 | 0.124 | retire |
| 04 | duration | momentum | 23.335 | -0.001 | 1.000 | retire |
| 05 | opening | one | 23.733 | -0.399 | 1.000 | retire |
| 06 | opening | sign | 23.733 | -0.399 | 1.000 | retire |
| 07 | opening | speed | 23.415 | -0.082 | 1.000 | retire |
| 08 | opening | momentum | 23.293 | +0.041 | 0.946 | retire |
| 09 | closing | one | 23.598 | -0.264 | 1.000 | retire |
| 10 | closing | sign | 23.213 | +0.121 | 0.852 | retire |
| 11 | closing | speed | 23.686 | -0.353 | 1.000 | retire |
| 12 | closing | momentum | 23.361 | -0.028 | 1.000 | retire |
| 13 | balance | one | 23.767 | -0.433 | 1.000 | retire |
| 14 | balance | sign | 23.573 | -0.239 | 1.000 | retire |
| 15 | balance | speed | 23.569 | -0.235 | 1.000 | retire |
| 16 | balance | momentum | 23.318 | +0.016 | 0.994 | retire |
| 17 | unevenness | one | 26.431 | -3.097 | 1.000 | retire |
| 18 | unevenness | sign | 24.676 | -1.343 | 1.000 | retire |
| 19 | unevenness | speed | 21.358 | +1.976 | 0.014 | retire |
| 20 | unevenness | momentum | 23.486 | -0.152 | 1.000 | retire |

## Attempts to disprove the apparent advantage

Cycle 19 beat the speed multiplier alone (24.53 cm), a cue derived
from recent speed change (24.18) and moving each click pattern one
call forward within tag (22.94). Its gain over the intercept was
only .03 cm for the preceding window, which includes the call.
Omitting one scored date without refitting left .98–3.08 cm gain
over the intercept. None of these checks rescued the comparison
with persistence.

| Cycle 19 sensitivity | Model MAE, cm | Persistence MAE, cm |
| --- | ---: | ---: |
| Caller gaps | 21.35 | 20.07 |
| Means | 20.66 | 19.50 |
| Half a second earlier / later | 24.67 / 20.85 | 22.21 / 20.26 |
| Clock tolerance .10 s | 21.36 | 20.07 |
| Ten-second spacing | 22.45 | 19.44 |
| Ridge penalty .05 / 1 | 21.28 / 21.81 | 20.07 / 20.07 |

Only spacing changed membership, dropping 33 and adding 12.
The planted linear effect with identical feature distributions
across dates was recovered. Changing test outcomes left predictions
for that date unchanged, also checked on the observed folds.

An extra synthetic check during independent verification failed to
recover an effect proportional to raw log duration times speed change
and forecast second. This uses the real histories. Cycle 04 gave
16.78 cm error against 14.98 cm for persistence. Centering duration
before multiplying by speed change alters this relationship. The
failure limits what these models can exclude. No rule changed.

## Recordings and verification

The [Atlantic screen](../../experiments/paired-residual-archive.md)
found documented raw archives but no new accessible pair with verified
arrivals. All scores use Dominica Sperm Whale Project observations
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Simultaneous views and S01 share dates. Repeated individuals and
activities can cross dates. No independent replication.

Of 245 [T-2670](paired-context.md) matches, 107 failed roles, four
were disputed and 11 had other click counts.
Of 123 pairs, one failed the timing check before spacing. For S19A
lines 2663 and 2733 the even minus odd gap sum was +0.0002249 s
and −0.0002251 s respectively, giving opposite E flags. All 122
remaining pairs passed depth checks. Spacing removed 41 overlaps.
This corrects the earlier attribution of all 42 exclusions to spacing
after the maintainer's review. The 81 forecasts and scores stand.
Another
mark started in 65 of 81 targets. Retrospective wearer credit and
a matching nonfocal annotation cannot establish caller identity,
direct arrival, hearing or causality.

[Replay and stress check](../../experiments/README.md#paired-residual)
include fold coefficients, case errors, exclusions, rotations and
reruns. Independent reconstruction using weighted normal equations
matched all 1,620 call gains within 1e-10 m and reproduced the
controls, date gains and rotation fractions. Following the
[listener guide](../current/listener-summary.md), keep persistence
in the comparison and reserve a test on unused paired dives with
continuous audio, synchronized depth and verified callers and arrivals.
