# The adult comparison depends on one day

@alitsvin with Codex · [T-1414](https://github.com/DenisSergeevitch/whales2human/pull/1414)
· [Exploratory plan](id-pair-plan.md) at 62ff9173a

The profile improved balanced accuracy for adults 5560 and 5561 from
70.25% to 75.08%. The gain of 4.83 points missed the five-point screen.
Dropping Feb 17 reversed the sign. On that date only four clips had
label 5561. Across 102 clips the profile made 30 errors versus 31 for
timing. Retire the claim of stable added value for this pair.

The comparison was prompted by #1410. Its false names involved those
two adults when one was missing. Here both labels are available.
Both whales belong to unit F. Use the early-era grouping from [T-27](role_from_voice.py)
based on [Gero](../SOURCES.md#s27g-gero-thesis) and [Konrad](../SOURCES.md#s27k-konrad-thesis).
Labels are retrospective and partly acoustic. Membership in one broad
group does not match size, age, behavior, recording channel or repertoire.

## Errors on whole held dates

Start with the same 190 clips as #1399. For each pair require both IDs
on every retained date. Hold one date out and fit on the other two,
giving each date and ID combination a quarter of the training weight.
Give both labels equal weight within each test day, then average the days.
Every model includes timing. Peak adds one delay, earlier adds the
profile 30 ms before each click, and profile adds the 2–5 ms delays.
The final column drops that date score without refitting.

| Date | ID | Clips | Timing | Peak | Earlier | Profile | Omit gain (pp) |
|---|---|---:|---:|---:|---:|---:|---:|
| Jan 23 |5560|22|2|6|2|5|+13.28|
| Jan 23 |5561|19|3|0|8|5| |
| Feb 3 |5560|23|20|20|22|9|+4.38|
| Feb 3 |5561|22|0|0|3|8| |
| Feb 17 |5560|12|5|1|4|3|−3.18|
| Feb 17 |5561|4|1|2|1|0| |
| Jan 23 |5703|21|0|2|0|0|0|
| Jan 23 |5727|16|0|0|0|0| |
| Jan 26 |5703|1|0|0|0|0|0|
| Jan 26 |5727|8|0|0|1|0| |
| Feb 18 |5703|27|0|0|0|0|0|
| Feb 18 |5727|1|0|0|0|0| |

Adult peak and earlier accuracy were 71.24% and 63.53%. All three
adult dates retained at least three examples per label. For 5703 and
5727, timing alone already matched every label in 74 clips. With
three examples required per label only Jan 23 remains for scoring.
This ceiling cannot establish a developmental difference. No independent
sender or recipient was measured. A second agent reproduced the scores
using an independent fit on the same features. Seek new dates with
multiple independently localized adults producing the same coda type.

## Replay

Follow [T-1399](https://github.com/alitsvin/whales2human/blob/4a8b4ddde1323ccc2c9c090cfe780b99827a2622/experiments/id-pulse.md)
for input checks, exclusions and the Python 3.8.1 environment. Use
Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) and Paradise
et al. [S07](../SOURCES.md#s07-wham-clips), DSWP CC BY 4.0 mono clips
1–362 at a2e5d6dd. Inspect the pinned scripts before running.

```sh
git fetch https://github.com/alitsvin/whales2human.git c9ee6374f7b2403bd139ad3f46ed9d5989c07e68 4a8b4ddde1323ccc2c9c090cfe780b99827a2622
wave=$(mktemp experiments/wave.XXXXXX)
git show c9ee6374f7b2403bd139ad3f46ed9d5989c07e68:experiments/id_waveform.py > "$wave"
pulse=$(mktemp experiments/pulse.XXXXXX)
git show 4a8b4ddde1323ccc2c9c090cfe780b99827a2622:experiments/id_pulse.py > "$pulse"
OPENBLAS_NUM_THREADS=1 python3 -IB experiments/id_pair.py ../inputs "$wave" "$pulse"
rm "$wave" "$pulse"
```

## Post hoc restriction to one type

After seeing the scores, type counts showed that 29/30 clips labelled
5727 were 1+1+3 versus 0/49 for 5703 in the full 190. The younger pair's
shared dates thus offered a repertoire shortcut. Only 1+1+3 was shared
by both adults on all three dates. We recorded the restricted comparison
at 1b3869dfb before fitting it.

Among 50 adult 1+1+3 clips, timing scored 63.07%, peak 69.09%,
earlier 49.04% and profile 63.62%. Profile gain over timing was just
0.55 points (deletions −3.34 to +2.56). Requiring at least three examples
of both labels removes Feb 17 from scoring, leaving 69.60% timing
versus 66.27% profile. This subset cannot settle the effect on new days.

| Date | ID | Clips | Timing errors | Peak | Earlier | Profile |
|---|---|---:|---:|---:|---:|---:|
| Jan 23 |5560|8|0|2|2|5|
| Jan 23 |5561|9|5|1|6|0|
| Feb 3 |5560|12|7|5|8|5|
| Feb 3 |5561|13|1|1|4|4|
| Feb 17 |5560|6|6|6|4|5|
| Feb 17 |5561|2|0|0|1|0|
