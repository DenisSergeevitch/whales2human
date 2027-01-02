# All 16 lake windows admit two compact arrival fronts when peak choice is free

T-5949 · [#5949](https://github.com/DenisSergeevitch/whales2human/pull/5949) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/d003fa842afe4d40d2669da251a82f75ab27faa1/experiments/lake-alternatives/plan.md) · [Analysis](../../experiments/lake-alternatives/analysis.py) · [Output](../../experiments/lake-alternatives/result.txt) · Related [#4956](https://github.com/DenisSergeevitch/whales2human/pull/4956), [#5828](https://github.com/DenisSergeevitch/whales2human/pull/5828)

**The earliest two choices violate the generous span limit in seven windows. Exhausting the retained peaks leaves zero violations even at the nominal limit.**

The [speaker test](../../experiments/lake-depth/README.md) on 27 January 2022 found incompatible second arrivals at three stops. Its counterexample remains valid for those specific peaks. The new prediction was that incompatible timing would persist at two or more stops even if each receiver could choose a different pair. It failed.

| Assigned stop | Failing windows out of four at 29.58 samples, earliest pair | After choice | Fewest feasible combinations at 24.55 samples |
| --- | ---: | ---: | ---: |
| 09 B | 3 | 0 | 2 |
| 12 A | 0 | 0 | 11 |
| 15 C | 3 | 0 | 4 |
| 20 B | 1 | 0 | 1 |

At 15 C, 4 m, MM, the larger range falls from 159.08 to 17.84 samples. Only four of 81 choices fit the nominal bound there. The hardest optimized case is 20 B at 4 m, HH, at 23.97 samples. The generous rule has at least two choices even in the most restricted window. Dropping any stop still leaves all 12 remaining windows compatible.

The screen only requires that neither group of four arrivals span more than the travel time across the receiver frame. A lucky reassignment can meet that condition while contradicting a common point source, or putting the surface image at the wrong depth. No peak heights or depth labels select the winning split.

## What the comparison establishes

Sliding two bounded windows across actual lag values independently confirms compatibility at both widths. This tests a necessary condition. The depth failure of #4956 stands and only one morning was recorded.

**Next test.** Choose one association from an independent drive segment and check full geometry and depth on a separate transmission.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/lake-alternatives/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/lake-alternatives/analysis.py | diff -u experiments/lake-alternatives/result.txt -
```

Expect no differences. See the [complete results](../../experiments/lake-alternatives/result.txt) for the comparisons and checks.

[S4956](../../SOURCES.md#s4956-lake-zurich-speaker-tests) (Rychen and colleagues, ETH Zurich, CC BY 4.0) via #4956, enumerate receiver assignments in the retained peak table.
