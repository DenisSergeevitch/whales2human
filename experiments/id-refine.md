# The peak shape resolves 26 of 30 ties, but every shuffle matches the gain

@alitsvin with Codex · [T-1430](https://github.com/DenisSergeevitch/whales2human/pull/1430)
· [Exploratory plan](id-refine-plan.md) 4547490a6 · [Replay](id_refine.py)

**The planned shuffle criterion failed.** The gain equalled the 95th
percentile instead of exceeding it. The exception for immovable offsets
did not apply because 174 could move. Only after scoring did we judge
the evidence inconclusive because the control had no power on the ties.

[@yesetsissenov proposed the nearest median](https://github.com/DenisSergeevitch/whales2human/pull/1399#issuecomment-7955268312).
On the six held dates of #1399, estimating between samples improved
mean accuracy by 7.02 points, from 73.64% to 80.67%. All 30 integer
ties disappeared. Interpolation changed no other primary decisions.
But all 999 within-date, within-integer-delay permutations yielded
the very same gain. We cannot attribute the improvement to an
individual acoustic cue.

## Hits, including half credit for exact ties

| Date in 2005 | Clips | Integer | Interpolated | Tied | Correct on ties | Omit gain (pp) |
|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |78|62.5|66|11|9|+7.53|
| Jan 26 |9|9|9|0|0|+8.43|
| Feb 3 |47|29.5|33|11|9|+6.94|
| Feb 7 |12|8.5|11|5|5|+4.26|
| Feb 17 |16|4.5|6|3|3|+6.55|
| Feb 18 |28|28|28|0|0|+8.43|
| Total |190|142|153|30|26| |

The 26/30 result covers just four date-by-delay groups (11, 11, 5 and
3 clips at 149, 148, 149 and 149 samples respectively). These trials
are dependent within groups.

Omissions drop one date score. For 5560 the comparison was 39.5
to 47 hits in 66 trials, for 5561 it was 28.5 to 32 in 45. Scores
stayed at 44/49 for 5703 and 30/30 for 5727. An independent agent
reproduced each daily hit count and tie result.

## Why the control cannot decide

For each clip, fit a parabola through the largest bin of the mean
absolute autocorrelation and its neighbors. Apply its offset in samples
to both training and test clips, with zero at the limits. Predict the
closest median of the other dates for each label. No rhythm features.
Use the same 231 labelled clips from #1399 (362 attempted, 257 matched,
26 unlabelled). The same whole-date exclusions leave 190 eligible for
forced scoring. No new recordings. Catalogue attribution itself used
pulse spacing. No verified caller or recipient.

In 40 date-by-peak groups 174 offsets could move, including 142 scored
clips. Only six of these groups mixed labels. After seeing the flat null
we checked the tied cases separately (958b7a46f). None of the 30 had
a different label available within its shuffle group. All tied targets
were 5560 except on Feb 3 when all 11 were 5561. The null retained that
structure. The identical permutation scores cannot establish absence
of a signal either.

## Two reused subsets

- Strictly earlier training (#1411) gave 76 to 80 hits in 103 clips,
  68.36% to 75.91% equally weighting four dates. The eight ties were
  all 5560 and all became correct. Always breaking ties toward the
  lower ID already achieved this.
- Restricting training and testing to adults 5560 and 5561 producing
  1+1+3 on three shared dates (#1414) gave 29 to 30 hits in 50 clips,
  53.75% to 55.08% equally weighting dates. Here each clip has equal
  weight inside a date, unlike #1414's equal label weights. All 25
  decisions on Feb 3 flipped (13 gains, 12 losses). No original ties.
  This is sensitive to small changes in the reference medians.

## Replay

Use the [T-1399 setup](https://github.com/alitsvin/whales2human/blob/880b5c6a5fc48f13c8b6b7b32637267bf2ecf114/experiments/id-pulse.md)
for Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP CC BY 4.0 mono clips
1–362 at a2e5d6dd. Inspect the pinned scripts. Output vectors contain
integer credit, refined credit, original and remaining ties, refined
credit on original ties, improved and worsened trials.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68 4a8b4ddde1323ccc2c9c090cfe780b99827a2622
wave=$(mktemp experiments/wave.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
pulse=$(mktemp experiments/pulse.XXXXXX)
git show 4a8b4ddde1323ccc2c9c090cfe780b99827a2622:experiments/id_pulse.py > "$pulse"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_refine.py ../inputs "$wave" "$pulse"
rm "$wave" "$pulse"
```
