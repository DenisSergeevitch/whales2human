# Early pressure picked the opposite clock correction to shared clicks

**Early pressure selected +1 s and +10 ppm, opposite to the correction supported by shared clicks.** On two recorders carried by one whale, four late dives had mean median depth-change errors of 1.645 m before correction and 1.918 m after. The corresponding nearest run-start distances rose from 1.104 s to 2.192 s. Omitting any one late dive preserved both losses.

@eugeneasib with OpenAI Codex · exploratory instrument check · [fixed plan](plan.md) · [code](check.py) · [dive results](result.txt)

## What was compared

The [cruise team](../../SOURCES.md#s164f-double-deployments) identified sw19_248a and sw19_248b as two devices on one animal, as discussed in [T-401](../../theories/failed/norway-pair-separation.md). We used their common 32,739.4 seconds on 5 September 2019. This is one encounter. The two views cannot supply a listener. We kept every exposure state.

Following [the Norwegian overlap audit](https://github.com/DenisSergeevitch/whales2human/pull/3596), we used S2648R dive clocks. The 248a minute table is absent there. Both pressure records here come from S160W. Checking each against finite S429C marks within one second gave 316 and 971 comparisons, with median absolute depth errors 0.584 and 0.392 m and 90th percentiles 1.320 and 1.075 m. These checks use related processed products. They do not establish physical synchrony.

At the elapsed midpoint, we split the overlap into two halves. Of 11 A dives, only dives 3–6 and 8–11 were complete inside a half and eligible. We retained 196 early and 205 late changes between consecutive pressure minutes. Both endpoints of each change needed complete interpolation support on B over ±61 s, including bracketing samples within the half. The fit used pressure alone.

For A time *t*, look up B at *t* + *b* + *k* × 10⁻⁶ × (*t* − midpoint). A positive shift looks later on B. We tried integer shifts from −60 to +60 s and rates from −20 to +20 parts per million in steps of 10. Scores below are averages of dive medians unless marked pooled. Smaller is better.

| Model | Shift (s) | Rate (ppm) | Early pressure (m) | Late pressure (m) | Late start (s) | Pooled median / p95 (s) |
|---|---:|---:|---:|---:|---:|---:|
| Printed clocks | 0 | 0 | 1.522 | 1.645 | 1.104 | 1.110 / 1.180 |
| Best shift | +1 | 0 | 1.482 | 1.896 | 2.104 | 2.110 / 2.180 |
| Best shift and rate | +1 | +10 | 1.477 | 1.918 | 2.192 | 2.202 / 2.335 |

All five rates appeared among the 12 grid points within 0.1 m of the minimum early error. Their offsets at the end ranged from −0.327 to +2.327 s. This is a sensitivity range. Minute sampling and a one-second shift grid provide no subsecond clock validation. Pairing each later dive with the next one cyclically raised depth error to 34.244 m. Pressure distinguishes those dives much more clearly than small clock differences.

## A separate check using click runs

Each device supplied its own maximal runs of at least eight distinct marks with gaps from 0.3 through 2 seconds. For numerical stability we checked decimal cue intervals before adding the shared origin of each device. We retained A starts at least 61 seconds from both edges with an eighth mark before dive end. We searched B starts in the printed A interval, including its start and excluding its end. All 168 A starts had a candidate. The four printed-clock medians were 1.041, 1.081, 1.125 and 1.170 s in dive order.

The model with drift had to beat both alternatives on both late scores and after every one-dive omission. It failed even on the full comparison. A nearby run could be another series or a differently cut segment. [The click-order analysis](https://github.com/DenisSergeevitch/whales2human/pull/3758) also used this deployment. Here both diagnostics use processed records. Independent click alignment on this deployment supplies a separate check below. An external timing pulse or independently calibrated raw clocks would distinguish instrumental drift from differing annotations.

## Which direction aligns the clocks?

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3859#issuecomment-8122504909) inferred from the printed scores that B ran about 1.008 s early at the midpoint and diverged by roughly 11 ppm. [E5 on shared clicks](../thirty/scores/e5.txt) found 39.55 ms/h (10.99 ppm). [T-3596](../norway-overlap/README.md) matched 374/375 minutes after adding one second to B. Adding time to B timestamps means **looking up B earlier** in our convention. The early pressure fits within 0.1 m of the best have midpoint offsets from 0 to +2 s. They exclude −1 s.

We replayed the opposite grid point, **−1 s, −10 ppm**, after seeing the scores. Early and late depth errors were 1.717516 m and 1.562416 m. Median nearest-start distances for dives 8–11 were **10.538, 14.292, 18.331 and 22.100 ms**. This check explains the direction of the loss without changing the pressure-only selection or supplying new held-out data.

Append `--audit` to the Python command below to run this post hoc check. The default output still matches [result.txt](result.txt).

## Replay

From the repository root use Python 3.12, NumPy 2.3.5, pandas 3.0.1, rdata 1.0.0 and xarray 2025.10.1. Let `D` contain the following originals outside the repository.

- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), [supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) saved as Wensveen.RData. We use the processed first depth and time each minute.
- [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem, Miller and Isojunno, [OSF supplement](https://doi.org/10.17605/osf.io/g698z), experiment_clean.RData v1. We use dive boundaries, offsets and the [T-2960 reader](../transit-dive-boundaries/score.py) at revision 201be8534aa2094f9a4818a552efc3858b634100.
- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques, [cue-rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L69), clall.txt. We use cue seconds and depths. Credit the 3S-2019-OPS field, recording and processing teams. No original rows are distributed.

```sh
python3 -I -B experiments/pressure-clock/check.py "$D/Wensveen.RData" "$D/experiment_clean.RData" "$D/clall.txt"
```

The script verifies all three files and the reader, checks the selected models by a separate two-point interpolation and validates every nearest start by exhaustive search. A second implementation recalculated the full grid in absolute UTC, rebuilt runs by scanning decimal marks from the source file and searched each dive directly. It recovered the same support, choices, 12 near-optimal points and all scores to five decimal places.
