# The Blake interval stays within ±.7 when missing levels count too

2 January 2027 · [#5914](https://github.com/DenisSergeevitch/whales2human/pull/5914)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/e5b24f31cc759d50c108bba74666f15372027436)
· [Code](../../experiments/missing-level-score/analysis.py) · [Numbers](../../experiments/missing-level-score/result.txt)

**37 of 38 missing levels occur at long gaps.** The remaining
measurements may tell us little about those gaps. We can, however,
measure how much the numerical limit in [#3198](../failed/coda-answer.md)
depends on counting a loss of detections as part of the outcome.

| Gap following the rule in #3198 | Level measured | Missing |
|---|---:|---:|
| No gap ≥4 s | 329 | 1 |
| Long gap with detected end | 34 | 23 |
| No end seen | 1 | 14 |

Each case is a direction active just before a coda. The level score
is the absolute change in dB above noise, requiring four clicks on
each side. Without enough clicks the change itself may be undefined.
For a combined score we assigned each missing case a charge between
zero and ten, with the same charge in each encounter at real and
shifted times. The pooled shifted tables have 33,789 missing levels
in 404,809 cases. We kept every shift and all 402 real cases.

| Rule | Excess over shifts | Lower | Upper |
|---|---:|---:|---:|
| Original 364 measured only | −.1527 | −.4242 | .1187 |
| Charge 0 | −.1718 | −.4276 | .0839 |
| Charge 2.44 | −.1465 | −.3950 | .1019 |
| Charge 5 | −.1200 | −.3819 | .1419 |
| Charge 10 | −.0683 | −.4052 | .2687 |
| Most extreme endpoint across encounter charges | −.3427 | −.6390 | −.0464 |

## Allow each encounter its own charge

The original interval uses the larger of two errors, spread over
999 shifts and jackknife over 17 encounters with real cases. Its
farthest endpoint in absolute value equals the absolute center plus
a multiple of this larger error. All component scores are affine
in the charges. Each error takes a centered vector of scores and
measures its length. The resulting maximum distance is convex, so
one of the corners must attain it. Four encounters without real
cases can still affect the spread through shifted cases.

All 2,097,152 corners gave distances below .7. The most extreme
choice charges ten in [13 named encounters](../../experiments/missing-level-score/result.txt)
and zero elsewhere. Direct recomputation, also with the original
[encounter code](../../experiments/coda-answer/encounters.py), gave
.638977. Let just one encounter depart from 2.44 and the maximum
falls to .477275, with a ten on 29 November 2018. Across all choices,
the absolute center reached .342701, shift spread .159327 and
jackknife error .139886, at potentially different corners.

The choice in the last row was selected for extremity. Its interval
excluding zero gives no evidence for a decrease. The calculation
keeps a **numerical benchmark** for a different outcome. The planted
10 dB step in #3198 calibrated the original endpoint only. A charge
that varied with the coda or differed between real and shifted times
could escape this bound. Neither actual level loss nor an absence of
response follows from it.

Run `python3 -I experiments/missing-level-score/analysis.py` with
Python 3.12, NumPy and SciPy. Reused [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
Blake Escarpment recordings via [#3198](../../experiments/coda-answer/scored/README.md),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI.
Directions can repeat and species, detector coverage and movements
remain uncertain. Future records need counts on each side and
independent receiver coverage.
