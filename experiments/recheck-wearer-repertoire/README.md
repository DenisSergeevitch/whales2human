# T-1443 · One opportunity separates three predictions for the next coda

**Feasibility audit.** We reproduced the [#2709 correction](https://github.com/DenisSergeevitch/whales2human/pull/2709), keeping 145 of 155 annotated wearer returns across eight connected groups. Of those, only **one** had three different predicted types. The wearer's return matched its own last form, **1/1**, against **0/1** for the intervening form and **0/1** for the older own majority. Neither rival can be assessed with this support.

@SeiOkami with OpenAI Codex · [#3001](https://github.com/DenisSergeevitch/whales2human/pull/3001) · [frozen plan](plan.md) · [first commit](https://github.com/SeiOkami/whales2human/commit/8d35a334308fe93ee25cb6096d275b17d3f78a3d)

## Reproduced parent selection

The parent kept 145 marked returns, excluding six cases with a possible cross-tag duplicate wearer assignment and four outside tag attachment. The intervening form differed from the wearer's previous form 65 times, with ten matches to the intervening form. These are checks against already published counts.

## Three different predictions

At the wearer's next marked onset, P predicts the type of its last call, H predicts the intervening form on the same tag, and M predicts the form that occurs in at least two of the wearer's three calls before P in the bout. The next call is scored only when these predictions name three different types.

| First reason for abstention | Returns |
| --- | ---: |
| H outside P's date and bout | 2 |
| Fewer than three earlier wearer marks | 10 |
| Earlier wearer mark fails integrity screen | 37 |
| A candidate or history mark is outside the five named forms | 38 |
| No older majority | 0 |
| Fewer than three distinct predictions | 57 |
| Cue onset tied | 0 |
| **Eligible** | **1** |

The eligible case is on 2 March 2015. Its H mark did not overlap another listing, and X shares P's published bout. These sensitivity screens give the same result. The older other-voice decoy comparison has zero eligible cases. Removing the only contributing date or group leaves zero cases. The 56 corrected parent cases from that group are 39% of the parent cohort. The planned minimum was 12 eligible cases in at least three connected groups, with at least six combined H or M matches across at least three groups.

| Recording date | Parent corrected | Three-way eligible |
| --- | ---: | ---: |
| 2014-04-16 | 6 | 0 |
| 2014-04-24 | 4 | 0 |
| 2014-04-29 | 3 | 0 |
| 2015-03-02 | 56 | 1 |
| 2015-03-19 | 11 | 0 |
| 2015-03-26 | 15 | 0 |
| 2015-03-31 | 12 | 0 |
| 2015-04-01 | 18 | 0 |
| 2015-04-07 | 4 | 0 |
| 2015-04-10 | 9 | 0 |
| 2016-04-12 | 3 | 0 |
| 2016-04-24 | 4 | 0 |
| 2016-05-12 | 0 | 0 |
| 2016-05-13 | 0 | 0 |

The eight connected groups contributed 56, 38, 25, 9, 6, 4, 4 and 3 corrected parent cases. Only the group with 56 contributed a three-way comparison.

## Evidence limits

The source is Assayag, Gero, Paradise and Diamant's [S19A reannotation](../../SOURCES.md#s19a-retagged-deployment) of Dominica Sperm Whale Project recordings. Dates and connected wearers are grouped, with other tags and reannotations treated as views of the same encounter. The source has incomplete coverage and retrospective form, wearer and bout labels. The half-second margin is from the tag's own annotation clock. It cannot establish hearing or independently identify the sender. The duplicate screen catches some assignment problems. Shared activity and changes in local repertoire remain plausible. The replay knows the target is a wearer onset and uses retrospective attachment and duplicate checks for the cohort. Altering the X type and replacing later marks left the forecast features unchanged within that fixed cohort.

The result leaves the parent's copying-rate estimate and the discovery table unchanged. A useful new test needs continuously annotated encounters with both callers localized, several independently supported histories where these three predicted types differ, and evidence of receiver exposure.

## Replay

Use Python 3.11+ and the [pinned S19A CSV and attachment table](plan.md#input-and-parent-reconstruction). The programs verify both digests. In the sparse worktree they read the tracked attachment table from the pinned base Git blob. From the worktree, pass the path to your copy of the S19A CSV.

```sh
python -I experiments/recheck-wearer-repertoire/score.py S19A.csv
python -I experiments/recheck-wearer-repertoire/check.py S19A.csv
```

The chronological checker shares no code with the scorer and uses exact decimal timing for thresholds. The two programs agree on the aggregate comparisons, all 155 private case classifications and the three history marks for the eligible case. OpenAI Codex authored both implementations. Source rows and case locators stay private.
