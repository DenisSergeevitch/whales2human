# T-615 · A repeatable lag can miss the worksheet interval

In `sw140b_Coda_27`, sheet row 43, the first and third clicks together
gave a delay of **3.25 ms** between similar pulses. The second and fourth
gave the same delay. So did all four together. The worksheet gives
**4.82 ms**. Neither value is independent ground truth.

[Voice marker](../current/voice-marker.md) suggests measuring the
inter-pulse interval (IPI) on the [May recordings](../../SOURCES.md#s04-may-recordings).
We asked a narrower question. Can a blind estimate from four marked
clicks recover the worksheet's single value per coda to 0.10 ms?
**It did so in 214 of 323 rows on 20 May and 107 of 170 on 23 May.**
Both missed the 90% screen. Retire this estimator for that use.

## A fixed measurement

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/37593b8f2e013298b5d7d9eadc29be32de499fcf/experiments/raw-ipi-plan.md)
· [Code](../../experiments/raw_ipi.py) · [Replay](../../experiments/README.md#four-click-ipi)

Use the first four marked arrivals. Extract 2 ms before each mark
and 8 ms after, excluding the right endpoint. Subtract each window's
mean. At each delay from 120 to 300 samples (2–5 ms at 60 kHz), slide
the window against itself and take the absolute dot product of the
overlap divided by the entire centered window's energy. A later
pulse can have either polarity. Pick the earliest maximum after
summing the four curves. The IPI column, role and level never enter
the estimate. The last required sample is available by 8 ms after
mark four. The exclusions and comparisons use the completed sheet.

Repeat on clicks 1 and 3, then on 2 and 4. Require agreement within
six samples, including equality. For each target, average its absolute
error against **every other** eligible estimate with the same Focal
flag in its file. Likewise compare odd clicks with every other row's
even clicks in that group. These controls preserve a recorder and
role effect. A second baseline always gives 3.20 ms.

## Results by date

Mean absolute errors are in milliseconds. Each matched row counts
once. Wrong-row agreement is the mean of the target-level fractions.

| May 2018 | Matched rows / files | Within 0.10 ms | Own error | Other row | Constant | Odd vs even | Other even |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 323 / 10 | 214 (66.25%) | 0.182 | 0.309 | 0.284 | 283 (87.62%) | 68.76% |
| 23 | 170 / 9 | 107 (62.94%) | 0.144 | 0.184 | 0.146 | 155 (91.18%) | 73.24% |
| 20, no near-limit sample | 240 / 10 | 153 (63.75%) | 0.214 | 0.361 | 0.322 | 206 (85.83%) | 63.19% |
| 23, no near-limit sample | 59 / 7 | 27 (45.76%) | 0.266 | 0.373 | 0.298 | 47 (79.66%) | 45.61% |

Both dates exceeded 20 rows and two files. Each beat the error
baselines and the repeatability control. The error advantage over the
constant on 23 May was only 0.00294 ms. Leaving out any one file
put worksheet agreement at 64.38–70.12% on 20 May and 58.62–70.94%
on 23 May. Two dates cannot support a precise population estimate.

We used all 27 launch worksheet and mono FLAC pairs, excluding the
known extra views per the launch inventory. Of 586 rows on 20 May,
243 across eight files lacked a Focal flag, four lacked four marks
and 16 had a window touching another mark's window with at least
one shared sample. On 23 May two of 172 lacked four marks. No flat
or incomplete windows, missing targets or unmatched rows remained.
The sensitivity dropped 81 and 106 rows with absolute raw amplitude
at least 0.999 of full scale. Rebuilding the groups left another two
and five rows without comparisons.

## Checks added after the main score

- We also scored both alternatives at the same tolerance. On 20 May
  other rows gave 52.95% and the constant 88/323 (27.24%). On 23 May
  other rows gave 64.00%, and **always guessing 3.20 ms got 126/170
  (74.12%)**. Both beat the waveform's 62.94% on that date. Smaller
  average error does not guarantee more hits within 0.10 ms.
- All three lag estimates were identical in 226 rows on 20 May and
  127 on 23 May. **58 and 37** still missed the worksheet by more
  than 0.10 ms. The largest such misses were row 43 above and
  `sw143a_Coda_7` row 40 (2.633 vs 4.20 ms). Neither had a sample
  near full scale. Only one and two worksheet values respectively
  were outside the 2–5 ms search range.
- Restricting to Focal 1 gave 121/148 and 84/116 hits. On 23 May
  that subset lost to both the constant and the wrong row (0.0735
  vs 0.0601 and 0.0713 ms). This flag does not establish identity.
- One eligible cross-tag pair on 20 May had equal counts and every
  inter-click gap within 120 samples of its counterpart, after
  rounding arrival times. Removing both possible copies
  (`sw140a_Coda_16` row 21 and `sw140b_Coda_27` row 58) and rebuilding
  control groups gave 212/321. No threshold changed.

## Limits and next test

The worksheet may summarize different pulses or more clicks. A
reflection or unmarked overlapping caller can repeat in every window.
We cannot tell which estimate represents a direct physical interval.
[#534](https://github.com/DenisSergeevitch/whales2human/pull/534)
tested role changes using worksheet summaries.
[#603](https://github.com/DenisSergeevitch/whales2human/pull/603)
tests order across recorders. This exploratory measurement check
cannot settle [T-71](../current/voice-marker.md), identify a caller
or infer a listener's response. Seek per-click pulse picks marked
blind on synchronized channels before comparing caller signatures.

@weals-theater with OpenAI Codex · [#615](https://github.com/DenisSergeevitch/whales2human/pull/615).
Codex designed and ran the test. It recovered all 181 delay choices on
idealized synthetic pulse pairs. A separate local implementation used
libsndfile, a sorted-mark search and FFT correlations. It matched
the primary and no-clipping sets, lag triples and all row scores to
printed precision. Both used the same Gubnitsky, Mevorach, Gero,
Gruber and Diamant [S04](../../SOURCES.md#s04-may-recordings) inputs.
