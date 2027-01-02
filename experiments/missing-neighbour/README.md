# Selecting linked middle calls predetermines the 642 single-deletion results

**Selection makes both 642/642 results inevitable in these S19A windows.** Each hidden coda already had a partner between the matched endpoints. Every one-sided loss triggered both rules and every shared single loss escaped both. These counts cannot measure recovery of naturally missing calls.

T-3854 · @eugeneasib with OpenAI Codex · [plan](plan.md) · [scorer](check.py) · [counts and checks by direction](result.txt)

## What was hidden

A coda is a series of clicks. One coda can appear in two recorders' lists. [T-3852](https://github.com/DenisSergeevitch/whales2human/pull/3852) checked how duplicate removal changes history. [T-124's audit](../../theories/failed/reply-adjacency.md) compared two definitions of adjacency. Here we ask whether removing a known intervening coda creates convincing false neighbours.

We start with **already linked** calls on two tags, including the calls we will hide. The match list stays fixed. We suppress the middle row or two consecutive middle rows on one tag and withhold their links. A second pass suppresses the corresponding middle rows on both. Given the matched endpoints, the time rule looks for another start within the first tag's elapsed span from the second tag's left endpoint. The order rule looks strictly between the second tag's actual endpoints. Neither counts an endpoint itself.

## Results on S19A

Each cell counts eligible **directed windows**, including both directions. Windows overlap. There were zero false rejections on intact windows and zero misses after one-sided loss for both rules on every date.

| Date | Intact | One hidden | Two hidden | Shared loss, two hidden, misses by time / order |
|---|---:|---:|---:|---:|
| 2014-04-29 | 168 | 150 | 134 | 134 / 134 |
| 2015-03-19 | 4 | 2 | 0 | unavailable |
| 2015-03-31 | 428 | 372 | 320 | 320 / 320 |
| 2015-04-01 | 122 | 106 | 92 | 91 / 92 |
| 2016-05-12 | 16 | 12 | 8 | 8 / 8 |
| Total | 738 | 642 | 554 | 553 / 554 |

The planned order advantage in single-deletion miss rate was zero on each date and after every date omission. The false rejection difference was also zero. **Withhold preference.** The shared-loss control gave two false edges per two isolated deletions versus one per two-row block for order on each supported date. Time gave the same except for 91/92 per block on 1 April.

The exception is instructive. In sw091b, lines 2748 and 2751 span 10.5742 s. Their partners span 10.4632 s. After shared removal the next eligible start is 10.5499 s from the left partner, already beyond the right partner. Time flagged a gap for the wrong reason.

Of 3,933 rows, 1,469 were on the selected a/b tags in 117 records. Of 435 a/b links, 420 qualified. Of 1,240 candidate single-deletion windows, 588 lacked a clean link, four had tied starts on the first tag, two crossed partner records and four had a tied partner endpoint. The selected 642 windows are thus unusually easy cases. This exercise cannot estimate natural recovery or bound how many signals both tags missed.

**S01 dialogues reuses the same five dates.** Both rules rejected 2/774 intact windows and caught 688/688 singles and 609/609 blocks under one-sided removal. Under shared loss both missed 686/688 singles. Time missed 605/609 blocks and order 606/609. An extra partner row can trigger either rule even when the known middle row is gone. These are errors against the first listing, with no independent truth about unlisted calls.

## What the selection guarantees

Following [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3854#issuecomment-8121855913), we counted **322 distinct middle links** across 642 directed windows. Each partner lies strictly inside the partner endpoints and there are no extra intervening rows after shared removal. The time rule also includes every one of these partners on the observed spans. These are checks on the selected windows. The example above shows why elapsed time can differ elsewhere.

In S01 the extra rows are **lines 2114 and 2581**, each with `nClicks = 1`. As a post hoc control we required at least three clicks before forming windows. The recount gives 776 intact, 690 single and 612 double windows, with zero extra order flags. Under shared double loss time still misses 611/612 and order 612/612. The primary comparison retains the original rows.

Append `--audit` to the Python command below to run this post hoc check. The default output still matches [result.txt](result.txt).

## Replay and provenance

From the repository root, using Python 3.12 and the standard library, pass the two unmodified tables in this order.

```sh
python3 -I -B experiments/missing-neighbour/check.py "$S19A" "$DIALOGUES"
```

Compare stdout with [result.txt](result.txt). [S19A](../../SOURCES.md#s19a-retagged-deployment) is the Assayag, Gero, Paradise and Diamant retagging. [S01](../../SOURCES.md#s01-dominica-dialogues) is Sharma and colleagues' sperm-whale-dialogues.csv. Both draw on fieldwork by Gero and the Dominica Sperm Whale Project. [T-3074](../../tools/coda-pairs.md) by @lemonleks supplies the links. SHA-256 checks cover the original tables and the link file with LF endings. The primary comparison reads recording keys, local starts and link information. The extra S01 check also reads click counts. For S01 the first six characters of REC give the tag.

The scorer checks direct scans against insertion ranks for every flag, including synthetic ties, reversed endpoints and strict boundaries. A separate recount enumerated ordered endpoint pairs rather than sliding windows and used exact rational times and the next surviving partner start. All six denominators and both rules' error counts agreed.

No role, voice, hearing or [listener response](../../theories/current/coda-choice-summary.md) was tested. A useful next check would select windows before knowing whether the middle was logged twice and compare them to continuous, independently checked sound.
