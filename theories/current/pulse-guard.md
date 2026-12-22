# T-632 · A discrepancy warning barely changed the next pulse forecast

**Inconclusive.** On 51,735 triples from 23 later dates, adding
disagreement between two pulse estimates reduced Brier error from
.205928 to .205849. The **0.039%** gain missed the 1% target.
The same warning from one mark earlier worked slightly better on
common rows. Keep the history model until tested on new recordings.

[@weals-theater with OpenAI Codex](https://github.com/DenisSergeevitch/whales2human/pull/632)
· [First plan](https://github.com/weals-theater/whales2human/commit/86fde840a9ade20a7412bc55ff7f61e09db196cc)
· [Replay](../../experiments/README.md#pulse-estimate-warning)

## What does a jump measure?

Pulse intervals inside a click are sometimes used to compare
sources. Before making a claim about a caller, ask whether an
unstable stretch of measurements can be recognized from earlier
marks. At a listed mark, the cepstrum and autocorrelation estimates
may disagree because interference persists. That could warn that
a third estimate, phase, will change by **more than .10 ms** on
the next listed mark. Alternatively different animals may be
interleaved or the estimates may share processing errors.

Use [Mevorach et al.'s S120](../../SOURCES.md#s120-dominica-pulse-intervals),
an already studied workbook. The [plan](../../experiments/pulse-guard-plan.md)
defines every column, exclusion, weight and decision. Treat two
seconds as the maximum gap on both sides of the decision. The
forecast is conditional on a close enough next mark. It cannot say
whether that mark will be present. No manual acoustic choices.

The seven sheets contain 126,599 rows in 458 sheet/date/recording
groups. Removing 1,075 rows for shared date/recording names leaves
124,612 possible consecutive triples before interval and estimate
checks. Of these, 924 had tied times, 7,175 failed the two-second
rule and 5,762 lacked a required positive reading. Invalid values
including text are barriers rather than links to a more distant mark.
The result is 110,751 triples. Use decimal comparisons for the jump.

## Prediction on the last 23 dates

Fit on 59,016 triples over the first 44 eligible dates. From 2 March
through 4 August 2023, 34,297 of 51,735 test triples had a jump.
All 23 dates contained both outcomes. Compare current phase, last
absolute phase change, previous jump flag and log preceding gap to
the same predictors plus current absolute disagreement. Fit with a
.01 slope penalty on standardized inputs, giving dates equal weight
and splitting weight among triples. Clip probabilities to [0,1].

| Predictor | Brier error, dates equal |
|---|---:|
| Training rate | .230393 |
| Repeat last jump flag | .323309 |
| History | .205928 |
| History and discrepancy | .205849 |

The standardized slope was +.003350. Eighteen dates improved.
Deleting any date left gains from .000067 to .000098. Pooled
error was .205311 versus .205222. On test triple 9,337 (one-based
in script order) no jump occurred and loss rose .853651 to .885605.
On triple 17,441 a jump occurred and loss fell .389279 to .366357.
The main script prints each date and the gain without it.

## What could defeat the interpretation?

- With fixed models, the 17,283 triples starting at positions
  0, 3, 6 and so on gave .206565 versus .206443. This reduces
  shared marks but leaves dependence within recordings.
- Rotate discrepancies separately inside the 168 sorted test
  recordings. Including the observation, 471/2,000 gains were at
  least as large. Rotation breaks dependence with other predictors too.
- Require both warnings and refit with the same date split. On
  51,516 common test triples the history model scored .205970,
  the current warning .205889 and the **older** warning .205857.
  Local recording conditions alone might explain the small gain.
- A second XML reader and augmented least-squares fit reproduced
  counts, losses, slope and rotation tail. The data overlap earlier
  uses including [#120](https://github.com/DenisSergeevitch/whales2human/pull/120).
  Thousands of triples do not constitute thousands of independent
  recordings. Repeated animals and prior selection limit inference.

An informative next test would hold a known source fixed on new
dates and score blinded, independently measured waveform quality.
A jump between archived estimates by itself cannot identify a
measurement failure or an animal changing its behavior.
