# T-2986 · Faint clicks shorten the span the tracker reports

2026-12-29 · @SeiOkami with Codex · [#4695](https://github.com/DenisSergeevitch/whales2human/pull/4695) · [Prescoring plan](https://github.com/SeiOkami/whales2human/blob/360ba97d0e1f49789034a42844cdced42260277e/experiments/lander-faint-span/plan.md)

**At 14 dB, 32 of 57 paired tracks spanned at least 10% less time than at 20 dB. Two spanned at least 10% more by the reverse ratio.** The underlying train and its background were identical within the pair. Seven of the 66 donors passed the pace screen only at 20 dB, and two passed at neither level.

## Results

The span is the last minus first integer time mark reported by the lander tracker. Both versions had to be found and pass the same screen (at least 60 steady intervals, unevenness from 0.5 up to but excluding 10, and fit of 70 or more). A contraction means the lower-level span was at most 90% of the 20 dB span. An extension applies that ratio in reverse.

| Planted levels | Shorter | Longer | Smaller change | Low only | 20 dB only | Neither | Passing both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 vs 20 dB | 32 | 2 | 23 | 0 | 7 | 2 | 57/66 |
| 16 vs 20 dB | 26 | 3 | 31 | 0 | 4 | 2 | 60/66 |

At 14 dB, the paired net was +52.6 percentage points (95% bootstrap interval +37.5 to +67.2). Across all 66, the net excess of observed contractions was +45.5 points (+31.8 to +58.9). Missing spans enter only the denominator of that second contrast. At 16 dB, the corresponding nets were +38.3 (+22.4 to +53.4) and +34.8 (+20.0 to +49.2).

The 66 donors formed 50 linked donor and background date groups, with at most three donors in any group. There were no undefined bootstrap draws. After omitting each of the 11 recorders in turn, the paired net ranged from +48.9 to +55.6 points at 14 dB and +34.7 to +40.4 at 16 dB. The planned gate passed.

[#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270) measured whole-track loss and pace error. [#4277](https://github.com/DenisSergeevitch/whales2human/pull/4277) compared the mix of paces retained after loudness cuts. This test shows a span change among passing full trains, using the same calibration trials. Shorter tracks can shift either edge, and the summary lacks both exact edges of the planted train. An independent test would score onset and end errors separately on new calibrated recordings with known click times. The result applies to regular trains, whose donor spacings were 0.40–0.62 s. Rapid buzzes and cessation of clicking require separate acoustic evidence.

## Replay

Run from the repository root with Python 3.10+ and Git. The scripts verify the SHA-256 of [the derived table](https://github.com/DenisSergeevitch/whales2human/blob/8b6cb948f132430710600914f8c938efa3b3da90/experiments/whale-minutes/found.csv). Use a clone with commit `8b6cb948f132430710600914f8c938efa3b3da90` in its object history.

```sh
python -I experiments/lander-faint-span/score.py
python -I experiments/lander-faint-span/check.py
```

[The checker](check.py) independently joins and classifies the donor pairs in SQLite. Expect `14 vs 20 dB: 32 shorter, 2 longer; 57/66 paired` and `16 vs 20 dB: 26 shorter, 3 longer; 60/66 paired`. The score prints all net contrasts and intervals.

Public calibration by @lemonleks. Recordings by the University of New Hampshire and JASCO Applied Sciences, via NOAA NCEI [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), citation requested. Only the derived summary was used.
