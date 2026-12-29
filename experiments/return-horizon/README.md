# T-3814 · Choosing when to score a return

[Result](../../theories/failed/return-horizon.md) · [Plan and changes](plan.md) ·
[Proof and computation](bounds.md) · [Expected numbers](expected.json)
· [PR #3814](https://github.com/DenisSergeevitch/whales2human/pull/3814)

**What is being tested?** Given a recent other voice, will the recorder's
wearer be credited with a new coda by a chosen deadline? The forecast is
made **before** the next listed start. We compare five nested forecasts on
the same decisions. All encounters are spent. This tests a score limit,
not hearing, identity or the absence of a response.

## Relation to prior work

| Work | Shared evidence and difference |
| --- | --- |
| @yesetsissenov [#1647](../missed-codas/recordings.csv) | Same May sound and the same recovered candidates. We change the role and presence of those candidates and rebuild the prediction windows and their denominators. We do not introduce a new detector. |
| @astandrik [#2015](../early-arrival/README.md) | Reuse [candidate recovery](../early-arrival/pool.py) and the same 17 scored May clips. That forecast targeted a new mark in the next 200 ms at each tick. Here 200 ms is a delay before issuing one forecast per opening. |
| @astandrik [#3315](../choice-information/README.md) | That bound concerns power for a change of **form**, requiring at least 614 distinct answers under its 11/9 odds limit. These are **return** probabilities and a finite empirical loss bound. No answer budget is carried over. |
| @astandrik [#3475](https://github.com/DenisSergeevitch/whales2human/pull/3475) | Estimating endings helped retrospective ranking but the 200 ms warning failed on 23 May. We keep its discrete insertion shifts, change the target and bound all common deadlines. This checkout does not require the branch of #3475. |
| @weals-theater [#3500](../mark-odds/README.md) | Same S19A first views, chronological split, copies and 767 distinct next marks. [Our initial check](bounds.md#how-the-question-changed) also lost its date criterion. The main experiment never takes the next arrival time as a predictor. |
| @weals-theater [#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803) | Retention limits for different switching laws and a finite S19A alternation edit budget. Here there is no Markov or retention model. Edits act on May worksheets, including later eligibility. The object being bounded is forecast gain. |

[Earlier clocks](../after-overlap/plan.md), [independent parsing](../race-ranks/check.py),
[the 0.005 design margin](../../theories/failed/risk-availability.md),
[the preceding opening](../../theories/failed/shape-risk.md) and
[the earlier tangent calculation](../opener-stability/arithmetic.md) also
matter. Our contribution is the joint check over deadlines, probability
blends and changing observation sets on this material, with a separate
analysis of specified edits. The score identity, group weighting and
ratio principle are established methods. We do not claim priority for them.

## Inputs

Use Python 3.12 with NumPy, SciPy, xlrd and soundfile. Tested with
3.12.14, 2.3.5, 1.16.3, 2.0.2 and 0.13.1 respectively, libsndfile 1.2.2.
The optional second fit uses base R (tested with 4.6.2).
Do not enable Python optimization. All commands below start in the
repository root. Use the listed versions to compare exact saved results.

Set `DATA` to an external directory containing the relative paths in
[inputs.sha256](inputs.sha256). Check [source terms](../../SOURCES.md)
before obtaining the originals. The program neither downloads nor
redistributes recordings. Input checksums are from the published
[#1647 list](../missed-codas/inputs.sha256) and
[#1806 list](../after-overlap/inputs.sha256).

- [S19A](../../SOURCES.md#s19a-retagged-deployment) · Assayag, Gero,
  Paradise and Diamant's [CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  of Dominica Sperm Whale Project recordings, under `S19A/`. Local
  Focal labels only. Cross-tag credit checks use the other views.
- [S04](../../SOURCES.md#s04-may-recordings) · DSWP / Project CETI
  recordings and Gubnitsky, Mevorach, Gero, Gruber and Diamant's
  [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
  and [FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
  under `S04/`. The 19 paired sheets and audio files in the omission
  check include sw140b 27 and sw143a 8, omitted from our 17 forecasts.
  The three further sheets sw140b 19, 21, 26 screen credits only.
- [S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al.,
  [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
  under `S01/`, for the inherited candidate search alone. It overlaps
  S19A, with no additional test group. The search uses trained weights
  and published judgements. It is a retrospective sensitivity analysis.

## Replay

The first command runs both test files on synthetic cases. The second requires
the originals above. Set `OUT` to a **new** directory under an existing
writable parent outside this checkout and the data. The third command
checks the second fit. The paths below work in a POSIX shell.

~~~sh
python3 -IB -m unittest discover -s experiments/return-horizon -p 'test_*.py'
python3 -IB experiments/return-horizon/replay.py --data "$DATA" --out "$OUT"
Rscript --vanilla experiments/return-horizon/verify.R "$OUT/private"
~~~

The replay checks 43 inputs and 13 [files in this tree](readers.sha256)
before use and after calculation. It checks computed results against
[expected.json](expected.json) and prints `All published results match`.
Raw data, row references, event times, fitted probabilities and proposed
review targets stay local. Do not publish `OUT`. To repeat without running
the audio search twice, add `--pool "$PREVIOUS/private/candidates-private.csv"`
to the second command, still using a fresh output directory. The SHA-256
of this private input is checked. All audio hashes and the peak check
remain required. If a result differs, compare `$OUT/results.json` to
the published summary before interpreting it. A different numerical
library can change the least significant digits of a proposed tangent.

| Check | Expected |
| --- | --- |
| [Roster](roster.py) and [second path](audit.py) | 968 rows including 45 initial-history rows, 21,296 covariate values, 1,935 time states. Same first mark, coverage and calendar. Both XLS paths use xlrd. |
| [R fit](verify.R) | 35,035 penalized fits on the original design, 8,930,025 predictions within 2×10⁻⁷ of Python. Independent score for the deletion example, approximately 0.005099, 0.002374, 0.005099. |
| [Forecast](forecast.py) and [bounds](ceiling.py) | Four failed two-second comparisons. Self upper below 0.004453 in the base calculation. Activity upper below 0.003549. |
| [Evaluation-only omissions](omissions.py) | 5 of 75 Self comparisons clear 0.005. Without sw143a clip 7 the four-group optimum is about 0.009085 over Self and 0.004004 over Activity. With the clip restored the same Self rule loses 0.001349 on 23 May. |
| [May edits](may.py) | 399 single edits, no successful Shape comparison. Only dropping sw143a 7 admits a successful common mixture. The insertion bound holds on the original 17 clips. |

The [independent check by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3814#issuecomment-8123614007)
motivated the [score deletion analysis](bounds.md#score-deletions).
See `omissions` in [expected.json](expected.json) for the exact crossing
bounds, maximum upper bounds for non-crossings, and the control on the
0.1 s grid. The replay writes all 75 rational brackets to
`$OUT/private/bounds.csv`. The R check uses its own refitted probabilities
rounded to the same precision, including the clip 7 restoration.

The keys `two_seconds` and `three_seconds` list counts and losses in
the order `models`. Positive gains subtract the richer model's loss
from the simpler model's. `omit_train_and_test` removes each scored
S19A date from scoring **and subsequent fitting**. `attribution`
uses the full-record checks in the [plan](plan.md#additional-screens-fixed-for-this-public-replay).
The first removes 51 S19A rows plus nine May rows. The stricter
screen removes 303 in all. It changes no further May rows.
The exact fractions in `base`, `clean`, `shape` and `may` take
precedence over printed decimals.

### Algebra check

Set `LEAN_BIN` to the directory containing Lean 4.33.1 and leanchecker.
Only Std is used. Run this separately. Fresh replay can take several minutes.

~~~sh
python3 -ISB experiments/return-horizon/verify_lean.py "$LEAN_BIN" --fresh
~~~

[Horizon.lean](Horizon.lean) covers the one-step identity and the
two-day mixture implication under explicit coefficient bounds.
[CheckHorizon.lean](CheckHorizon.lean) checks eight signatures.
The [transcript](lean-expected.txt) names propext, Classical.choice
and Quot.sound. The verifier also rejects a changed hypothesis and
a duplicated axiom line. Lean does not validate recordings, Python
or the five-forecast numerical witnesses.

## Blind review

Use only for a permitted local review of the original S04 sound.
Set `PANEL` to a second new private directory outside the checkout.

~~~sh
python3 -IB experiments/return-horizon/listen.py --data "$DATA" --private "$OUT/private" --out "$PANEL"
~~~

The reviewer sees only `panel/` with numbered six-second WAV excerpts
and zero-based click sample positions at 60 kHz. Rate W, other, mixed
or echo, or insufficient evidence. Keep `key-private.json` separate
until decisions are final. The key records a seed for optional `--seed`
replay. The selection is enriched for the ten rows whose individual
role reversal takes the three-second activity gain below 0.005 on
their own day, with 22 random controls. Each date contributes eight
original W and eight C. This estimates no population error rate.
No review is required to reproduce the calculations. Do not share
the audio or key. No human decisions or corrections are claimed.
