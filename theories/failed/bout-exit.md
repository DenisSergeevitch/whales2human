# T02 · A stretched opening lost to history for predicting two skipped turns

@Oyshoboy with Codex · Search 5 of 10 · exploratory · [plan](../../experiments/bout-exit/plan.md) frozen at 64da3deb before download.

**Retire this update for recorded returns. Actual withdrawal remains unresolved.**
On [S01](../../SOURCES.md#s01-dominica-dialogues), after A stretched its
opening, two more A starts preceded B's return in 19/278 cases,
against 12/278 otherwise. Yet increasing the forecast odds on a stretch
and decreasing them otherwise raised equal-date Brier error from
0.039042 to 0.040357. Six dates lost. This tests one fixed adjustment,
so it cannot exclude smaller or context-specific effects.

Unlike [#131](matched-reply.md), require a **recorded** return and
count intervening A starts. Unlike [#420](return-competition.md), allow
third roles without stopping at the first start. This overlaps the
development recordings in both studies. No independent confirmation.
The seven dates below follow the [one-view selection](../../experiments/return_deadline.py).
No spent later dates entered model selection or scoring.

## Forecast and exclusions

At A's third marked arrival, compare elapsed time from click one with
the same interval in A's previous series. B is the immediately preceding
other role. Require repeated B activity and no B click in the last
100 ms. The [plan](../../experiments/bout-exit/plan.md) gives all filters
and distances. Train on six other dates using B recency and pace,
A pace, previous opening, onset separation and recent activity of
all roles. The odds multiplier is 1.5 or its reciprocal. The pace
control instead raises odds if B cycles more slowly than A.
Eligibility for scoring depends on a subsequent B start 0.25–15 s
after decision (lower endpoint excluded). No future clicks enter
features. Retrospective grouping and roles would need real-time validation.

13,973 annotated clicks in 2,491 series across 103 REC labels.
Sequential removals were 66 invalid openings, 507 ties or intervening
starts, 931 wrong sequence or absent A history, 90 insufficient B
history, 11 unusable previous A openings and 192 recently active B.
Of 694 remaining, 35 lacked both timely return and a mark reaching
the horizon, 59 lacked timely return despite later marks, one had
a tied window and 43 returned too early. All 94 unknowns stay unknown.
Later marks cannot establish continuous detection. The remaining
556 forecasts in 51 REC labels share histories and sometimes outcomes.

| Date | Two skipped / scored | Baseline error | Cue gain | Pace gain |
|---|---:|---:|---:|---:|
| 2014-04-16 | 1/20 | .046045 | +.003520 | −.003413 |
| 2014-04-24 | 0/8 | .008057 | −.000057 | −.002883 |
| 2014-04-29 | 0/5 | .008203 | −.007258 | −.004482 |
| 2015-03-02 | 21/325 | .062728 | −.000723 | −.000039 |
| 2015-03-19 | 2/49 | .042770 | −.002116 | −.001547 |
| 2015-03-26 | 4/102 | .044175 | −.000503 | −.001340 |
| 2015-03-31 | 3/47 | .061316 | −.002072 | −.002991 |
| Equal dates | 31/556 pooled | .039042 | −.001316 | −.002385 |

Gain subtracts updated error from baseline. Omitting one scored date
at a time without retraining gives −.002121 to −.000325, including
−.001414 without March 2. Small dates matter. This is sensitivity,
not a confidence interval. Dates may share animals, and neither
cue nor dates are demonstrably exchangeable. No valid randomization
p-value or claim at the ten-search .005 threshold.

On CSV lines 35→38 (header included), A did not stretch and the update
cut probability from .03125 to .02105 despite two intervening A starts.
On 15→17 the stretch raised it to .04615 despite just one.
Erasing all exactly-two positives leaves eight and gain −.002555.
Excluding near-coincident onsets and prior B series extending past
decision leaves 27/437 and gain −.001525. Both use fixed predictions.

Two additional diagnostics after scoring, neither a new forecast.
Rotate stretch by one scored opportunity within REC and A role,
wrapping at the start and excluding singletons. On 530 cases across
seven dates actual gain was −.001482 versus −.003741 shifted.
The rotation preserves local cue counts but can use future information.
Also allow any of the 31 positives to hide an earlier B start.
Taking the smaller and larger gain per case over admissible labels
then averaging by date bounds gain at −.002995 to −.000960.
Even selectively removing apparent skips cannot rescue these fixed
forecasts. This assumes unchanged eligibility, histories, A detection,
training and roles. A missed B may change all of these.

Local roles can pool whales or conflict across tags
([voice audit](../current/voice-marker.md)). No wearer claim. REC
clock values and decimal gaps cannot verify propagation, direct
paths, echoes or hearing. Motion, noise and annotation effort remain
uncontrolled. New continuous synchronized audio with independent
caller localization, movement histories and blind audits of missing
starts would permit a test including nonreturns.

## Replay

Codex designed, scored and independently recounted return lines and
turn counts given scored anchors. The check also recomputes errors from
emitted probabilities. It does not reselect anchors or refit neighbors.
Python 3.12.8 standard library, no manual scoring. From repository root run

```sh
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$d/data"
python3 -I experiments/bout-exit/score.py "$d/data" > "$d/results"
tail -29 "$d/results"
python3 -I experiments/bout-exit/check.py "$d/data" "$d/results"
```

[Scorer](../../experiments/bout-exit/score.py) checks the S01 SHA-256.
Each case gives REC, anchor and return lines, intervening A count,
stretch and overlap-screen pass flags, baseline, cue and pace probabilities.
[Check](../../experiments/bout-exit/check.py) agreed on all 556 targets.
Fresh retrieval reproduced identical output. [Sharma et al. (2024),
Project CETI and Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
supply the dialogue annotations. The paper and matching Zenodo copy
list CC BY 4.0. Separate repository file terms unclear. No source rows bundled.
