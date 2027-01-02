# When several rows follow a planted call, the most similar hits the return window 204 times against 81 for the earliest

T-5951 · [#5951](https://github.com/DenisSergeevitch/whales2human/pull/5951) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/230dc89afc86f999320eb661459ea45fc75df751/experiments/second-choice/plan.md) · [Analysis](../../experiments/second-choice/analysis.py) · [Output](../../experiments/second-choice/result.txt) · Related [#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611), [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250)

## Can the most similar following row retrieve a planted return better than the first arrival?

**On 229 competitive Gulf insertions, the strongest likeness won 126 comparisons and lost three to the earliest row. Across all 1,176 returns it hit 733 times against 610.**

[#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../current/ending-guide.md)

[The original control](../current/full-stop.md) asks how much of an inserted second row is recovered in aggregate. Here one and only one printed follower can claim the return. It has to fall within 0.15 s of the planted delay, measured against the reader's end. This still lets a nearby unrelated row earn credit.

| Ending with at least two choices | Both hit | Likeness alone | Earliest alone | Neither |
| --- | ---: | ---: | ---: | ---: |
| Full pace | 40 | 66 | 0 | 12 |
| Slow | 38 | 60 | 3 | 10 |

Of 1,757 trials, 581 did not plant a Gulf second row. Among the 1,176 retained, 373 initial misses and 23 other empty candidate lists score zero. Exactly one candidate appears 551 times. All the difference therefore comes from the 229 competitive cases. Seven trials have multiple candidates inside the target window.

Rotating lags through all other positions in insertion order gives gains of −4 to +6 on the full-pace cases and −5 to +5 on the slow ones, versus +66 and +57 at their actual assignment. It takes 33 or 29 favorable discordances reversed to remove the respective positive signs. These counts measure leverage. Host dates are unavailable here.

At 16 hundredths inclusive the largest change is one more win for similarity after full pace. In 11 cases a candidate is timely despite the parent's second bit being zero, and in five the reverse holds. That bit checks overlapping planted clicks and actual onset. We only score the reconstructed lag.

## Scope and next test

The target is a time window around a planted lag. Repeated donor clicks and a shared path make this easier than identifying a real returning whale. Repeat with independently tracked callers that change orientation between rows and retain host dates and candidate identities.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5611, timing recovery among competing following rows in laid.csv. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/second-choice/analysis.py | diff -u experiments/second-choice/result.txt -
```

Expect no differences. The [plan](../../experiments/second-choice/plan.md) pins inputs and rules. The [program](../../experiments/second-choice/analysis.py) checks file digests before counting. All within-kind rotations of the target lags gave at most six extra hits. A second ordering implementation reproduced the selections. See the [complete output](../../experiments/second-choice/result.txt).
