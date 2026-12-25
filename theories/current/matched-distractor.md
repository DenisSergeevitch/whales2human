# T-716 · Level matched distractors

**Of 123 near-level contests, shape recovered 92 marks and waveform
roughness scored 94 with half credit for ties.** Inconclusive on the second
date.

[Plan](../../experiments/matched-distractor-plan.md) ·
[Replay](../../experiments/README.md#level-matched-distractors) · [Gubnitsky
et al., S04](../../SOURCES.md#s04-may-recordings) ·
[#716](https://github.com/DenisSergeevitch/whales2human/pull/716)

## Test

Could two earlier clicks distinguish a marked continuation from a nearby
peak at almost the same level? Unlike [#283](https://github.com/DenisSergeevitch/whales2human/pull/283) and [#594](https://github.com/DenisSergeevitch/whales2human/pull/594) we supply both
candidates. Unlike [#636](https://github.com/DenisSergeevitch/whales2human/pull/636) only one track has a history. Once both cuts end,
hide times. Compare each unit pulse to its two predecessors by mean peak
absolute correlation within ±0.25 ms. For roughness, compare the sum of
squared adjacent sample changes in the same normalized pulse to those of its
predecessors by mean absolute distance.

Use all marks from click three onward. Rival centers run 20 to 80 ms either
side in 5 ms steps. Keep the closest peak in level within 3 dB, resolving
ties by distance then time. This uses the answer to build a difficult choice
set. The rival could be a real click or echo. Seek at least 25 contests per
date, over 60% correct and a lead over all rivals per date and after each
recorder deletion.

## What decided it

Of 2,905 possible marks, proximity to other marks removed 33, missing or
unusable windows two and absence of an eligible rival 2,747. Give ties half
credit. The last control shifts both reference centers 30 ms earlier.

| Date | Trials | Shape | Louder | Level distance | Roughness | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 May | 111 | 81 | 62 | 74.5 | 84 | 57 |
| 23 May | 12 | 11 | 4 | 6.5 | 10 | 12 |

Only 12 contests on 23 May, none passing the extra quality screen on both
candidates. Even on 20 May, roughness led. In sw140a clip 15, row 11 click
3, shape preferred a cut 55 ms earlier. Roughness picked the mark. The
largest file, sw140b clip 36, contributed 26 contests and scored 16 vs 22.5.
Without sw140b the totals were 25 vs 25.5 in 31.

First contest per row gave 42 vs 45 in 62. Screening both candidates for
strong unclipped peaks gave 32 vs 34.5 in 44. Displaced references fell
within 6 ms of a mark in 34 contests. On the other 89, shape edged roughness
69 to 67.5. This ordering is fragile. No field detection rate follows.

## Limits and check

Both dates were already studied. Keep each day together and exclude
alternate views as in the launch inventory. No training or independent
replication. First-sheet rows can reflect annotation practice or multiple
paths from one source. No reliable caller identities, assigned listeners or
behavioral outcome. Test independently verified clicks against level-matched
echoes on new dates.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile rescanned each flank
and reproduced all 123 rivals, quality flags and five scores per trial with
explicit shifted inner products. The public script uses ffmpeg and gave
byte-identical output on rerun.
