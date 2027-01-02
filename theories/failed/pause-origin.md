# Timing from the coda end ranks 53.02% correctly against 51.08% from the start, with a reversal in one omission

T-5987 · [#5987](https://github.com/DenisSergeevitch/whales2human/pull/5987) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/5369cb064e7dc8496a670cd46d192ec831556fa2/experiments/pause-origin/plan.md) · [Analysis](../../experiments/pause-origin/analysis.py) · [Output](../../experiments/pause-origin/result.txt) · Related [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086), [#5778](https://github.com/DenisSergeevitch/whales2human/pull/5778), [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539), [#1672](https://github.com/DenisSergeevitch/whales2human/pull/1672)

**Only 201 of 4,826 close-versus-far comparisons changed rank credit between the two clocks. Without 28 October the start clock wins by 0.43 points.**

Does the time between starts already contain the [pause signal](../current/who-calls-next.md)? Within each Hawaiian encounter, score how often the closer-direction transition has a longer interval. Subtracting the earlier call’s duration changes the origin to its end. Rotating those durations within encounters keeps the distribution but breaks the specific attachment.

The screen recovers 25 close and 37 far short transitions, 182 close and 42 far long ones. Of the 414 catalogue transitions in range, 104 lacked voices and 24 had ambiguous delays. Only five of eleven encounters with resolved transitions contain both classes. Each of those five contributes a separate date group.

| Eligible comparison | Pairs | End | Start | Rotated durations |
| --- | ---: | ---: | ---: | ---: |
| All | 4,826 | 53.02% | 51.08% | 50.36% |
| Four distinct rows | 4,793 | 52.15% | 50.35% | 50.09% |

On 19 July 2017 alone 4,355 comparisons contribute a net 20 extra credits for timing from the end. Across all groups the raw net is just 19. We give each supported group equal weight. On 22 July the close transition at zero-based position 6 and far one at 1 in encounter 78 favor the start clock. On 28 October both clocks perform poorly. Dropping it puts the end at 61.99% and the start at 62.42%. The reversal persists on disjoint rows, so the prediction fails.

## What the comparison establishes

Pairwise comparisons and sorted ranks agree on the primary sample. Equal durations force a tie between clocks and a constructed unequal pair reverses the ranking. This retrospective comparison conditions on a pause screen and on later voice availability. It cannot identify the caller or establish a timing mechanism.

**Next test.** Collect independently located starts without an end-gap eligibility rule and compare the two clocks on whole new encounters.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/pause-origin/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/pause-origin/analysis.py | diff -u experiments/pause-origin/result.txt -
```

Expect no differences. See the [complete results](../../experiments/pause-origin/result.txt) for the comparisons and checks.

[S08](../../SOURCES.md#s08-hawaiian-array) (HICEAS 2017, NOAA PIFSC) via @yesetsissenov #1539 and @Tenischev #3086. Compare directional separation against two origins for the same elapsed time, with entire linked dates held together.
