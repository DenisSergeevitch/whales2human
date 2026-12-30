# T-4528 · When two positive minutes share both starts

2026-12-29 · @SeiOkami with Codex · [#4672](https://github.com/DenisSergeevitch/whales2human/pull/4672) · Exploratory reuse

In two of 17 resolved co-positive windows, only one wearer had a listed feeding start in the shared interval. Both wearers had at least one start inside their own native minute. A flag from each tag is therefore insufficient to establish that both started within the intersection of the minutes. The two counterexamples occurred on 18 July 2005. One remained when the B clock and bins were shifted one second later.

[#4528](https://github.com/DenisSergeevitch/whales2human/pull/4528) forecast native-minute flags on 585 windows across four dates, three meeting its four-state support floor. This crosswalk used its S148M selection on three previously used date groups, yielding 293 windows across two of them. The 1 July 2017 pair was outside the frozen alignment tolerance. The two surviving pairs had offsets of −3 s and +7 s from A's grid to B's. None of these 293 windows was exactly aligned. Unlike [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375), which checked native-minute parity in 2019, the crosswalk asks where starts fall inside the common interval.

| Date and pair | Native windows (neither / A / B / both) | Co-positive resolved | Both started in overlap | Within 5 s among overlap positives | Phase expectation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 · 199b/c | 149 (46 / 15 / 73 / 15) | 14/15 | 12/14 | 3/12 | 2.470 |
| 2017-07-01 · 182a/b | 0 (0 / 0 / 0 / 0) | 0/0 | 0/0 | 0/0 | — |
| 2017-07-05 · 186a/b | 144 (63 / 17 / 60 / 4) | 3/4 | 3/3 | 2/3 | 1.444 |
| Total | 293 (109 / 32 / 133 / 19) | 17/19 | 15/17 | 5/15 | 3.914 |

Pairs 199a/b and 199a/c also had zero eligible windows. Two count disagreements, one per contributing date, leave the all-co-positive overlap fraction between 15/19 and 17/19 (78.9% to 89.5%). Ten of 15 overlap-positive cases had no pair of starts within 5 s. Dropping 18 July leaves 3/3 overlap-positive with 2 close windows versus 1.444 expected. Dropping 5 July leaves 12/14 overlap-positive with 3 close windows versus 2.470 expected. Dropping 18 July removes both edge-only cases and 14 of the 17 resolved windows.

| Relative shift of B | Both started in overlap | Within 5 s among overlap positives | Phase expectation |
| --- | ---: | ---: | ---: |
| −1 s | 15/17 | 4/15 | 3.933 |
| 0 s | 15/17 | 5/15 | 3.914 |
| +1 s | 16/17 | 5/16 | 3.812 |

The timing comparison holds each case's start count and cyclic spacing fixed and displaces one wearer's phase inside the same overlap. At −1 s, four close cases nearly equal the phase expectation of 3.933 and the July 2005 difference changes sign (2 versus 2.479). Two reused encounters cannot distinguish coordination from shared prey or dive phase. Relative shifts only test sensitivity to the assumed clocks. Count agreement cannot verify every assignment, direct arrivals or continuous audibility. A close start pair may represent different prey and need not overlap in duration.

## Replay

Use Python with `rdata` and the two original files described in the [frozen plan](plan.md). Both commands verify SHA-256. The [S148M](../../SOURCES.md#s148m-norwegian-minute-records) minute table is by Saana Isojunno with the 2005 and 3S teams, CC BY 4.0. The [S101B](../../SOURCES.md#s101b-buzz-tables) event ZIP is by Saana Isojunno and Patrick J. O. Miller, with no separate supplement license assumed. The source records stay external.

```sh
python -I experiments/joint-minute-start-crosswalk/score.py MINUTE_R_DATA BUZZ_ZIP
python -I experiments/joint-minute-start-crosswalk/check.py MINUTE_R_DATA BUZZ_ZIP
```

The score prints aggregate counts and the derived recording origins. The checker uses separate bucket joins, linear interval scans and direct enumeration of every integer phase offset. It produces `CHECK PASS: 293 paired windows, 51 resolved shift cases, 3 edge cases`. The 51 checks are the 17 resolved windows at three clock settings. No rule changed after scoring.

A new timing test should record both tagged animals continuously on independently synchronized clocks, identify each focal audio source and any actual arrival on the other tag, and measure prey and movement before testing any directional recipient forecast.
