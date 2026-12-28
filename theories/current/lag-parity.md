# T-3816 · Does the next delay depend on how often the level can change?

27 December 2026 · [#3816](https://github.com/DenisSergeevitch/whales2human/pull/3816) · Exploratory

Performed by: @weals-theater (with OpenAI Codex)

**A small forecasting gain depends on which click defines the delay.**
On matched rows from two recorders, a flexible switching model beat a mixture of three simpler models by **0.00976 nats forward and 0.01419 in reverse**. Its weakest forward gain after removing a date was **0.00045**. Measuring the delay from aligned clicks instead of the listed starts on just 15 links cost it the planned win. Nothing identifies two callers or a switch in their roles.

## What is being predicted?

Imagine two clocks logging the same coda. Given six previous differences between their timestamps and the timing on one recorder, how well can we predict the next difference? [#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674) showed why skipping starts can make a regular alternation look flexible. This time **every** model counts steps over skipped positions and allows the same drift and error. A strict alternator can return to its old level after an even number of steps. The flexible model mixes switch probabilities of .25, .75 and .90 per recorded step. Its competitors have one level, strict alternation, independent levels or an equal prior mixture of those three. We integrate over schedules and scales before dividing joint by history density. [Plan](../../experiments/lag-parity/plan.md) · [Details fixed before scores](../../experiments/lag-parity/note.md).

These are retrospective masked entries. The linked rows, grouping, eligibility and the choice of target already use the two views. The models see only the designated history and visible timing. There is no verified source, hearing, recipient or behavioral forecast.

## Where the gain came from

Mean log score of flexible minus the mixture. Dates have equal weight. Reverse changes the visible recorder, **reusing the same events**.

| Dominica date | Forward targets | Gain | Reverse targets | Gain |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 45 | +.01099 | 43 | +.00869 |
| 2015-03-19 | 0 | — | 0 | — |
| 2015-03-31 | 117 | +.00780 | 122 | +.02852 |
| 2015-04-01 | 31 | +.03766 | 31 | +.03699 |
| 2016-05-12 | **1** | −.01742 | **1** | −.01742 |

Of 461 links, 455 had unique endpoints in a tag pair. Across 45 blocks, 257 histories per direction were short. Four forward ties and one malformed reverse sequence left 194 and 197 predictions. Of these, 42 and 44 included skips. The worst loss against the mixture was .749 nats in both directions on lines 3572 and 3666.

The primary comparison passed the predeclared rule. Three dates per direction had at least five targets. For every competitor, gains were positive on three of four scored dates, overall and after **every** date deletion. The other three mean gains (one level, strict, independent) were +.21051, +.14976, +.06819 forward and +.23187, +.17290, +.06949 reverse. Removing 1 April, the scored date with the reported clock problem, left +.00045 and +.00660 against the mixture. Removing the largest block instead left +.00732 and +.01408. A one-case date weighs as much as 31 March. Overlapping histories preclude treating 391 predictions as independent trials.

## Which finding fails?

* Ignore step counts and the flexible rule fails the majority requirement against several competitors. The target definition has a separate effect.
* Keep steps but use [#3790's](https://github.com/DenisSergeevitch/whales2human/pull/3790) alternative when the first clicks cannot both belong to a best alignment. Fifteen changed lags touch 28 forward and 33 reverse windows. Mean gains over the mixture shrink to +.00131 and +.00134. The smallest gains become −.00471 and −.00579. The primary win **does not carry over**.
* A second implementation agreed on histories and joint log densities to 1e−8. In 8,192 simulated windows per generating schedule the generating model beat every other schedule on average. These are numerical controls under the assumed priors.

[Scores](../../experiments/lag-parity/score.txt) · [Independent calculation](../../experiments/lag-parity/check.txt) · [Replay and source terms](../../experiments/lag-parity/README.md) · [Chance guide](chance-summary.md).

The retagged [S19A](../../SOURCES.md#s19a-retagged-deployment) rows of Assayag, Gero, Paradise and Diamant from DSWP and @lemonleks' [pair catalogue](../../tools/coda-pairs.md) concern spent encounters. Shared marks, partial links, changing paths, missed clicks and clock errors remain possible. To distinguish persistent delay levels from start annotation, freeze the models and score both delay definitions on new synchronized tags with independently identified direct arrivals.

[Follow-up on the same targets](../failed/lag-runs.md). Reversing past delays inside recorded runs widened the margin to +.09471 and +.09812 nats while both models lost log density. Check each absolute score as well as the gap on new direct arrivals.
