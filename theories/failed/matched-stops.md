# At fixed daily sample sizes, the 57 Blake matches allow bearing contrasts from −0.787 to +0.311 degrees per minute

T-5988 · [#5988](https://github.com/DenisSergeevitch/whales2human/pull/5988) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/366b42a0bc967a8ef71abbf831ffe63b6f0a1532/experiments/matched-stops/plan.md) · [Analysis](../../experiments/matched-stops/analysis.py) · [Output](../../experiments/matched-stops/result.txt) · Related [#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668), [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258)

## Do the original quiet-stop calipers determine the sign of the Blake bearing comparison?

**Keeping 57 matches distributed as before allows −0.787 to +0.311 degrees/min. Minimizing total prior-slope mismatch fixes the score at the published −0.309.**

[#4668](https://github.com/DenisSergeevitch/whales2human/pull/4668) · [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258)

The [original comparison](../../experiments/buzz-cessation-matched-bearing-break/README.md) pairs a quick run accompanied by fewer ordinary clicks with a quiet stop. The outcome is the change in a neighbor’s bearing slope toward the source, from 95–5 seconds before the event to 5–95 seconds afterwards. It asks whether that change is larger for a quick run. Here the question is how much the choice among eligible controls matters.

The [movement guide](../current/listener-summary.md) and [parent study](../failed/turn-to-hunter.md) explain why these angles are only indirect evidence. Of 6,457 rows, 331 quick-run rows and 794 quiet-stop rows pass the Blake screens. The same recorder, day, geometry and prior-slope rules give 263 candidate pairings. Twenty dates have none. On the 15 supported dates, a run and a stop can each be used only once, including when several neighbors were followed.

| Matching rule on the same candidate set | Matches | Smallest score | Largest score | Largest scores after omitting one date |
| --- | ---: | ---: | ---: | ---: |
| Published greedy rule | 57 | −0.309 | −0.309 | −0.543 to −0.178 |
| Same number per date | 57 | −0.787 | +0.311 | +0.122 to +0.483 |
| Maximum number per date | 59 | −0.706 | +0.199 | +0.002 to +0.363 |
| Same number, then minimize total absolute prior-slope mismatch | 57 | −0.309 | −0.309 | −0.543 to −0.178 |

All scores are degrees per minute with dates weighted equally. On 5 November 2019, for example, eight matches give anything from −2.280 to +1.114 at the extremes. On 25 November 2018 only one pairing was possible. The two additional matches at maximum size arise on 3 October and 2 November 2019.

The parent restrictions alone do not force a negative sign. Even so, no eligible selection at the original date sizes reaches the parent's +0.33 benchmark with every date present. Some date deletions do admit that value. The sum of prior mismatches supplies an outcome-blind criterion that recovers the original negative comparison at every date. Sampling uncertainty remains, and #4668 stays unresolved.

The program first tracks which runs have been used while consuming one quiet stop at a time. It then solves the same problem independently by sending one unit of flow per match. Both allow an earlier assignment to be replaced. They optimize exact printed slopes before rounding for display.

## Scope and next test

The endpoints select on observed outcomes to audit the design. They are neither estimates of whale behavior nor sampling intervals. Specify the prior-balance objective in advance on fresh, independently located tracks and report assignment sensitivity alongside date uncertainty.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO, NOAA NCEI) via @lemonleks #4258, T-2986 tracking and #4066 quick runs, matching sensitivity for @SeiOkami #4668. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/matched-stops/analysis.py | diff -u experiments/matched-stops/result.txt -
```

Expect no differences. The [plan](../../experiments/matched-stops/plan.md) pins inputs and rules. The [program](../../experiments/matched-stops/analysis.py) checks file digests before counting. Exact subset optimization and a separate minimum-cost flow implementation agree for every cardinality, date, scoring direction and balance rule. See the [complete output](../../experiments/matched-stops/result.txt).
