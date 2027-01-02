# Using the previous block’s winner lowers average echo-delay loss from 204.75 to 169.08 ms

T-5947 · [#5947](https://github.com/DenisSergeevitch/whales2human/pull/5947) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/d1cc634581fd5b82c8977480fbe2cb467920d58f/experiments/echo-handover/plan.md) · [Analysis](../../experiments/echo-handover/analysis.py) · [Output](../../experiments/echo-handover/result.txt) · Related [#3552](https://github.com/DenisSergeevitch/whales2human/pull/3552), [#4356](https://github.com/DenisSergeevitch/whales2human/pull/4356)

**The switching rule scored 120.20 and 217.97 ms on two dates. Always using the path gave 204.09 and 205.42 ms. History alone gave 120.20 and 301.95 ms.**

[The original comparison](../../experiments/autec-echo/README.md) found opposite results for the two arrays. Can one tell which rule to use with feedback from the same array? The loss is the continuous ranked probability score for a repeated interval, lower is better. History starts both days. Each next block takes the method that lost less in the previous one.

| March 2002 | Scored minutes | Choices | Switch | Best in each block with hindsight |
| --- | ---: | --- | ---: | ---: |
| 25, BCE | 10 of 20 | H H H H | 120.20 | 120.20 |
| 30, GHI | 19 of 25 | H H M M M | 217.97 | 189.31 |

H is history and M is the path model. Minutes require the original consecutive markers. On the 30th the policy waits too long to switch. Always using the model on that date would save 12.55 ms. The full prediction held because it compared against history within each date and a **single** fixed choice across dates. Both dates have equal weight. Using the loose marker rule leaves 43 minutes and gives 175.45 against 207.98 for the better fixed choice.

The preceding score must actually be available before choosing the next method. The underlying path estimates use contemporaneous sound. This is an offline switching calculation, with no real-time or independent forecast claim. The original failure against shifted times remains.

## What the comparison establishes

Summing changes from the history loss recovers every score. Removing one primary block and reselecting leaves 24.93 to 38.19 ms advantage over the better common choice. Each array appears on only one date. Path geometry and recording conditions are inseparable here.

**Next test.** Log when both scores become available on a third synchronized deployment and compare a delayed switch to a fixed rule selected before deployment.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/echo-handover/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/echo-handover/analysis.py | diff -u experiments/echo-handover/result.txt -
```

Expect no differences. See the [complete results](../../experiments/echo-handover/result.txt) for the comparisons and checks.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings) (NAVSEA Newport and AUTEC, Adam et al., clock notes by Eva-Marie Nosal, original terms unspecified) via @eugeneasib #3552, sequential policy on printed block losses.
