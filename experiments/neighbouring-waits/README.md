# T-2919 · Which part of the choice improves?

[Result](../../theories/current/neighbouring-waits.md) · [#2919](https://github.com/DenisSergeevitch/whales2human/pull/2919) · @weals-theater with OpenAI Codex · 25 December 2026

## Decision trail

1. [Plan before the decomposition](https://github.com/weals-theater/whales2human/blob/7b1192a032e06a52529573678979da0d31f75a8f/experiments/neighbouring-waits/plan.md) ·
   [rules](plan.md) · [all scores](scores.txt) · [recount](recount.txt).
   **Inconclusive.** The planned gain per neighbouring comparison was
   positive in both panels but missed the May size and consistency criteria.
2. [Mirror plan after the scores](https://github.com/weals-theater/whales2human/blob/9798aab32c8a90c32013b4b6c21c3b0e387440c4/experiments/neighbouring-waits/boundary-plan.md)
   · [mirror and state checks](boundary.txt). Both directions won on
   the pooled eligible pairs. This subset omits many unequal waits.
3. [Restore all strict pairs](https://github.com/weals-theater/whales2human/blob/9281f09fd096f312a22464a53c432f49c49bd2ad/experiments/neighbouring-waits/endpoints-plan.md)
   · [endpoints](endpoints.txt). Restoring excluded pairs reversed the
   May endpoint margin. The proposed common explanation failed its sign rule.
4. [Check that subgroup after seeing the reversal](https://github.com/weals-theater/whales2human/blob/9f742f0115a5d6f99019a968c2d93bc124217bbc/experiments/neighbouring-waits/coverage-plan.md)
   · [coverage](coverage.txt). This is hypothesis generation only.

The first step asks about information within a particular comparison.
Steps 2–4 concern binary marks at chosen times. They cannot replace the
forecast, override its decision, or establish a causal effect. No
significance claims from the repeated analyses.

## What stayed fixed

The wearer label is B, other roles pooled as A. Each B return supplies
an elapsed time since the previous B end. At that duration compare all
waits on that tag still under observation, at their respective clocks.
This exact-time comparison is retrospective. A longer censored wait
can be a comparator. We have no basis for interpreting gaps as silence.

We reused [T-865](../../theories/current/lead-placebo.md) to reconstruct
[T-737](../../theories/current/wearer-join.md). Of 3,933 S19A records, 457
were flagged across tags. Starting from 1,580 candidates we lost 157
without roles, two unknown ends, 363 at duplicate flags, six blocked
origins and 50 without follow-up. The remaining 1,002 waits cover 20 tags
on 14 dates with 79 activity clusters and 959 marked returns. The cue was
present on 262 returns, compared with 135.903 summed risk-set proportions.
The full-data cue coefficient of 0.931412 and held-date gain of 0.065432
nats per event reproduce T-737. All original alternatives stay in the fit.

In May 2018, 758 records supplied 517 candidates. Missing roles removed
243, a flag removed one, own overlap removed one and 14 lacked follow-up.
There were 258 waits on three tags, two dates and 24 clusters, with 248
returns and 53 exposed versus 28.141. Here we transfer both S19A fits
intact. [The original May analysis](../../theories/current/may-wearer-join.md)
used different training folds. We did not reproduce a May fit as a new
test. All recordings have earlier uses.

[Earlier comparisons](../../theories/current/onset-direction.md) changed
eligible alternatives. [Episode restriction](../wearer-onset-direction/README.md)
and the [state forecast](../../theories/failed/earlier-state.md) addressed
related questions. The latter already used adjacent pairs and came to
our attention during the primary implementation. We measure how the same
global log score divides over nested choices, then test the timing
interpretation on both selections. The rule in
[#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914)
concerned counts across fixed windows. Here each event has a different
comparison set.

## Reading the gain

Use the [frozen definitions](plan.md) for chains and their two partitions.
Within each risk set let M be the sum of exponential model scores over
the named members. For event i, its episode C, pair P and risk set S,

`P(i) = M(C)/M(S) × M(P)/M(C) × M(i)/M(P)`.

Take natural logarithms and subtract the baseline from the expanded
model. The program checks this identity on every event and both offsets.
The two finer gains vanish under an artificial cluster-only change.
Every adjacent edge is available once across the two offsets before
follow-up restrictions. Singletons give zero at the last step.

| Local gain per comparison, nats | S19A | S04 |
|---|---:|---:|
| H plus recent A against H | +0.01503 | +0.00708 |
| Only unequal waits with both returns observed | +0.01575 | +0.01029 |
| Drop cues sharing a click within 1 ms | +0.00536 | +0.01026 |
| At least 0.2 s old, with earlier H | +0.01041 | +0.00969 |
| Older flag instead, same earlier H | −0.00637 | −0.00083 |
| Mirrored future flag with earlier H | −0.01046 | −0.00366 |
| Next second instead of last second | −0.00880 | −0.00774 |
| Add past to future | +0.01852 | +0.00241 |
| Add future to past | −0.00532 | −0.01242 |
| Double exposed odds over uniform choices | +0.01682 | +0.00926 |

Future flags are diagnostic. Other whales can also react to B and
comparison clocks can overlap a different return. The screen uses
complete rows. Neither is an online input. The one-second flag includes
a start exactly at the comparison time. A 0.2 s buffer is a timing
sensitivity, without a verified path or response latency.

* Across two partitions, 903 of 1,918 and 230 of 496 decisions had two
  surviving alternatives. The rest were singletons. Of 871 and 223
  strict pairs, 200 and 57 had a cue on just one clock. That clock
  picked the shorter wait 139 and 37 times. These are unequal-return
  subsets. Pairs overlap. None of these fractions measures absolute
  prediction accuracy across animals.
* Seven of twelve S19A dates with ≥10 comparisons gained. Omitting one
  date and refitting left +0.01237 to +0.01869. May ranged from
  −0.00576 to +0.02520 under one-sheet deletion. Removing two contested
  sheets before flags gave +0.00585 and checking three extra views for
  duplicate credit gave +0.00913. The two May dates had opposite signs.
* For disjoint strict edges, at each path prefix compare skipping the last
  edge with taking it and the optimum two vertices back. Keep maximum
  cardinality, then both extreme gains. The range is −0.00793 to +0.04352
  at size 458 and −0.02867 to +0.05197 at size 115. Enumerating attainable
  win/loss counts at those sizes gives short-side accuracy among discordant
  pairs from 61/105 to 87/107, and 11/23 to 27/34. These are sensitivity
  bounds, with no probabilistic coverage guarantee.
* With frozen H probabilities on strict edges, the expected gain from
  doubling the exposed odds is −0.01343 and −0.01504 when H generates
  the choices, +0.01289 and +0.01452 when the tilted model generates
  them. This is an exact score check at fixed covariates. Against equal
  odds, even the best single multiplier in hindsight on all 230 May
  comparisons gives only +0.00972. The fitted history models can exceed
  that ceiling. These calculations give no power estimate for hearing.

## Which end is being tested?

Call the difference in lengths d. Let S0 and L0 be the one-second cue
flags at the actual short and long ends. S− and L− are measured d seconds
before those ends. First use pairs with room for all four windows.

| Selection | Eligible | Short wins/losses at equal elapsed time, S0−L− | Mirror long wins/losses, L0−S− | Both win |
|---|---:|---:|---:|---:|
| 2014–16 | 626 | 85/46 | 142/30 | 23 |
| May | 134 | 14/12 | 20/9 | 4 |
| #1810 | 302 | 44/15 | 55/18 | 8 |

Each cell with a slash reports **two counts**, excluding ties from both.
This mirror deliberately uses unequal elapsed times. Positive values in
both directions are consistent with cues clustering near returns. They
do not demonstrate that the entire gain comes from that mechanism.
On 23 May alone the short margin was negative and the mirror margin zero.

Now keep every strict pair. The net short advantage at equal elapsed
time equals the endpoint difference **plus** the change along the long wait.

`S0 − L− = (S0 − L0) + (L0 − L−)`

| Selection | Pairs | Equal elapsed | Endpoint difference | Change along long wait |
|---|---:|---:|---:|---:|
| 2014–16 | 871 | +78 | −63 | +141 |
| Same REC and Bout at all four B boundaries | 799 | — | −61 | — |
| May | 223 | +17 | +13 | +4 |
| #1810 | 402 | +40 | −14 | +54 |

The REC and Bout diagnostic in [coverage.txt](coverage.txt) checks only
the endpoint contrast. In S19A the endpoint margin stays negative
after the 1 ms screen (−56), the 0.2 s buffer (−50) or requiring both
waits to last at least one second (−65). In May those checks give
+13, +16 and +11. The full May endpoint margin is positive on each date
(+3 and +10), but disjoint maximum matchings allow −7 to +16.

In May the mirror retained 134 pairs with endpoint margin −7 and omitted
89 with margin +20. The dividing line comes from whether there is room
for the fourth window, a condition imposed by the analysis.
In these 89 the short end alone had the cue 22 times and the long end
alone twice. Both dates contribute +10. With one sheet omitted
the margin ranges from +15 to +20. Across maximum disjoint selections
it is +9 to +13 out of 51. The two disputed sheets excluded together
leave 17 versus 3 among 80, and the additional duplicate screen leaves
21 versus 2 among 82. In the comparable 245 earlier pairs the margin
is −7. This is a post-score observation with no independent validation.

On the overlapping [#1810 panel](../before-joining/plan.md) we directly
reproduced 860 events, 419 pairs, 43 forecast disagreements and 13 wins
for state alone. The measured-state analysis retains its original
selection, including sensor gates, count predictor and [t−1,t) endpoints.
For the clock diagnostic only we reduce that count to presence, verify it
at both original clocks and compare the 402 pairs with observed returns.
No motion was imputed at a later point. The remaining 17 lack two
observed returns. This reuses the same DSWP records and cannot serve
as an independent replication.

## Replay

From the repository root with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0
and xlrd 2.0.1. Place the following original files under an external
directory D. The scripts check the file pins. Keep the inputs outside
the checkout. No network calls or manual matches in the calculations.

* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant, [pinned deployment table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  under D/S19A. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma
  et al., Project CETI, [pinned dates table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
  under D/S01. Both use Dominica Sperm Whale Project fieldwork.
* [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
  Gruber and Diamant, DSWP. In D/S04 place the 27 [launch worksheets](../inputs.sha256)
  plus the [three omitted sheets](../sensor-shape.sha256) for duplicate
  screening only. Separate use terms for the external tables are unclear.
  No source rows or audio redistributed.
* To repeat the #1810 checks, [S06](../../SOURCES.md#s06-depth-and-posture),
  Jacobs et al. [v2 CC BY 4.0](https://doi.org/10.17632/msvscjgtfp.2).
  Use the [sensor list](../README.md#state-before-joining) under D/S06
  and [deployment bounds](../behaviour-labels/deployments.csv) as
  D/deployments.csv. Credit T-1632 for bounds, @Takexito, @YevgeniyMovsesov,
  @sergekzhr and @ormeilu for the parent code and checks.

```sh
D=/path/to/inputs
E=experiments/neighbouring-waits
export OPENBLAS_NUM_THREADS=1
python3 -IB "$E/score.py" "$D"
python3 -IB "$E/recount.py" "$D"
python3 -IB "$E/boundary.py" "$D"
python3 -IB "$E/endpoints.py" "$D"
python3 -IB "$E/coverage.py" "$D"
```

Expected outputs in order are [scores](scores.txt), [independent calculation](recount.txt),
[mirror](boundary.txt), [three clocks](endpoints.txt) and [coverage](coverage.txt).
The first two and the last command need no sensors. Roundoff can affect
last digits. The independent Codex implementation reconstructs the primary
tables and folds without importing either parent reader. The two main
log gains and both matching ranges agree to 1e−8. A separate check initially
used the May clock scale for the S19A history terms after loading both
tables, giving +0.01528. Restoring each panel's own scale reproduced
+0.01503408. The main and independent scripts already kept these
separate. This checks computation only.
