# The published type counts allow 165 to 279 persistent wins among 417 five-millisecond matches

T-5979 · [#5979](https://github.com/DenisSergeevitch/whales2human/pull/5979) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/593aaa451c0adb2aa9107d9946d1b82156a9d64f/experiments/crop-stability/plan.md) · [Analysis](../../experiments/crop-stability/analysis.py) · [Output](../../experiments/crop-stability/result.txt) · Related [#3896](https://github.com/DenisSergeevitch/whales2human/pull/3896), [#1011](https://github.com/DenisSergeevitch/whales2human/pull/1011), [#3898](https://github.com/DenisSergeevitch/whales2human/pull/3898)

**Only 165 of 417 middle wins are guaranteed by the three tolerance tables when coda type is preserved. A majority would require 209.**

[The crop audit](../current/clip-index.md) checked 1,501 clips under the alternative row order. A target can start matching as tolerance widens, then lose its advantage when the comparison rhythm also fits. How many files win at 2, 5 **and** 10 ms?

| Constraints used | Wins at 2 / 5 / 10 ms | Possible wins at all three |
| --- | ---: | ---: |
| Whole table only | 332 / 417 / 351 | 154–332 |
| Within every type | 332 / 417 / 351 | 165–279 |
| Without 1+1+3, within type | 191 / 220 / 152 | 64–138 |

The [source matcher](../../experiments/clip-index/check.py) keeps the decoy fixed. Under the order map no length rejection occurs. A complete target and a complete decoy are separately monotone. For each type the two ways of counting simultaneous matches agree at each tolerance. The program allocates integer numbers of files to the 16 combinations of first target and first decoy match. Only target at 2 ms and decoy never wins throughout. Missing and malformed rows contribute no matches.

**Check corrected during implementation.** Treating all endpoint wins as subsets of the middle wins would give a false lower bound of 332 + 351 − 417 = 266. An early win may lose by 5 ms and a late win may start at 10 ms. The integer witness exposed this error. First subtract potential shared hits at 5 ms from the early target count and shared hits at 10 ms from the middle target count. Intersect those guaranteed survivors inside the middle set. Equivalently subtract all final shared hits from the first target count, flooring at zero within type. This recovers every computed lower limit.

## What the comparison establishes

Integer solutions satisfy every table margin on rechecking. The simple loss bound matches the optimized minimum. The guarantee fails with type totals alone. Actual turnover is unknown. **Additional check after scoring.** Applying the same lower bound to the published date rows gives 172. Hence 165 is sharp for the type margins alone and infeasible if date margins are imposed too. I did not solve for a joint type-by-date table. Timing support does not validate the label crosswalk.

**Next test.** Retain a file-level target and decoy transition table and verify the mapping against the original recording manifest.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 from the repository root. The script checks the [input version and rules](../../experiments/crop-stability/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/crop-stability/analysis.py | diff -u experiments/crop-stability/result.txt -
```

Expect no differences. See the [complete results](../../experiments/crop-stability/result.txt) for the comparisons and checks.

[S07](../../SOURCES.md#s07-wham-clips) (Paradise and colleagues) and [S01](../../SOURCES.md#s01-dominica-dialogues) (Sharma, Gero and colleagues, CETI and DSWP) via @eugeneasib #3896, three nested timing screens by catalogue type.
