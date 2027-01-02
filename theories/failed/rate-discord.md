# Nearly equal narrow-band totals allow 1 to 27 different Atlantic decisions out of 40

T-5978 · [#5978](https://github.com/DenisSergeevitch/whales2human/pull/5978) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/e885d51f1b0a42098785f8773fd2e0a59ee08410/experiments/rate-discord/plan.md) · [Analysis](../../experiments/rate-discord/analysis.py) · [Output](../../experiments/rate-discord/result.txt) · Related [#3556](https://github.com/DenisSergeevitch/whales2human/pull/3556), [#3412](https://github.com/DenisSergeevitch/whales2human/pull/3412), [#5843](https://github.com/DenisSergeevitch/whales2human/pull/5843)

**On the same Atlantic tracks 26 of 40 comparisons matched at the original sample rate and 27 after resampling. The published wide-band split alone allows up to 27 changes.**

[The band comparison](../../experiments/ipi-bandlimit/README.md) kept the proposed paths fixed. What can its totals tell us about the *same* binary decisions when the passband stays 2–7.4 kHz but the sampling rate changes from 200 to 16 kHz?

| Recording and comparison | N | Matched before and after, separate counts | Changes allowed by wide-band strata | Using stronger-path switch strata instead |
| --- | ---: | ---: | ---: | ---: |
| Atlantic, own | 40 | 26 and 27 | 1–27 | 1–27 |
| Atlantic, rival | 24 | 10 and 10 | 0–10 | 0–16 |
| Pacific, own | 24 | 6 and 6 | 0–12 | 0–12 |
| Pacific, rival | 4 | 4 and 3 | 1 | 1 |

A binary match can disappear on one row and appear on another. Within a stratum of n rows and a and b matches, the least turnover is the absolute count difference. The most is the smaller of a+b and 2n−a−b. The program also tries each possible pair of discordant cells. Only counts of the correct parity can occur between the endpoints.

The strict majority guarantee fails in both own-track cells, so dropping either date cannot restore it. For Atlantic rivals the wide-band margins halve the upper bound from 20 to 10. The pooled rows of the output deliberately ignore file membership, so their ranges can be wider than the sum of the two file-specific ranges.

## What the comparison establishes

Direct table enumeration and the closed bounds agree for both partitions. The two partitions constrain separate calculations. These are marginal possibilities, not observed switches. Imposing additional cross-tabulations may rule out their endpoints. One Pacific block supplies all four rival comparisons.

**Next test.** Release paired match flags and track blocks for both narrow-band settings and evaluate turnover on a new pair of deployments.

## Replay

Use Python 3.11 or later from the repository root. The script checks the [input version and rules](../../experiments/rate-discord/plan.md) before reading the published summaries. All views are reused. No new recording or manual annotation is required.

```sh
python3 -I experiments/rate-discord/analysis.py | diff -u experiments/rate-discord/result.txt -
```

Expect no differences. See the [complete results](../../experiments/rate-discord/result.txt) for the comparisons and checks.

[S-MBARC-ONSLOW](../../SOURCES.md#s-mbarc-onslow-mbarc-onslow-bay) and [S-MBARC-SOCAL](../../SOURCES.md#s-mbarc-socal-mbarc-southern-california), Scripps UC San Diego, Hildebrand, Wiggins and colleagues via NOAA NCEI via @eugeneasib #3556, bound disagreement within the published wide-band splits.
