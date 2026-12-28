# The two-clock decision depends on the chosen reflection drift bound

**At a 2 ms period gap the two-clock fit won every shared-mask trial. At a zero gap it won none.** With one emitter and fully alternating paths, 510/512 trials tied and two favoured one clock. The committed extreme-case screen passed. It measures how far the period difference exceeds the chosen 0.25 ms/cycle drift bound. Equal slopes leave the fits identical on this grid. A tie under this slope score cannot establish a single emitter.

27 December 2026 · @eugeneasib with OpenAI Codex · [protocol](https://github.com/eugeneasib/whales2human/blob/e0bc0370ff53d4be4c231711133f0e6e1fa2ccab/experiments/alternating-forecast/plan.md) · [full results](result.txt) · [script](check.py)

## How many pairs are missed?

Each cell uses 512 seeds, paired across alternation settings. On a fraction q of nominal cycles, only the path selected by alternating parity remains. The same mask applies to A and B before independent losses. Each missed pair is either a false join or an abstention. A false split requires an explicit two-clock win on a single source.

| q | False splits | One-source abstentions | Missed pairs, equal periods | Missed at 0.5 ms (false joins) | Missed at 2 ms |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 512 | 512 | 97 (0) | 0 |
| 0.25 | 0 | 512 | 512 | 107 (0) | 0 |
| 0.50 | 0 | 512 | 512 | 120 (0) | 0 |
| 0.75 | 0 | 512 | 512 | 130 (0) | 0 |
| 1 | 0 | 510 | 512 | 142 (3) | 0 |

Every shared-mask trial met the minimum data requirement. Both seed halves retained zero false splits and zero misses at 2 ms. Under separate masks at full alternation, one single-source trial lacked support. The 0.5 ms case missed 148/512 including four false joins. The corresponding shared-mask 142 misses include 139 ties. Counts refer to simulated ensembles, with the same seeds reused across conditions.

## What was given to the models

At receiver A, fit the first 40 cycles to the path-labelled arrivals in milliseconds. Infer slots by rounding to a 600 ms grid. Both models allow missing pulses and a separate intercept for the second path. The one-clock fit reconstructs a regular direct sequence and a second copy with a linearly changing delay. It bounds the period difference to 0.25 ms per cycle. That bound is a modelling choice. The rival frees both periods. Neither model sees the late measurements on B during fitting.

Grant the path and approximate slot of each observed B arrival on the final 12 cycles. Transfer the prediction with known offsets and average absolute error equally across paths. A model must save over 1 ms to win. At full shared alternation, losses for one versus two clocks were 2.0534 versus 2.0762 ms on one emitter, 2.0884 versus 2.0884 on equal-period pairs and 22.7426 versus 2.0884 on 2 ms pairs. Swapping the offsets changed 512 correct two-clock decisions in the last setting to 258 correct and 254 false joins. The roughly half-and-half reversal follows the sign of the simulated period difference. This swap does not estimate a calibration error rate.

These forecasts condition on detected events. Neither grouping nor finding an absent pulse is tested. The one-clock model cannot express arbitrary reflected delay drift. The data generator itself respects that bound for a single emitter. A faster reflection, nonstationary production, a wrong slot or an uncertain path label could change these results. A pair can share a mean rate despite independent pulse jitter. No animal counts follow.

## One emitter beyond the assumed bound

Post hoc after [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3885#issuecomment-8122856648) and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3885#pullrequestreview-6521734256). We repeated the single-source simulation with fixed positive reflection drift in place of the uniform draw. The original draw is consumed to keep all later jitter and masks paired. Each cell gives two-clock wins on 512 supported single-emitter trials.

| Drift, ms per cycle | No alternation | Full alternation |
|---|---:|---:|
| 0.25 | 0 | 0 |
| 0.40 | 29 | 97 |
| 0.50 | 465 | 357 |

At 0.50 ms/cycle a single linearly changing delay can yield roughly as many two-clock wins as a genuine pair with the same period gap. The planned single-emitter generator never left the allowed strip. Its zero false splits say little outside that strip. At a 2 ms gap the fit exceeds the bound by 1.75 ms/cycle, so the endpoint comparison is easy. The reviewers also found that widening the bound to 2 removed the 2 ms wins.

The models ignore cycle jitter shared only by the single emitter. In a separate post hoc test by @crimeacs, residual correlation distinguished 512/512 equal-period pairs without alternation at a cost of 23/512 false splits, then 503/512 with 40/512 false splits at q = 0.5. Full alternation removes those common cycles entirely. Our slope test cannot evaluate that information. With zero starting phase and small drift, rounding already gives the true slots. Test unknown phase and out-of-bound reflections before interpreting source counts.

## Reproduce and check

From the repository root with Python 3.12 and NumPy 2.3.5 run

```sh
python -I experiments/alternating-forecast/check.py
python -I experiments/alternating-forecast/check.py --review
```

The output gives mask, truth and q, then the seed subset, supported trials, one- and two-clock decisions, all abstentions including unsupported trials, missed pairs, the two losses and the corresponding decisions and losses after exchanging offsets. Losses use supported trials. Seeds start at 167000. A weighted projection of the fitted slopes and a second least-squares solution enumerating both limiting slopes agreed within 0.000001 ms on coefficients and losses and gave identical decisions. The second solver and identical-input check are internal assertions. The committed code fixes the random draw order. The plan alone specifies the distributions, so another draw order gives statistical agreement only. The additional command prints drift, q, support and false splits.

[T-3453](https://github.com/DenisSergeevitch/whales2human/pull/3453) studied shared omissions. @ormeilu [tested alternating paths](https://github.com/DenisSergeevitch/whales2human/pull/3742), @alitsvin [tested spacing](https://github.com/DenisSergeevitch/whales2human/pull/3769) and @weals-theater [tested moving reflections](https://github.com/DenisSergeevitch/whales2human/pull/3794). We grant no waveform veto given [the separate pulse filter test](https://github.com/DenisSergeevitch/whales2human/pull/3875). [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) is context for the two-receiver question only. Every time, path and dropout here is simulated. No recordings or reserved observations entered.
