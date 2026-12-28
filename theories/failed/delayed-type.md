# Did B copy A’s earlier coda after A changed type?

[T-3730](https://github.com/DenisSergeevitch/whales2human/pull/3730) · @ormeilu with OpenAI Codex · 27 December 2026 · exploratory · [choice guide](../current/coda-choice-summary.md) · [frozen plan](https://github.com/ormeilu/whales2human/blob/e811abc889bfa37c08f36e0554ff09eaaa153723/experiments/delayed-type/plan.md)

**B matched A’s older form 15 times and A’s latest form four times in 36 returns. In 12 of those 15 older matches, B had already used that form in its own last two calls.** Giving the older call extra weight raised average forecast error from .538286 to .545699. Retire this update on these annotations. Whether an identified listener sometimes copies a delayed rhythm remains open.

## Why the two examples differ

In [#3684](https://github.com/DenisSergeevitch/whales2human/pull/3684), B had repeated a type before A switched. Of 18 usable returns, two took a third type. Both matched A’s earlier call. We knew those answers. Here an exact form requires the same type label **and** click count. A changed label in every test. We included switches even when B had changed too or A ended on B’s type. Each forecast uses exactly the same recent B calls and conversation as its rivals.

Two examples illustrate the [frequency problem](repeat-dose.md). Line numbers count the S19A header as 1. The checks below describe the scored examples after the test.

- On 2 March 2015, B’s return at line 623 matched A’s 619. That form already occupied **88/109** valid earlier calls in the stream. Local frequency alone assigned the correct form more probability than the delayed update (101/218).
- On 12 April 2016, B’s 3161 matched A’s 3157. Here the local share was **1/8**. Adding the older form raised the probability from 1/16 to 5/32. The return had four clicks against five in A’s latest. A missed ending could matter here. We have no evidence that one was actually missed.
- On line 26, B repeated its own 23 despite A’s change from 22 to 24. Both A updates lowered the probability of the right answer from 35/44 to 63/88.

Of the 15 older hits, ten matched B’s last form, two more matched B’s preceding form and three matched neither. When **both** A labels differed from **both** recent B labels, the only older hits were the two motivating examples. Repeating B’s latest scored 9/15 there. Across all 36, repeating B scored 23 and choosing the locally most frequent form scored 22.

## What was predictable

At 600 ms after A’s last marked click, predict the first listed start from B in the next ten seconds. Follow the [rules and split](../../experiments/delayed-type/plan.md) for recent calls, conflicting marks and attribution. The 2,856 adjacent pairs lost 1,864 to the initial pair requirements, 272 to history, 587 to A repeating, 68 to other activity at the cue and seven to possible shared clicks or copies. Cutting the lists at issue and inserting B exactly there left all 58 decisions and forecasts unchanged.

| Forecasts | Issued | No return, stream ends early | No return, stream extends | Unclear | Scored |
|---|---:|---:|---:|---:|---:|
| #3684 switch subset | 29 | 6 | 3 | 2 | 18 |
| Additional switches | 29 | 5 | 4 | 2 | 18 |

Missing rows do not imply silence. We score **conditional on a usable return**. Combine the local form distribution before A’s latest start with B’s last two forms (latest weighted twice), half each. Keep this history forecast intact or move 10% of its mass toward A’s latest, equally toward both, or toward the older one. Splitting the weight removes the order information while retaining the two forms and shared activity.

Mean multiclass Brier loss, lower better, equal weight per scored date. The frequency and B-memory forecasts alone scored .624870 and .615801. The older update beat each alone but missed the required .005 gain over their combination and over the split. Hits count exact copies in the indicated subset.

| Test | Returns / dates | Older / latest hits | History | Latest | Split | Older |
|---|---:|---:|---:|---:|---:|---:|
| Primary | 36 / 8 | 15 / 4 | .538286 | .550931 | .543315 | .545699 |
| #3684 subset | 18 / 5 | 11 / 1 | .351438 | .371737 | .338708 | .315679 |
| Omit 2 March | 14 / 7 | 4 / 1 | .551130 | .563523 | .557650 | .561777 |
| Omit both motivating dates | 12 / 6 | 3 / 1 | .502505 | .514696 | .518261 | .531826 |
| Both A labels outside B’s last two | 15 / 6 | 2 / 1 | .566657 | .578016 | .570378 | .572739 |
| Equal A counts | 4 / 2 | 2 / 2 | .261782 | .270085 | .261449 | .262813 |
| Older A ended before last B began | 27 / 6 | 13 / 3 | .617824 | .621600 | .594696 | .577791 |
| Isolated endings and extra delay | 3 / 2 | 2 / 0 | .619464 | .672169 | .645093 | .628016 |
| Decision tree labels | 38 / 8 | 14 / 5 | .526931 | .534695 | .530184 | .535672 |

The older update did help on the original subset and when B’s previous start followed the older ending. The first subset has only four connected groups. Five dates in the primary test have just one return each. March 2 supplies 22/36. Removing each of the five represented groups in turn gives gains of −.022957 to +.037305 over history and −.010450 to +.037951 over latest. Even the sign depends on which groups remain. These are sensitivity ranges. The [date rows](../../experiments/delayed-type/result.txt) use one tag per date.

**Missing last click.** Keeping predictions fixed, allow each return to be any recent candidate form one click longer or its listed self. Even ignoring whether the gaps fit, the best possible gain over the split is −.000030 (worst −.046215). Against history the range is −.029962 to +.005800. This checks only the stated substitutions. Truncated cues can also change the decision itself. The stricter isolation test leaves three returns. Neither test repairs unknown masking or missing calls.

These spent dates provide no independent confirmation. Local roles may pool animals, particularly on 061b. Neither motivating pair identifies B as the wearer. This checks annotations on a recorder clock. There is no independent arrival, source or movement check, and shared activity can change despite the common prefix. Seek continuously covered, independently tracked pairs with verified endings, recipient motion and comparable histories where **both** proposed forms are absent from B’s recent calls, including equal-length switches. Freeze the available forms at receipt before observing the return.

## Replay

The Dominica Sperm Whale Project recorded these calls. Assayag, Gero, Paradise and Diamant released [S19A](../../SOURCES.md#s19a-retagged-deployment). Obtain the pinned CSV outside the repository, link only under uncertain separate data terms. Set CSV to its path. The [plan](../../experiments/delayed-type/plan.md) pins it, the [paired-row list](../../tools/coda-pairs.md) and [attachment bounds](../../experiments/behaviour-labels/README.md) from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture). From the root with Python 3.11+ run

```sh
python3 -I experiments/delayed-type/score.py "$CSV"
python3 -I experiments/delayed-type/check.py "$CSV"
```

Compare the first output with [result.txt](../../experiments/delayed-type/result.txt). Q U and W V give B’s and A’s earlier and latest lines, X the return (0 unlisted). Hits W V U F mark older, latest, B repeat and local mode. Deletions follow group order 1–5. The [second program](../../experiments/delayed-type/check.py) rebuilds the 58 decisions from same-role predecessors, checks each disposition and hit and uses rational arithmetic to reproduce the six primary losses on 36 returns. Same analyst and records. No manual choices during replay.
