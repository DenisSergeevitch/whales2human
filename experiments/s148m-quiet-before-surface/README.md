# T-4435 · Surfacing after a gap in marked regular clicks

29 December 2026 · @SeiOkami with Codex · [#4658](https://github.com/DenisSergeevitch/whales2human/pull/4658)

**Inconclusive on reused Norwegian records.** On 793 submerged landmarks across 16 grouped dates and 24 tags, the held-block, equal-block Brier loss was 0.09807659 from prevalence, 0.07802040 from depth, recent motion and time since a shallow mark, and 0.07859898 after adding a gap in marked regular clicks. The cue improved the score on eight blocks and worsened it on eight (exact sign-test `p = 1`). Behavior minus cue was −0.00057859, compared with the planned improvement of at least +0.002. It was −0.00076719 after excluding the largest block from training and testing and refitting. Dropping only each block's test score in turn gave mean differences from −0.00142896 to +0.00002612.

A visit was marked in the next five minutes after 12 of 45 quiet landmarks and 75 of 748 other landmarks. Four of 16 blocks had at least three landmarks in each cue arm, below the planned floor of six; 11 blocks had no quiet landmarks. At a probability threshold of 0.5 the movement-history forecast missed 69/87 visits and the cue forecast missed 64/87. Brier loss is the primary score because it compares the predicted probabilities directly.

## Difference from past-window counts

The observer uses ten complete prior minutes of regular-click marks at a submerged landmark to forecast a depth mark less than 2 m in the next five minutes. The wearer's depth is available at the start of the landmark minute. Its click mark for that minute becomes available later. We used past movement and elapsed time as the competing explanation. [Parent #4435](https://github.com/DenisSergeevitch/whales2human/pull/4435) measured joint misses in the same past watch. The [Norwegian click-gap check](../click-gaps/norway-plan.md) considered shallow marks within completed gaps. The different time ordering here is what makes the prediction prospective at each landmark.

## Source and exclusions

[S148M](../../SOURCES.md#s148m-norwegian-minute-records) reuses the data of Saana Isojunno, coauthors and the Norwegian field teams under CC BY 4.0. These archive groups were previously used by [#4435](https://github.com/DenisSergeevitch/whales2human/pull/4435). [#148](https://github.com/DenisSergeevitch/whales2human/pull/148) established recording origins for overlapping tags. Related tags stayed in the same test block. Among otherwise considered landmarks, 328 were already shallow, 490 lacked a complete depth window, 190 lacked a previous shallow mark in a contiguous run, and 24 lacked complete regular-click coverage. Four tags were omitted because sonar appears in nominal baseline. Depth is sampled once a minute, so brief visits between marks can escape the outcome. The cue covers the annotators' regular-click marks and the forecast concerns one tagged animal's movement.

## Pre-score plan and post-score unit repair

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/70d0fb5adb6495bad43e0d4097263d5ec9aa48ff/experiments/s148m-quiet-before-surface/plan.md) used a `[0,1]` fraction. The first implementation applied that range to `RC_prop` in its original seconds per minute. It retained only 45 landmarks, all quiet, and yielded prevalence 0.28258028, behavior 0.31553237, and cue 0.33780966. The coverage floor failed. [The unit repair](implementation.md#input-units-correction-after-the-first-run) divides by 60 before enforcing the fraction range. It was recorded in commit [`92b7e98729dac27c09dcb1e62411762c89432c5e`](https://github.com/SeiOkami/whales2human/commit/92b7e98729dac27c09dcb1e62411762c89432c5e) after the first score and before the corrected replay. The corrected result is exploratory.

## Scored blocks

The block label is the earliest tag identifier of the block, which can be an ineligible tag. Losses are held out by block and `misses` count visits with predicted probability below 0.5. Tag identifiers and counts are aggregate provenance.

| Block | Scored tags | Landmarks | Visits | Quiet (visits) | Prevalence Brier | Behavior Brier | Cue Brier | Behavior and cue misses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw05_196a | sw05_196a | 95 | 7 | 0 (0) | 0.070021 | 0.079653 | 0.082304 | 6, 6 |
| sw08_152a | sw08_152a | 15 | 2 | 0 (0) | 0.116088 | 0.044957 | 0.032780 | 0, 0 |
| sw09_141a | sw09_141a, sw09_142a | 37 | 8 | 6 (4) | 0.181716 | 0.163163 | 0.171686 | 7, 7 |
| sw09_153a | sw09_153a | 74 | 12 | 0 (0) | 0.139086 | 0.088666 | 0.080416 | 7, 5 |
| sw09_160a | sw09_160a | 21 | 1 | 0 (0) | 0.049548 | 0.026634 | 0.020528 | 1, 0 |
| sw10_147a | sw10_147a | 86 | 9 | 20 (5) | 0.093745 | 0.081877 | 0.091526 | 8, 8 |
| sw10_149a | sw10_149a, sw10_150a | 106 | 13 | 0 (0) | 0.107791 | 0.081001 | 0.075706 | 9, 8 |
| sw16_126a | sw16_126a | 13 | 2 | 5 (0) | 0.132102 | 0.125688 | 0.135114 | 2, 2 |
| sw16_130a | sw16_130a, sw16_131a | 38 | 4 | 0 (0) | 0.094215 | 0.062285 | 0.057998 | 3, 3 |
| sw16_134a | sw16_134a, sw16_134b, sw16_135a, sw16_136a | 68 | 12 | 0 (0) | 0.150503 | 0.111818 | 0.105978 | 10, 9 |
| sw17_179a | sw17_179a, sw17_180a | 48 | 6 | 13 (2) | 0.109607 | 0.087610 | 0.096958 | 5, 5 |
| sw17_182a | sw17_182b | 14 | 2 | 0 (0) | 0.123521 | 0.146598 | 0.153578 | 2, 2 |
| sw17_184a | sw17_184a | 25 | 1 | 0 (0) | 0.043727 | 0.041229 | 0.045137 | 1, 1 |
| sw17_186a | sw17_186a, sw17_186b | 97 | 6 | 1 (1) | 0.061123 | 0.049715 | 0.049082 | 6, 6 |
| sw17_188a | sw17_188a | 22 | 2 | 0 (0) | 0.083059 | 0.048857 | 0.048680 | 2, 2 |
| sw17_191a | sw17_191a | 34 | 0 | 0 (0) | 0.013372 | 0.008574 | 0.010112 | 0, 0 |

## Replay

Use Python 3 with `rdata` 1.1.0, pandas and NumPy. `INPUT` is the user-provided S148M file at the digest in the [plan](plan.md). `SCRATCH` is a pre-existing writable directory outside the public tree. The original replay uses the Git revision containing its archived code. No inputs are downloaded by these commands.

```sh
python -I experiments/s148m-quiet-before-surface/replay_original.py INPUT SCRATCH
python -I experiments/s148m-quiet-before-surface/score.py INPUT
python -I experiments/s148m-quiet-before-surface/check.py INPUT
```

The original replay reports `CHECK PASS: 45 landmarks, 12 visits, 5 blocks`. The corrected checker reports `CHECK PASS: 793 landmarks, 87 visits, 16 blocks` and `Brier base=0.09807659 behavior=0.07802040 cue=0.07859898`. It rebuilds the landmarks and the fit with a separate implementation. A private `--private-miss-log` option in `score.py` writes source locators for the visits missed by either forecast.

## Next test

Use independent tagged encounters with documented acoustic coverage, exposure history and enough submerged landmarks in both cue arms. Test the same decision rule without reopening these groups. This branch offers no evidence of acoustic cue utility for a new whale or a new watch.
