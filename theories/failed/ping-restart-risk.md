# T-3040 · Search starts after nominal pulsed sonar arrival

**No forward excess on the scored marks.** Across 20 short-pulse sonar sessions on 11 previously studied Norwegian deployment dates, 73 regular search trains started in the five seconds after a nominal ping arrival. The observed time when a train could start at each pause age gives 75.3 expected. In the five seconds before the nominal arrival there were 64 starts and 71.4 expected. The forward-minus-pre contrast, weighting dates equally, was −0.03 percentage points (phase rotation p = .4988). The planned support rule failed. An effect on actual starts or hearing remains open.

25 December 2026 · @SeiOkami with OpenAI Codex · [#3040](https://github.com/DenisSergeevitch/whales2human/pull/3040) · [Frozen plan](../../experiments/recheck-ping-restart-risk/plan.md), first commit `88ebcc366b61b84b264714079577b62fe8f5312a`.

## What could explain a phase count?

[T-2652](../current/ping-step.md) asked whether starts crowd around scheduled pings and compared the fraction of starts in a six-second phase window with the fraction of a 20-second period covered by that window. A post hoc look at completed 10–20 s gaps found its largest apparent excess. Here the reference directly counts eligible seconds before the next mark is known. Within each session, ten-minute block and elapsed pause-age band, that fraction of eligible time supplies the reference among starts. The five-second pre-arrival window and the silent-pass phase supply two different timing comparisons.

We count the time between released marks that is at least 5 s and less than 60 s past the previous occupied endpoint, within the annotation-bracketed part of the session. The hazard comparison follows the current age of each gap, so a gap can enter the risk set during a phase window. It estimates a phase-specific rate among marks at risk at each instant. It does not estimate a five-second probability for a fixed cohort already at risk at pulse arrival.

## Results

| Arm | Phase | Sessions / dates | Eligible seconds in phase | Starts / expected | Starts per 100 eligible seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Pulsed HPS/MPS | 0 to +5 s | 20 / 11 | 1032.57 | 73 / 75.32 | 7.07 |
| Pulsed HPS/MPS | −5 to 0 s | 20 / 11 | 1070.01 | 64 / 71.40 | 5.98 |
| Silent vessel approach | 0 to +5 s | 10 / 10 | 405.68 | 27 / 38.24 | 6.66 |
| Silent vessel approach | −5 to 0 s | 10 / 10 | 377.13 | 32 / 31.51 | 8.49 |

The pulse arm had 279 starts across 4229.83 eligible seconds in all phases. A uniform five-second phase reference gives 69.75 starts in either window. The within-pause-age and session-time reference gives 75.32 after and 71.40 before. Thus the raw forward count exceeds the uniform reference and falls below the eligible-time reference. The silent arm had 130 starts over 1489.22 s (uniform reference 32.50 in either window). Its forward timing deficit produced an active-minus-silent contrast of +9.20 points on ten paired dates, even though the pulse arm itself had no forward excess. The silent approach came earlier in the exposure order.

On pulse dates the forward and pre-arrival residuals averaged −2.34 and −2.31 points. Omitting one date at a time gave a forward-minus-pre range of −1.89 to +2.47 points. The largest date supplied 64/279 starts and omitting it gave −0.09 points. Restricting to strata with observed eligible time on both sides gave +0.16 points. Offsets of −2, −1, +1 and +2 s gave active contrasts of +1.01, +3.50, −0.07 and +0.45 points. The paired active-minus-silent estimate also changed sign under ±2 s. There was no stable nominal forward concentration. The 10–20 s age band by itself gave 42/39.90 forward and 34/39.57 pre-arrival. This known secondary lead is not the primary result.

For comparison, the original [−1, +5) phase rule on the restricted support in this analysis gives 91/279 versus 83.70 by width, and 31/130 versus 39.00 on the silent approaches. The original #2652 used additional support and continuous sweeps. We did not revise its verdict.

| Deployment date (year and day of year) | Pulse-arm starts, all phases | Pulse-arm forward observed / expected | Pulse-arm pre observed / expected | Pulse-arm contrast (points) | Silent contrast (points) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2016–126 | 64 | 16 / 14.80 | 19 / 18.19 | +0.59 | — |
| 2016–130 | 12 | 0 / 2.78 | 2 / 1.78 | −24.96 | −21.49 |
| 2016–134 | 23 | 6 / 6.31 | 6 / 6.42 | +0.48 | +7.23 |
| 2016–135 | 25 | 8 / 5.24 | 5 / 6.88 | +18.55 | +8.77 |
| 2016–136 | 21 | 7 / 6.85 | 3 / 5.47 | +12.51 | +5.55 |
| 2017–180 | 19 | 4 / 3.93 | 7 / 6.48 | −2.34 | +12.18 |
| 2017–182 | 17 | 5 / 4.35 | 4 / 5.12 | +10.45 | −32.20 |
| 2017–184 | 9 | 2 / 3.41 | 1 / 1.11 | −14.37 | −32.99 |
| 2017–186 | 29 | 5 / 6.73 | 5 / 5.20 | −5.28 | +7.51 |
| 2017–188 | 40 | 13 / 15.86 | 5 / 9.85 | +4.99 | −18.16 |
| 2017–191 | 20 | 7 / 5.07 | 7 / 4.88 | −0.92 | −29.25 |

All 20 listed pulse sessions and ten listed corresponding silent sessions supplied time and starts. Of 445 active and 195 silent gaps intersecting session support, 113 and 46 ended before age 5 s, and 28 and 12 reached age 60 s (earlier eligible seconds could still contribute). Eleven active and one silent endpoint in the age band were competing marks within coverage. The remaining difference between intersecting gaps and starts includes gaps clipped at a session boundary. The input's near-tag history had 25 repeat marks including six conflicting durations, handled by the frozen last-row rule. Final attachment loss in the 2017–182 high-power pass was censored. No active or silent stratum was excluded for containing starts with zero eligible time.

## What remains unknown

The [S299R release](../../SOURCES.md#s299r-regular-search-trains) consists of annotated bouts from Isojunno et al. and the 3S crews. All dates were previously scored in #2652. The tagged animal's annotated activity and simulated travel clock cannot resolve silent intervals hidden by noise, missed starts, or the actual pulse arrival timestamp. The matched baseline uses the tag's preceding marked behavior and session time. Depth or movement during gaps may still differ. The initial strong-pull claim and the detection power of the parent study remain governed by its own analysis. A direct next test would measure ping arrivals on synchronized tag audio and independently label starts under and away from masking, then preregister a date-grouped risk-set test for the targeted effect and time scale.

## Replay

Use the original CSV linked in [SOURCES.md](../../SOURCES.md#s299r-regular-search-trains). Both implementations verify SHA-256. The scorer uses cumulative interval measures and the independent checker directly clips each gap against the phase windows and independently partitions sessions and ages. The checker compares all date-level counts and seconds, primary contrasts and leave-one-date-out estimates at the five offsets. It agreed to a maximum absolute difference of `3.41e-13`. The optional `--private-cases` file has endpoint locators and all forward-window misses and must remain private.

```sh
python -I experiments/recheck-ping-restart-risk/score.py Supplement_data.csv > score.json
python -I experiments/recheck-ping-restart-risk/check.py Supplement_data.csv --against score.json
```
