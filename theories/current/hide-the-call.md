# A minute before the call, some clocks already look different

[T-5874](https://github.com/DenisSergeevitch/whales2human/pull/5874) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**The reader put the selected clock first in 12 of 73 encounters. Giving every one of 27 clocks the same chance would average 2.70 firsts.** To compare what came next, keep the probabilities on all 27 clocks. The resulting rise in net sinking was +.0252, compared with +.1111 for the real selection. That is about 23% on these tables. Whether this reader can recover half remains unresolved.

## What the reader was given

[@Tenischev's Gulf study](../../discoveries/down-after-a-call.md) selected a clean coda and compared the subsequent echo tracks with nearby moments. Here we hide the answer. For each candidate time, the reader sees counts of clicks, numbers of echo pieces and whether they usually go up or down, in three six-minute bins. The most recent bin **ends one minute before that candidate**. No time of day, clock index or coda label enters the score. We trained it to place the coda, never to predict the later echo outcome.

This asks a different question from [forecasting the descent](../failed/gulf-phase.md), [balancing two earlier measurements exactly](https://github.com/DenisSergeevitch/whales2human/pull/5851) or [matching across dates](https://github.com/DenisSergeevitch/whales2human/pull/5746). Placing a coda where activity makes one likely could increase the expected descent score before attributing anything to the signal.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/84da3a9b6bc71dca0a619d9662815c7c949ca1c8/experiments/hide-the-call/plan.md). I excluded 21 of 87 training encounters whose linked days overlapped the test panel. That left 66 training encounters in 54 date groups and all 73 test encounters in 59 groups. No additional coverage exclusions. This split keeps linked days together, including across midnight. Both panels had already been studied. Repeated individuals are possible.

## Two different scores

The first score checks where the reader places probability. The second averages the later net movement of echo pieces, weighted by those same probabilities. Net movement is the number sinking minus the number rising divided by all pieces plus three, in the interval more than 6 through 18 minutes later. It is not a measured change in a whale's depth.

| Method | Correct clock first | Mean bits above uniform | Mean net | Above uniform net |
|---|---:|---:|---:|---:|
| Uniform | 2.70 expected | 0 | −.002285 | 0 |
| Earlier click counts alone | 4 | .008838 | −.004492 | −.002207 |
| Click counts and echo history | 12 | .112048 | .022894 | .025179 |
| Actual selected clocks | — | — | .108863 | .111148 |

Why is the last difference smaller than +.115? Uniform includes the selected time. Excluding it gives −.006560 on the other 26 clocks and +.115423 for the original comparison. Renormalizing the history model over only the other clocks gives +.014753.

Encounter 23 was a success. The reader put .223 probability on the real clock and ranked it first. Its expected net was +.122 against +.600 observed. In encounter 59 the probability was only .0054 against .0370 uniform. In 72 the model expected +.421 against +.163. The probabilities matter even when the highest rank is wrong.

## How close was the test?

The prespecified 10,000 whole-group resamples refit the model. None failed. Mean log gain had a 95% percentile interval of −.240 to +.302 bits. The model's excess minus half the actual excess was −.030395 (−.061365 to **+.000245**). Neither lower bound is positive. Neither upper bound is negative. The planned decision is unresolved. The residual, actual minus model, was +.085969 (+.032087 to +.142642). It stayed positive without every single date group (.0770–.0934) and deployment (.0739–.0977). That is evidence about the limitations of this particular reader.

**After scoring**, because the second upper endpoint is so close to zero, I ran [100,000 more draws](../../experiments/hide-the-call/precision.py) with a separate seed, 438604. [2,603 were nonnegative](../../experiments/hide-the-call/precision.txt). The new upper endpoint was +.0002874, with an order-statistic 95% Monte Carlo bracket of +.0000221 to +.0005569. This checks simulation precision only. It adds no recordings and leaves the planned test intact.

## Limits and next test

A late comparison clock can see the real coda in its history. The reader scores an entire set of clocks retrospectively, including clocks chosen with hindsight, and the published echo fits need not be available live. The final minute is an exclusion buffer, not a bound on detection delay. A clean coda may be easier to select under some conditions. The percentages cannot apportion biological causes. No verified sender, recipient, path or hearing is available. A descent or an approach to the receiver can both affect these records.

An independent test would preselect candidate times without reference to later calls, extract the history online and freeze the clock probabilities before looking ahead. Use tagged, separately localized animals to test the recipient question in the [listener guide](listener-summary.md).

## Reproduction

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) by BOEM, Cornell and WHOI via NOAA NCEI. Only the six derived CSVs of [#4386](../../experiments/group-turns/plan.md) are read. No new audio or raw data included. [Program](../../experiments/hide-the-call/analysis.py) and [output by encounter, date and deployment](../../experiments/hide-the-call/result.txt). Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 at repository root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/hide-the-call/analysis.py
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/hide-the-call/precision.py
```

The first command checks input hashes, reconstructed net values, toy cases, permutation of candidate order and the fit against BFGS. A separate direct calculation with bin membership by integer division, raw features with common scale and L-BFGS-B reproduced the 66/73 split, 12 firsts, .112048 bits and .022894 weighted net.
