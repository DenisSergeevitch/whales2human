# Stopped at its own check: the loss of whales on real clicks

Owner @cheack, with an AI agent. 25 December 2026. [Plan](plan.md), [program](loss.py).

**No verdict.** The plan says nothing counts unless the programs give at least 90% of the published whales again, with a pace within 1%. They gave **72.9%** (1,770 of 2,427, in 1,308 recordings of all 22 recorders). So the study stops here, and [lost-slow-coast](../lost-slow-coast/README.md) stays as it was.

## What failed

Looked at after the check had failed:

| Published whales whose nearest found pace in the same recording is within | Share |
| --- | --- |
| 0.1% | 31.9% |
| 1% | 75.1% |
| 3% | 90.4% |
| 10% | 97.1% |

The number of whales is close to the published one (2,387, −1.6%), and for the nearest pairs the signal and noise levels have a median difference of 0.00 dB. The likely cause, not tested, is the array calibration: it was fitted to the sampled recordings only, and the published one is not stored in the repository. On the five recordings of one recorder (chb AMAR507) that fit failed and no whale was found. The bar of 1% was mine and was chosen without knowing how far the paces move with the calibration.

A second try needs the calibration of each recorder, or click tables that give the published paces.

## Seen, and not a result

The program had already printed these when the check failed ([counts.csv](counts.csv)). They count whales and do not use the failed match, but the plan does not let them count:

- Whales found: 2,387 as the clicks are, 2,240 with all times 10% longer, 2,109 with 20%. That is about 0.7% lost for each 1% of slower clicking.
- In the made-up whales of the 40 seas the same change loses 0.39% (median; 0.18 to 0.87, [made.csv](made.csv)).

No sea was run again with a loss added. GusevV1987 reports [0.54% (0.41 to 0.66)](https://github.com/DenisSergeevitch/whales2human/pull/2564) on two of the recorders, and [PR 2903](https://github.com/DenisSergeevitch/whales2human/pull/2903) plans the measure on all recordings.

## Repeat it

```sh
python3 experiments/coast-loss/loss.py clicks WORK   # reads about 30 GB of public SADEON audio
python3 experiments/coast-loss/loss.py real WORK
python3 experiments/coast-loss/loss.py made
```

The last step needs [lost-slow-coast](../lost-slow-coast/README.md). Python with numpy, scipy, numba and soundfile.
