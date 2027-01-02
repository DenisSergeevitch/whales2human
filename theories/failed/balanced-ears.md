# Two of 44 balanced assignments reverse the fourth microphone’s gain over emission count

T-5946 · [#5946](https://github.com/DenisSergeevitch/whales2human/pull/5946) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/5cf083f086331ab9dee846b0c0b177d5074c336b/experiments/balanced-ears/plan.md) · [Analysis](../../experiments/balanced-ears/analysis.py) · [Output](../../experiments/balanced-ears/result.txt) · Related [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230), [#4663](https://github.com/DenisSergeevitch/whales2human/pull/4663), [#3786](https://github.com/DenisSergeevitch/whales2human/pull/3786)

**The gain averages 5.60 points across all rotations but ranges from −1.16 to +13.79 when each receiver selects once and judges once.**

In [the five-receiver study](../../experiments/ear-vote/README.md), three microphones supplied a track, a fourth chose parts of it and the fifth judged the choice. Each ordered pair for the last two roles has a published score. An installation that takes turns can honor both role totals without covering all 20 pairs.

On the single Bahamas recording from 25 March 2002 the least favorable assignment against emission count sends A to B, B to F, C to E, E to C and F to A. Each letter occurs exactly once on either side. The best sends A to C, B to F, C to A, E to B and F to E. Against a shifted selector, three schedules lose and the range is −3.84 to +13.35 points. Every full comparison clears the rounding margin in one direction or the other. Thus universal improvement fails against both controls.

Removing A from both reserved roles eliminates all reversals against both controls. Removing F leaves two reversals in nine schedules against each. This deletes roles only. A receiver outside the rotation can still fit the track. The equal edge mean recovers the original comparison because each directed edge appears equally often.

## What the comparison establishes

Independent subset optimization confirms both extrema. No adverse schedule is a rounding tie. These are possible designs on one 20-minute record. Frequencies among schedules are not frequencies among whales. The three-input selector already scored higher on average.

**Next test.** Choose the selector and judge roles in advance on a new array and compare to selection by the three fitting receivers too.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/balanced-ears/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/balanced-ears/analysis.py | diff -u experiments/balanced-ears/result.txt -
```

Expect no differences. See the [complete results](../../experiments/balanced-ears/result.txt) for the comparisons and checks.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) (NAVSEA Newport and AUTEC, Adam et al., clock notes by Eva-Marie Nosal, original terms unspecified) via @alitsvin #4230 and @Tenischev #3786, reassignment of the published receiver scores.
