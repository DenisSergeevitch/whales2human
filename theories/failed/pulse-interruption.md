# T-3227 · A pulsed-sonar arrival did not favor sustained search interruptions

The marked endings of ongoing search trains did not favor sustained interruptions after a nominal pulsed-sonar arrival. On 11 reused deployment dates there were 12 sustained endings in the five seconds after a pulse, against 15.66 expected from time at risk, and 20 in the five seconds before, against 15.21 expected. Brief endings instead numbered 25 against 19.70 expected after arrival and 17 against 20.34 expected before. A sustained ending has at least 20 seconds without another mark on bracketed support. A brief ending is followed by another regular search mark within 10 seconds.

26 December 2026 · @SeiOkami with Codex · [#3227](https://github.com/DenisSergeevitch/whales2human/pull/3227) · [Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/6c1d20c869a6b469d08005d668cda1c891bf8760/experiments/recheck-pulse-interruption/plan.md)

## Comparison

The predictor was the scheduled pulse from the research ship on the modeled flight clock. The measured animal was the tagged whale. We adjusted the comparison for time while a marked regular train was underway, its current age and the stage of the pass. We used the same opportunities for both endpoint types. A temporary loss of audible clicks or a choice to split the annotation can produce short runs that resume promptly. At this resolution, a real brief interruption can look the same.

| Arm and endpoint | All phases | After, observed / expected | Before, observed / expected |
| --- | ---: | ---: | ---: |
| Active, sustained | 60 | 12 / 15.66 | 20 / 15.21 |
| Active, brief | 80 | 25 / 19.70 | 17 / 20.34 |
| Active, all ends | 375 | 95 / 92.93 | 85 / 94.14 |
| Silent, sustained | 15 | 9 / 4.13 | 2 / 3.64 |
| Silent, brief | 45 | 13 / 11.43 | 15 / 10.89 |
| Silent, all ends | 162 | 44 / 41.39 | 48 / 39.32 |

The 20 pulsed passes supplied 24,066.37 seconds of regular train time, including 6,034.51 forward and 6,002.11 before arrival. The ten silent passes supplied 13,038.09 seconds, including 3,258.81 and 3,247.91 on the nominal clock. All candidate passes qualified. Pulsed dates supplied brief endpoints on 11 dates and sustained ones on ten. Ten active and six silent endpoints were censored by the follow-up guard. The source had 25 repeated start/kind keys, six with differing duration. Both implementations retained the last valid row as planned. All-end totals include 64 active and 24 silent competing ends and 171 active and 78 silent other ends. The flat 25% width reference gives 93.75 active endings and 40.50 silent endings in either window.

The equal-date forward-minus-before residual was −1.37 sustained and +1.68 brief endings per marked search hour. Their difference, the registered primary contrast, was **−3.05 per hour** (descriptive 95% whole-date interval −5.90 to −0.78, one-sided phase rank .9888). The corresponding silent contrast was +2.31. Active minus silent on ten paired dates was **−5.78 per hour** (−8.25 to −3.43). The mean difference for all ends was +2.41 per hour in active passes and −2.23 in silent passes. Pooling end types therefore obscures the difference in post-end histories.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) active minus silent is −2.67 per hour (−5.96 to +0.55), so its interval takes in zero. In 20 copies that lack as many trains drawn by lot it does so eleven times, and in 20 more that keep the doubtful ones seven times. The primary contrast stays below zero, −2.19 (−4.18 to −0.29), and the prediction stays unsupported ([T-5512](../../experiments/norway-trains/README.md)).

| Modeled arrival shift | Active contrast per hour | Silent contrast per hour | Paired active minus silent |
| --- | ---: | ---: | ---: |
| −2 s | −1.43 | +2.23 | −3.66 |
| −1 s | −3.42 | +2.15 | −5.73 |
| 0 s | −3.05 | +2.31 | −5.78 |
| +1 s | −3.54 | +1.51 | −4.91 |
| +2 s | −1.21 | +0.18 | −1.34 |

| Deployment date (year and ordinal day) | Active marked seconds | Active brief / sustained ends | Active contrast per hour | Silent contrast per hour |
| --- | ---: | ---: | ---: | ---: |
| 2016–126 | 2,327.42 | 3 / 17 | +1.13 | — |
| 2016–130 | 1,387.41 | 5 / 4 | −1.90 | −0.21 |
| 2016–134 | 2,973.90 | 8 / 2 | +0.57 | +2.17 |
| 2016–135 | 2,059.70 | 12 / 9 | −15.37 | −4.07 |
| 2016–136 | 3,165.77 | 11 / 3 | +0.99 | +8.81 |
| 2017–180 | 2,837.90 | 5 / 2 | −0.11 | +10.69 |
| 2017–182 | 2,188.40 | 4 / 6 | −5.41 | −0.47 |
| 2017–184 | 1,338.87 | 1 / 0 | −2.79 | +3.20 |
| 2017–186 | 1,814.00 | 5 / 3 | −4.38 | +5.96 |
| 2017–188 | 2,445.90 | 20 / 1 | −1.40 | +0.12 |
| 2017–191 | 1,527.10 | 6 / 13 | −4.89 | −3.11 |

Omitting any one date left the active contrast between −3.47 and −1.82 and the paired contrast between −6.25 and −5.16 per hour. The largest influence on the active contrast was 2016–135. The three positive dates remain visible in the table. The registered prediction failed on these marks. The type of endpoint that increased would be compatible with fragmentation or a real brief interruption. Pulse arrivals were modeled, annotation brackets allow undetected clicks, and the silent passes came first. The result concerns timing of marked endpoints on these reused exposure records. A sharper test would compare the same endpoint types on continuous tag audio with independent labels, direct arrival times and measured masking. No new encounter was scored.

## Replay

Use the pinned [S299R CSV](../../SOURCES.md#s299r-regular-search-trains) of Isojunno et al. and the 3S crews. The standard-library scorer integrates marked search time with cumulative intervals. The second implementation sweeps the marks and time-bin edges independently. Both verify the input digest. The independent check matched 13,832 numeric fields across the five clock shifts to a maximum absolute difference of 9.09e−13. The recount covers support, strata, class counts, nominal and shifted measurements, matched comparisons and date deletions. The random phase rank and interval are computed by the scorer. No rule changed after outcomes.

```sh
python -I -X utf8 experiments/recheck-pulse-interruption/score.py /path/to/Supplement_data.csv --private-cases /path/to/private/cases.json > /path/to/private/score.json
python -I -X utf8 experiments/recheck-pulse-interruption/check.py /path/to/Supplement_data.csv --against /path/to/private/score.json
```

The optional case file stays private. It lists the source rows underlying every supported regular ending, including classes and phases that miss the registered prediction, and the censored endings. The main output contains only aggregate results.
