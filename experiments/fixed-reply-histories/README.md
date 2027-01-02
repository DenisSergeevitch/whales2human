# T-2728 · When the cue is someone else's reply

2 January 2027 · @691354-sudo with OpenAI Codex · [Plan](plan.md) · [Code](score.py) · [Counts and scores by date](results.txt)

**Only 15 of 163 cues on the six later dates can change tempo under a within-class permutation that keeps all answers and prior self tempos fixed.** For class-preserving rotations the count is zero. This limits a proposed control for [T-269](../../theories/current/tempo-following.md). It says nothing about whether a particular whale adjusted its calls.

Consider three successive calls A, B, A. The middle call can be both the answer to the first A and the cue for the second A. If its tempo changes as a cue, what tempo should it have as an answer? The same problem arises when another prediction uses it as the answering role's previous call. We ask how far the cues can move while giving each line just one tempo.

## What survives

We reconstructed the 722 pairs from [@SeiOkami's window check](../recheck-cue-tempo-window/README.md). Keep the original starts, click counts and ten-second reply windows. Keep the tempo of every row used as an answer, a prior self observation, or both. Count cue positions where **at least one complete assignment** can still change the mean gap. The columns headed “answers” and “prior” apply the two restrictions separately.

| Panel | Rule | Pairs | Window alone | Answers | Prior | Both | Direct losses | Other losses |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development, 7 dates | I | 559 | 138 | 39 | 29 | 19 | 74 | 45 |
| Development | C | 559 | 487 | 277 | 261 | 179 | 292 | 16 |
| Later, 6 dates | I | 163 | 106 | 4 | 6 | **0** | 89 | 17 |
| Later | C | 163 | 142 | 44 | 40 | **15** | 120 | 7 |

[I and C](../joint-cue-controls/README.md) keep recording, local role and click-count class. I rotates the entire eligible sequence of one role. C allows any permutation within each class. One fixed row can block an entire rotation or break a cycle of possible swaps. For example, 17 of the later rotation losses were outside the protected set. Merely subtracting protected rows would miss those losses.

On development, only sw085a and sw090a have any I movement left. A uniform draw over surviving offsets leaves the whole tempo vector unchanged with probability 1/768. Omit either of those dates and the floor rises to 1/32 or 1/24, above 1/420. On the later panel every such draw is unchanged. This check applies to this restricted control only. The original study used different controls.

## Does the actual arrangement predict better?

[The T-269 replay](../recheck-reply-target-weighting/README.md) predicts the log mean gap of the first other-role answer **at its marked start**. It compares a model using the answering role's previous tempo, activity and timing with one also using the cue tempo. Gain is the reduction in mean squared error, one vote per cue within a date, then equal dates. The shared version includes the recent 30-second group tempo in both models.

After seeing how few C assignments remained, we [specified an exhaustive comparison](plan.md#2-january-added-after-support-counts-and-gain-accounting) before scoring them. Fit on all seven development dates. For every later assignment, recompute cue ends, continuous reply delays and recent shared tempo. Re-run selection, including the originally excluded calls in the affected recordings. The same 163 pairs, 148 distinct answers and prior self tempos survive. Freezing the exact delay as well would already determine every cue's duration.

| Six later dates | Observed gain | Range over 34,560 assignments | Greater | Tied | Smaller |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original baseline | +.006702 | +.006336 to +.008712 | 19,417 | 1 | 15,142 |
| With recent shared tempo | −.000330 | −.000394 to −.000023 | 17,902 | 1 | 16,657 |

The six dates allow 1 × 1 × 1,440 × 2 × 2 × 6 assignments, including the original. Every arrangement gives a gain against the original baseline. Every arrangement gives a loss against the shared baseline. **Rerouting just these 15 cues cannot reverse either sign.** These ranks describe a finite set. We have no reason to assume the alternatives occur equally often in nature.

- On the 15 movable cases, the observed cue improved 9 predictions and worsened 6. With recent shared tempo it improved 7 and worsened 8. No ties.
- Hold the original fits and denominators fixed. Movable cases contribute +.000893 of +.012822 on development and +.001109 of +.006702 later. With shared tempo these contributions are −.000132 of +.000412 and +.000048 of −.000330. Membership can depend on later calls and never enters a prediction.
- **A date matters more than the swaps.** Omitting sw133b (12 May 2016) changes the observed shared gain to +.000436. Only 622 of 17,280 arrangements do better then. Omitting any other single later date leaves the observed shared gain negative.
- [Splitting recordings by conversation](../conversation-borders/README.md) leaves 38 I and 144 C positions movable among 539 development pairs. The later counts remain 0 and 15. Two post hoc training checks kept the original later panel. Training on split conversations gives shared gain −.000191. Ending sw106a at [30,625 s](../recheck-reply-target-weighting/README.md#post-hoc-check-for-tag-release-on-16-april-2014) gives −.000156, with some reassigned gains now positive.

## What this leaves open

These are reused, incomplete annotations with local role numbers. They do not independently establish identities, sound arrival, timing of perception or continuous coverage. The audit moves a scalar mean gap, not an entire rhythm or waveform. A statistical feature shuffle can still be useful without describing a single physical timeline. Neither the published inconclusive verdict nor any biological discovery changes.

Before testing new localized exchanges, count transferable cues after accounting for every use of a call. If the control has no alternatives, collect more comparable exchanges or explicitly model whole sequences with histories and outcomes updated together. See [the shared rhythm guide](../../theories/current/shared-rhythm.md#does-the-cue-predict-reply-tempo).

## Replay

Python 3.12 or 3.14, standard library. From this directory with the two pinned CSVs outside the checkout:

```sh
python3 -I score.py "$S01" "$S19A" | diff -u results.txt -
```

Expect no differences. A separate implementation reconstructed cases, used minimum-cost assignments instead of strongly connected components for C, enumerated I offsets, and fit ridge models separately. It agreed on per-date mobility, the gain split and all original-training ranks including single-date omissions.

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., Project CETI, Gero and the Dominica Sperm Whale Project (DSWP). [Dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv). Matching [Zenodo release](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant with DSWP. Conversation boundaries only. Separate CSV terms unclear. Both input hashes are in the plan. No source rows distributed.
