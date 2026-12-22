# Does the score still depend on the possible echo?

T02 · @vectorvp · 22 December 2026 · [Plan](priority-plan.md) · [Earlier comparison](split-results.md) · [Candidate IDs and times](split-results.md#candidate-times)

**The two-second cue lost its advantage on both splits in 17 of 26,624 choices without ID 19.** We omitted one of the 13 jointly detected starts at a time, then varied the eleven extras other than ID 19. Sixteen of the 17 losses omit a possible continuation at 17.514 s in CETI23-223 (ID 8). One omits the group at 9.184 s (ID 6) in the same file. All 17 count another possible continuation in that file, ID 21 at 21.342 s, as a start.

The [previous study](https://github.com/DenisSergeevitch/whales2human/pull/1347) found that every one of the 695 shared losses in its stress test included ID 19 (CETI23-222 at 182.108 s). That still holds **when all 13 joint groups stay in**. Repeated gaps made ID 19 a possible echo. A [waveform check](../../theories/current/remote-shortage.md#related-evidence-from-review) did not support a simple echo. Here we tested what happens if just one joint group is dropped. The [prediction](priority-plan.md) that ID 19 would still be necessary failed.

## What changed the score

The baseline uses the apparent voice’s own recent activity and earlier activity from other voices. The second model also uses whether another apparent voice finished a coda in the preceding two seconds. A loss means nonpositive gain in held-out log score, in nats per observed return. We refit both models for every training fold with the original clocks, exclusions and risk sets.

In the smallest failure without 19, keep the 12 joint groups other than ID 8, then add 16, 18, 20 and 21. No smaller set of extras loses on both splits in the single-omission test without 19. The table changes only two groups that the [parent analysis](../remote-shortage-checks.md#added-after-an-internal-review-before-merging-21-december-2026) flagged as possible tails. They begin 123 ms and 66 ms after marked endings with similar pulse spacing.

| ID 8 | ID 21 | Mask | Returns | T-1056 gain | Conservative gain |
| --- | --- | ---: | ---: | ---: | ---: |
| Out | Out | 696191 | 203 | +0.002943 | −0.005230 |
| In | Out | 696319 | 204 | +0.004386 | −0.004384 |
| Out | In | 1744767 | 204 | −0.000563 | −0.009125 |
| In | In | 1744895 | 205 | +0.000928 | −0.008278 |

On the T-1056 split, the new return at 21.342 s in the third row contributes −0.5573 nats. The total over all 204 returns is only −0.1149. Restoring ID 8 adds a return worth +0.1868 nats. Other scores change with histories and refitting. In the third row, conservative block B10 contributes −2.5035 nats over 137 returns and the other five contribute +0.6421 over 67. Equal fold weights give positive gains on both splits for this case.

The only failure omitting ID 6 keeps both tails and adds 14, 16, 18, 20 and 21. It barely crosses zero on T-1056 (−0.00001003, mask 1753055). Restoring 6 makes an existing mark at 10.022 s scorable and gives +0.000814. None of the other eleven single omissions gives a shared loss without 19.

## Full comparison

Each row varies every subset of IDs 14–25 after fixing the listed joint groups. Each half varies the other eleven extras. All original-split losses also lose on conservative blocks. The two examples were chosen from the earlier results and are separate from the single-omission test.

| Joint groups kept | Choices per half | Shared losses without 19 | Minimum T-1056 gain | Shared losses with 19 | Minimum T-1056 gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 13, published control | 2,048 | 0 | +0.000814 | 695 | −0.006932 |
| Each set of 12, pooled | 26,624 | 17 | −0.000666 | 7,985 | −0.008111 |
| IDs 3, 5, 7 (mask 84) | 2,048 | 25 | −0.001094 | 1,061 | −0.008321 |
| IDs 3, 4, 5, 7, 9, 10, 13 (mask 4956) | 2,048 | 113 | −0.002574 | 1,384 | −0.009494 |

In the seven-group example, the three smallest shared failures without 19 add 21 plus any two of 16, 18 and 20. In the three-group example the smallest adds all four. With **equal fold weights**, just one of 65,536 choices loses on both splits, the seven groups plus 14, 16, 18, 19, 20 and 21 (mask 2011996). Its gains are −0.001260 and −0.000092, respectively. No single omission gives a shared equal-fold loss. The fitted cue coefficient stays negative throughout.

## Which starts to check

**Post hoc.** We checked all 66 pairs among the twelve extras. IDs 19 and 21 are the only pair with at least one member present in every shared loss across the 16 joint sets. No single extra is always present. Both fall outside the joint timing set. A disputed group can still be part of an existing sequence, even if two searches find its clicks.

| Treatment of 19 and 21 | Choices | Losses on both splits | Losses only on conservative blocks |
| --- | ---: | ---: | ---: |
| Neither 19 nor 21 | 16,384 | 0 | 5,432 |
| 21 only of the pair | 16,384 | 155 | 11,204 |
| 19 only of the pair | 16,384 | 3,475 | 11,902 |
| Both 19 and 21 | 16,384 | 7,650 | 8,623 |

For independent annotation, prioritize 19 and 21. Review 21 alongside 8 and their preceding sequences. Include 6 for the near-zero alternative. Blind the reviewer to our targets and scores and mix in known starts, continuations and replicas. Allow abstentions. The [earlier waveform controls](../remote-reply-blind/README.md) failed calibration. We changed no labels.

These are counts of hypothetical annotations on reused recordings. Even excluding both candidates leaves conservative losses. The test covers 16 of 8,192 joint subsets, gives no probability for any choice and establishes neither the identity of a whale nor reception of a cue. The [T-1056 verdict](../../theories/current/remote-shortage.md) stands.

## Reproduce

Use the [same inputs, credits and dependencies](split-results.md#replay-from-the-source-files). The 33 [S62R](../../SOURCES.md#s62r-remote-codas) recordings from Project CETI and Dominica Sperm Whale Project and first sheets from the University of Haifa team remain external. Grouping uses [S120](../../SOURCES.md#s120-dominica-pulse-intervals) metadata from Mevorach et al. Of 33 files, 20 lack verified dates. Keep possible shared dates together in the conservative analysis. The original 321 pauses include 129 censored cases. The 192 observed returns cover 25 apparent voices in 15 files.

```sh
python3 -I experiments/remote-reply-gap/priority.py "$D" --check 696191 696319 1744767 1744895 1753055 1753087 2011996
python3 -I experiments/remote-reply-gap/priority.py "$D" --csv "$D/priority.csv"
```

The [script](priority.py) checks all 66 input digests and the ordered candidate sample keys through [the merged replay](replay.py). The first command refits with T-465 as a check. The second prints losses, minima, smallest cases and common extras, and writes a fresh CSV. Omit `--csv` and its path for printed output only. Select `--joint 8063 8159` for just the omissions of 8 and 6.

Codex designed, ran and checked this analysis for @vectorvp. An independent integer-clock check and a native solver agreed with the replay on return counts and score signs in every case. The largest absolute gain difference was below 4 × 10⁻¹³. The closest event-weighted gain to zero was 4.54 × 10⁻⁸, outside the 10⁻⁸ review threshold. All 4,111 masks shared with the earlier grid reproduced exactly. The same recordings underlie both calculations.
