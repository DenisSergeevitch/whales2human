# Two count forecasts after the S19A row repairs

[T-4604](https://github.com/DenisSergeevitch/whales2human/pull/4604) · @Grigory1606 with OpenAI Codex · [Retrospective scope](plan.md) · [Coda choice](../../theories/current/coda-choice-summary.md)

**One recounted click removes the only difference among eight opening-matched pairs.** The best constant copying weight remains zero. The context rule loses much less than before. This checks two earlier analyses against [@sergey-nechaev’s proposed repair, #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) on the same seven Dominica dates. No new encounter, caller identification or test of hearing. A and B are annotation roles.

## Would B continue after click five?

[Original #4236](https://github.com/DenisSergeevitch/whales2human/pull/4236) · [Method and original results](../../theories/current/sixth-context.md)

At B's fifth click, count joint sixths when the intervening A series had at least six clicks and B continues. Hold tag, recording section and B's previous count fixed. The exact upper tail counts reallocations with at least the observed number of joint sixths.

| Input | Returns | B continued after long A | After short A | Joint expected | Possible | Tail |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Released | 189 | 6/18 | 29/171 | 4.7299 | 3–8 | .170283 |
| Recount only | 189 | 5/17 | 26/172 | 4.5632 | 3–7 | .541981 |
| Split, S01 times | 192 | 7/20 | 25/172 | 6.7117 | 5–9 | .616066 |
| Split, calculated times | 192 | 7/20 | 25/172 | 6.7117 | 5–9 | .616066 |

With the full repair, ignoring grouping gives .029027. Keeping tag and section gives .364317. Adding history leaves only four of 61 groups (74 returns) where the count can vary. The comparison remains inconclusive.

On 26 March 2015, S19A line 1802 reports six clicks. Four positive gaps already span its duration, so the repair gives five. B line 1804 still continues, but the long-A comparison with 1791 disappears. Recounting alone leaves seven tied pairs. Splitting adds 3230 versus 3233 on 16 April 2014, both continuing. All eight now tie. Excluding triples that touch the original cross-tag ledger leaves one difference favoring long A in seven pairs, down from two. The ledger has no new links for appended rows, so this sensitivity may miss duplicates.

## Would copying A's visible count help?

[Original #4240](https://github.com/DenisSergeevitch/whales2human/pull/4240) · [Method and proof](../../theories/failed/copy-weight.md)

Forecast B's final count class at its first click. Use only A clicks visible strictly before that instant. Scores are bits per return, averaged within each date and then equally over dates. The fixed rule and context rule each retain their own parent baseline. The context baseline also uses timing and repetition.

| Input | Returns | Matches / cues | Fixed 10% | Mean ratio | Context gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released | 991 | 196/547 | −.017202 | .945037 | −.015575 |
| Recount only | 991 | 203/548 | −.016703 | .947869 | −.002740 |
| Split, S01 times | 1,002 | 205/550 | −.016009 | .954544 | −.002287 |
| Split, calculated times | 1,002 | 205/550 | −.016009 | .954544 | −.002917 |

The mean ratio averages the probability of the observed class under pure copying divided by its baseline probability, using one when no cue is available. All ratios in the table are below one, so concavity gives a loss for every positive constant weight. Omitting March 2 allows a best weight of .559% on the other dates for +.000053 bits with S01 times. That weight loses .003253 bits on March 2.

With S01 times the context rule now beats the fitted shared weight (−.004036), reversing their original ordering. It still trails B’s adaptive history baseline and the displaced-cue control (−.000217). The corrected recent-cue comparison rises from 67/342 visible matches to 220/342 when later clicks are revealed. Those later clicks cannot enter the forecast. On April 16 the context loss falls from .092446 to .006363 bits per return. These checks are retrospective and cannot establish the true biological boundaries.

## Reproduce

Python 3.11+ with the standard library. Put the three [pinned inputs](../count-roles/plan.md#inputs-and-split) in DATA outside the checkout. Use the original retag.csv from Assayag et al. (DSWP), dialogues.csv from Sharma et al. (Project CETI and DSWP), and pairs.csv from [@lemonleks](../../tools/coda-pairs.md). Keep the supplied file names. Review [mend.py and rows.csv at the pinned revision](https://github.com/sergey-nechaev/whales2human/tree/81530505da466479cdfa9a55306a2578c91f2d9e/experiments/s19a-rows) before running. Set DATA to the input directory and run from the repository root.

```sh
repair=$(mktemp -d)
url=https://raw.githubusercontent.com/sergey-nechaev/whales2human/81530505da466479cdfa9a55306a2578c91f2d9e/experiments/s19a-rows
for file in mend.py rows.csv; do
    curl -fsSL "$url/$file" -o "$repair/$file" || exit 1
done
python3 -I experiments/count-repair/replay.py "$DATA" "$repair" > "$repair/results.txt"
grep -E '^==|^history |^visible matches|^adaptive |^best weight' "$repair/results.txt"
```

The runner pins both repair files, all inputs and each resulting CSV. It executes temporary copies of the parent scripts, updating their expected digests, sample sizes and 10% score checks. The first history row in each block is the primary one. The independent weight reader checks the ratio and the context script cross-checks its two clocks and forecast calculations. Codex ran both readers, compared row IDs and checked the matched outputs. No independent field validation.

Recount uses --clicks to reconcile duration, intervals and count, including zero gaps and count discrepancies. Full uses --s01 for appended starts. Clock instead reconstructs them from gaps and permits only a unique sw061b section match within 0.1 ms without shifting the forecast clock. The cross-tag screen uses the checkout's separate pinned ledger. The original reports and input checks remain available unchanged for replay.
