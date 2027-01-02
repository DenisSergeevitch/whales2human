# At least 105 of 1,500 near injections met both single-call checks but missed the Hawaii pair criterion

T-5948 · [#5948](https://github.com/DenisSergeevitch/whales2human/pull/5948) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/386b4ac4e8e6f5ab3e5275938a6295581715007c/experiments/pair-after-detection/plan.md) · [Analysis](../../experiments/pair-after-detection/analysis.py) · [Output](../../experiments/pair-after-detection/result.txt) · Related [#5599](https://github.com/DenisSergeevitch/whales2human/pull/5599), [#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475), [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)

**For close directions the published margins require 105–166 unretained double matches within one second, against 81–85 at 3–10 seconds.**

The [planting study](../current/overlap-loss.md) measured how often a finder kept the intended pair. What if every failure were explained by missing one of its calls? Take the number of host matches plus donor matches, subtract the number of trials, then subtract kept pairs. The positive part is a lower bound even if some pair labels were unrelated to the individual marks. Enumerating all counts consistent with three-decimal rounding gives the following bounds under nesting.

| Directions | Trials per arm | Near misses with both flags | Local misses with both flags | Near minus local, points |
| --- | ---: | ---: | ---: | ---: |
| Close | 1,500 | 105–166 | 81–85 | +1.33 to +5.67 |
| Wide | 1,000 | 24–42 | 13 | +1.10 to +2.90 |
| Across groups | 601 | 3–35 | 3–4 | −0.17 to +5.32 |

All three near lower bounds are positive. The difference across groups can have either sign. These are bounds from the margins. They allow more combinations than a complete file of matched trials might allow.

The [original matcher](../../experiments/overlap-loss/loss.py) can flag both searches as successful when the same candidate appears in both. It then needs distinct rows, the right pair type and lag for retention. A double match here does **not** guarantee two distinguishable calls. The bounds locate losses in that decision process without saying which step caused them. The original near-to-local ratio is unchanged.

## What the comparison establishes

Enumeration by the number with neither flag confirms every interval. Removing any directional class leaves positive minima for the others. All insertions reuse 19 July 2017. These are matching flags in artificial mixtures. No natural joining rate follows.

**Next test.** Report shared-candidate failures, wrong delay classes and timing failures separately on a new set of injections.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/pair-after-detection/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/pair-after-detection/analysis.py | diff -u experiments/pair-after-detection/result.txt -
```

Expect no differences. See the [complete results](../../experiments/pair-after-detection/result.txt) for the comparisons and checks.

[S08](../../SOURCES.md#s08-hawaiian-array) (HICEAS 2017, NOAA PIFSC) via @rashevskiivv #5599, @lemonleks #1090 and @svetamorag #1475, integer bounds on joint recovery.
