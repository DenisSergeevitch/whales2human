# Within the same Gulf stretch, split rows outrank overlapping rows 82.1% of the time against 91.3% for distant pairs

T-5952 · [#5952](https://github.com/DenisSergeevitch/whales2human/pull/5952) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/501f7e848b1c373cb66696bd8c7720b90db90a86/experiments/local-voice-rank/plan.md) · [Analysis](../../experiments/local-voice-rank/analysis.py) · [Output](../../experiments/local-voice-rank/result.txt) · Related [#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611), [#5772](https://github.com/DenisSergeevitch/whales2human/pull/5772)

## Does a voice score separate split rows from simultaneous rows in the very same stretch?

**On 115 Gulf stretches with all three references, within-row halves scored higher than simultaneous pairs 82.12% of the time, compared with 91.27% against pairs minutes apart.**

[#5611](https://github.com/DenisSergeevitch/whales2human/pull/5611) · [#5772](https://github.com/DenisSergeevitch/whales2human/pull/5772) · [Ending guide](../current/ending-guide.md)

[The original calibration](../current/full-stop.md) changed its answer when it changed the presumed stranger. Two groups might differ in the recordings contributing to their pooled averages. Here they must compete against the same within-row reference inside the same stretch. Ties earn half a win, and each stretch receives equal weight.

Of 501 stretches in the pair table, 146 support the halves versus simultaneous comparison. Its mean win score is .8265. The 115 also supporting the more distant comparison have 1,449 halves scores, 465 simultaneous scores and 5,211 scores for rows 100–230 seconds apart.

| Rivals for the halves | Mean rank score | After one date deletion |
| --- | ---: | ---: |
| Simultaneous | .8212 | .8012–.8330 |
| Minutes apart | .9127 | .9053–.9191 |

The harder comparison still beats a tied ranking. Both conditions hold after each deletion, even though individual dates can reverse the contrast. On 4 July 2018 the halves did better against simultaneous rows (.6214 versus .5663). In stretch 1 of the 27 April 2019 recording beginning 02:12:17 every comparison with simultaneous rows went against them.

The mismatch therefore persists locally. This calculation compares the raw printed likenesses and asks a different question from the clarity-weighted low marks of #5611. It leaves the [intermediate calibration analysis](../current/one-low-mark.md) and its verdict open.

## Scope and next test

Concurrent rows could share a source or clicks. Minutes-apart rows can still be the same animal. A rank cannot calibrate the proportion of same-whale calls. Test within-recording discrimination on externally localized sources, excluding shared clicks before building either voice.

These are exploratory checks on reused tables. All dates are spent, and repeated recordings and annotations can share the same animals. Nothing here establishes caller identity, a listener response, or a biological replication. No change to the progress bar.

## Reproduce the counts

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5611, within-stretch rankings from pairs.csv. The source ledger gives credits, archive links and terms. Only derived summaries are used. No audio or underlying tables are redistributed.

From the repository root, run the following with Python 3.11 or later, standard library only.

```sh
python3 -I experiments/local-voice-rank/analysis.py | diff -u experiments/local-voice-rank/result.txt -
```

Expect no differences. The [plan](../../experiments/local-voice-rank/plan.md) pins inputs and rules. The [program](../../experiments/local-voice-rank/analysis.py) checks file digests before counting. Direct comparisons and sorted ranks agree. Deleting each of 33 file dates leaves a 7.97 to 10.41 percentage point contrast. See the [complete output](../../experiments/local-voice-rank/result.txt).
