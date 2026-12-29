# Does replacing the rhythm help choose between two tags?

28 December 2026 - @ivanbaluta - [#4269](https://github.com/DenisSergeevitch/whales2human/pull/4269)
- [T-2648](../../discoveries/click-imprint.md#does-the-trace-identify-a-caller)
- [Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/9e17b272f5a83a44606208676c35490f8f4a38ac/experiments/paired-rhythm/plan.md)

**The accelerometer on the tag listing a train distinguished its
rhythm better. Subtracting a matched alternative made choosing the
tag worse on every date.** Both results are exploratory. The label
is a file entry. The two records cannot tell us who clicked.

## One train, two questions

The [earlier check](../click-imprint/README.md#what-to-expect)
reversed a train after the original study. A reversal can turn a
speedup into a slowdown. Here we hold clicks 1, 17, 33 and 48
fixed. Each section keeps its duration. Inside it we substitute
the timing of another train from the same list and half, as in
[#4268](https://github.com/DenisSergeevitch/whales2human/pull/4268)
on nine other dates. Both tags see the same two candidates.

Each sensor learns its own pattern from its list on the opposite
half of that date. We need the complete recordings. This is a
within-mount check after the train, with no listener forecast.

1. **Choose a rhythm on each tag.** Does the listed train fit
   acceleration better than the substitute? L and C are the
   percentages choosing it on the listing and companion tags.
   Shift both candidates together by -17 and +17 seconds and
   average. Subtract that baseline on each tag. D is the difference
   between these two gains, in percentage points.
2. **Choose a tag for each train.** B picks the larger score for
   the actual train. F first subtracts the substitute's score on
   each tag and picks the larger difference. Both use the same
   fitted patterns and exactly the same windows.

Each pair exchanges rhythms both ways. Give equal weight to pairs
within each list across both halves, to lists within a date and
then to dates. Counts below pool decisions. No nominal ties on
acceleration. The two exchanges are dependent.

## Which rhythm fits?

| Date | Pairs by list | L / shifted (%) | C / shifted (%) | D (points) | D on magnetic sensor |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119 a/b | 259/178 | 67.05 / 50.79 | 50.49 / 51.06 | +16.83 | -0.91 |
| 061 b/c | 112/182 | 61.44 / 47.74 | 50.93 / 51.98 | +14.75 | +0.18 |
| 090 a/b | 162/190 | 56.83 / 49.58 | 51.52 / 50.66 | +6.40 | +7.37 |
| 091 a/b | 160/164 | 74.01 / 49.68 | 50.76 / 50.23 | +23.80 | +1.66 |
| **Mean** | **1,407 pairs** | **64.83 / 49.45** | **50.92 / 50.98** | **+15.44** | **+2.07** |

Both sensors chose the listed rhythm 938 times. Only L did so
884 times, only C 499 times and neither 493 times. Even on the
strongest date, 091, the companion alone chose it 83 times.

The listing gain was +15.39 points and the companion gain -0.06
before rounding their difference. **D passed the planned checks.**
Both the listing gain and D exceeded five points overall and after
each omission. D stayed positive on all four dates. Treating 090
and 091 as one group gives +15.56 points. Only 1 of 16 date sign
flips reaches the observed D under exchangeable signs. This is the
smallest possible fraction here. Four reused dates give little
precision, even with 2,814 decisions.

| Date omitted | Listing gain | D | F above shift | F minus B |
| --- | ---: | ---: | ---: | ---: |
| 119 | +15.09 | +14.98 | +12.51 | -7.45 |
| 061 | +15.95 | +15.68 | +10.96 | -6.95 |
| 090 | +18.10 | +18.46 | +13.66 | -9.26 |
| 091 | +12.40 | +12.66 | +10.12 | -5.95 |

With fits fixed, moving only the companion by -0.25, -0.10,
+0.10 and +0.25 seconds gave D of +16.24, +16.60, +14.22 and
+14.35 points. Taking its best gain separately for each list on
each date, including zero shift, left D at **+12.25**. Other
delays and drift remain possible. The magnetic channel on the same
mount gave L 52.99% against 50.52% and C 50.32% against 49.93%.
Its small mean difference did not hold on 119.

## Which tag listed the train?

| Date | F / shifted (%) | B / shifted (%) | F minus B (points) |
| --- | ---: | ---: | ---: |
| 119 | 59.86 / 50.14 | 67.11 / 50.40 | -7.25 |
| 061 | 59.29 / 44.93 | 68.05 / 49.45 | -8.76 |
| 090 | 55.34 / 49.07 | 57.17 / 51.04 | -1.83 |
| 091 | 67.53 / 50.63 | 79.29 / 50.73 | -11.76 |
| **Mean** | **60.51 / 48.69** | **67.91 / 50.41** | **-7.40** |

F clears 55% and gains 11.81 points over its shifted comparison.
It needed a five-point lead over B. **Retire that improvement
claim.** F chose the listing tag 1,700 times and B 1,904 times
out of 2,814. Both succeeded 1,396 times and both failed 606
times. Subtraction fixed 304 errors and introduced 508. A rhythm
can stand out within a record while subtracting a second score
changes the order of the two sensors in the wrong direction.

For example, in the early half of 119a, substituting block 242
into block 9 let F recover the listing tag when B missed. With
208 into 8 only B got it right. In early 091b even the direction
of exchange matters. Only F got block 87 with donor 2, only B
got block 2 with donor 87. Numbers start at 1 within each list
and half after exclusions, before matching.

## Coverage and controls

We reconstructed [T-2648's five paired dates](plan.md#inputs-and-split)
from 254,215 marks. The run ends cost 53,815 marks. Of the 4,175
whole blocks, 110 were near shared chains, 567 failed wear limits,
one touched the skip and 13 crossed the split buffer. Of the
remaining 3,484, all 415 on 078 were set aside because 078b had
zero early blocks. Among 3,069 on the four complete dates, 255
had no match. All 2,814 matched blocks were scored. No new dates,
independent callers or unseen mounts enter this comparison.

Before reading the observed sensors we ran the same contrast on
[synthetic records](plan.md#what-could-this-study-detect). Pulses
on each tag from its own list gave D +39.98 points. Identical
pulses on both tags from both lists gave -0.20. Both controls
passed and observed D was 15.64 points above the second control.
These checks cover one pulse size on the two sampling grids.

The list may preferentially include marks with a strong local
trace. Mount vibration, recording filters, geometry, echoes and
other animals could all matter. An effect on the companion with a
different shape or delay could escape this comparison. We cannot
infer silence, hearing, a response or identity. For the
[caller question](../../theories/current/click-maker.md#can-a-sensor-trace-check-the-names)
we need new synchronized recordings with direct arrivals and a
source assigned independently of both tag lists.

## Replay

Use the [T-2648 input instructions](../click-imprint/README.md#inputs-and-commands)
with only the first ten MAT files (pairs 119, 061, 078, 090 and
091). Keep the files outside the checkout.

- Dominica Sperm Whale Project recordings. Tiago A. Marques
  [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  supplement at `f35af43`, `clall.txt`, local analysis only.
- Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture),
  CC BY 4.0. Original 10 Hz A and M fields, second differences.
- @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
  derived wear estimates from the same deployments. Use the
  existing file in the checkout. Separate terms unclear.

The script checks the hashes, counts and exclusions. Run from the
project root with Python 3.12, NumPy 2.2.6 and SciPy 1.15.3.
Set `D` as in the input instructions. No manual labels or choices.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/paired-rhythm/test_method.py
python -I experiments/paired-rhythm/run.py "$D/S429C/clall.txt" --control
python -I experiments/paired-rhythm/run.py "$D/S429C/clall.txt" "$D/S06"
```

Expect four unit tests, then the two controls and the A and M
tables above. The script also prints the first disagreement in
each direction per half. An independent implementation rebuilt
the blocks, matches, templates and votes from the same inputs and
agreed on counts, contrasts and both tag scores. No threshold or
split changed after scoring.
