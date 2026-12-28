# Can two ships be heard at once at HAT2018-381? A trial with a rule to stop

Written on 27 December 2026, before any recording with two ships was opened. It comes before the plan. If the trial stops, there is no plan.

**Why two ships.** One passing ship cannot tell a turn of the recorder from an error of its own way. Two ships in the same minutes share the turn and not the error.

**Days.** The 21 days of this recorder that T-3158 has read (`experiments/whale-minutes/ships-days.txt`, 22 June to 26 October 2018). The other 124 days stay closed. Of them only the ways of the ships are read, never the sound.

**Which stretches.** Three minutes of a recording. Two ships faster than 3 knots are within 8 km and 30 degrees or more apart, both ways pass the rule of T-3294 (100 m and 15 s change the drift by less than 0.2 degrees a minute), and no third ship is nearer than 1.3 times the farther of the two.

**What "heard" means.** Sound is taken in blocks of 15 s. In each block two directions are fitted at once, each within 24 degrees of the way of its ship. A ship is heard in a block if its direction adds enough to that of the other one and lies less than 20 degrees from the way, so not at the edge. "Enough" is one number. It is fixed on recordings with one ship, where a second way is put in that belongs to no ship there: at most 5% of such stretches may count as heard. A stretch counts if both ships are heard in 8 of its 12 blocks. A recording counts with one such stretch.

**Stop** if fewer than 27% of the recordings with such stretches count, or fewer than 5 recordings. The reason: some 111 such recordings are expected on the closed days, and the test needs 30.

**Not looked at in the trial:** how far the heard directions drift from the ways, for any recording with two ships. The program prints only counts.

**The number, fixed on 27 December 2026 before any recording with two ships was opened: 0.50.** A direction must take up half or more of what the other one leaves over. In 195 stretches of 14 known recordings with one ship, a way that belongs to no ship counts as heard in 5%, and the real ship in 86%. (Corrected after the trial: they are 65 stretches, each asked with three made-up ways.)

**Beside it, without a vote:** the same with both ways fitted over the three minutes at once, limit 0.512, found in the same way.

## Outcome, 27 December 2026: stopped

By the ways of the ships 18 recordings on 10 of the 21 days have such stretches. Four of them are too short to hold a whole one. Both ships are heard in 8 of 36 stretches and in **4 of the 14 other recordings** ([output](results/trial.txt), [counted again](#correction-28-december-2026-the-same-twelve-blocks) on 28 December with the same numbers). The rule asked for 27% and for five recordings. The share, 29%, is just above, the number is below. So there is no plan and no test, and no sound of the other 124 days was opened. The nearer ship is heard in 44% of the stretches and the farther one in 31%, a ship that is alone in 86%. This holds for our way of hearing two ships, [`hear.py`](hear.py). A better one may hear more.

The number 0.50 lets a way of no ship pass in 5.1%, a hair more than the 5% of the rule. That is 10 of 195 tries, 65 stretches with three made-up ways each ([program](limit.py), written down after the trial, [output](results/limit.txt)). A higher number would only let fewer recordings pass, so the outcome stays.

The rule is commit [bb79c055df](https://github.com/DenisSergeevitch/whales2human/commit/bb79c055df), the number and the program [4bdee5f473](https://github.com/DenisSergeevitch/whales2human/commit/4bdee5f473), both before the run. The outcome came with [54abd35a52](https://github.com/DenisSergeevitch/whales2human/commit/54abd35a52). At that time these commits were only on our own computer. They became public together with this pull request, so the rule was written before the run but not published before it.

## Correction, 28 December 2026: the same twelve blocks

@DenisSergeevitch saw in [review](https://github.com/DenisSergeevitch/whales2human/pull/4021#pullrequestreview-6524441901) that the program did not do what the rule says. The rule wants both ships in 8 of *the same* 12 blocks. [`trial.py`](trial.py) counted each ship by itself and took the smaller count. That way gives only an upper bound: one ship in blocks 1 to 8 and the other in 5 to 12 would have passed with four blocks in common. The program is put right. The numbers stay the same, because in each of the 8 stretches one of the two ships is heard in all 12 blocks ([output](results/blocks.txt)).

| A direction must add | Both ships in 8 of the same 12 blocks | Recordings | A way of no ship passes in |
| --- | ---: | ---: | ---: |
| 0.50, the number of the rule | 8 of 36 stretches | 4 of 14, 29% | 5.1% |
| 0.52, the first one tried that keeps to the planned 5% | 4 of 36 stretches | 3 of 14, 21% | 2.6% |

The rule asked for 27% and for five recordings. With 0.50 the number is missed, with 0.52 both. **It stays stopped.**

- **Does "heard" mean the same where the number was fixed?** Yes, both programs now use one function. There a way of no ship was asked by itself. Together with the real ship, in the same blocks, it passes just as often, 10 and 5 times in 195.
- **The 5% hold for a stretch, not for a recording.** Each of the 14 recordings with one ship was asked with three made-up ways. In 7 of these 42 pairs of a recording and a way at least one stretch passes, with 0.52 in 3. This does not tell how many of our 4 recordings are false, since a recording has another number of stretches there.
- **No recording is in both,** the trial and the fixing of the number.
- **A third ship, found by ourselves.** The rule wants none nearer than 1.3 times the farther of the two. The program did not see those slower than 3 knots or with a gap in their positions. Without such stretches 26 are left in 11 recordings, and both ships are heard in 4 of 11 (36%) with 0.50 and in 3 of 11 (27.3%) with 0.52. That share is no longer below 27%, so there only the number of recordings, fewer than five, stops the trial. None of the 8 stretches is among those left out. We mark them in the table and leave the choice of stretches as it was.

**To check it without the sound:** the marks of every block, for [both ships](results/trial-blocks.csv) and for [the ship and the made-up ways](results/limit-blocks.csv), and [`blocks.py`](blocks.py), which counts them. The 128 sound files of both, with their links in the archive and SHA-256, are in [this list](results/sound-files.csv).

## What single ships can still tell here

**From 0.31 to 0.40 degrees a minute on, depending on the way of counting, a turn cannot be ruled out as the only cause of the shared course at this recorder. The known ships leave 0.36, inside that range.** All of this came after the scores, from published tables, and has no vote.

How small must a turn be to be out? Whales of other days get a common turn, and we count how often such a season reaches the score of the 65 pairs at `HAT2018-381`, +0.57. A turn is in every drift that was heard, so it must first be taken out of it, and that can be done in several ways. Each way got its own limit, the one with which it denies a turn that is there in 5% of made-up seasons in which the recorder does all: 1,000 for each of seven sizes and two shapes of the turns ([program](bar.py), [output](results/fair.txt)). With it a turn cannot be ruled out from this size on:

| The whales' own drift is made smaller by | One whale of a pair replaced | Both replaced |
| --- | ---: | ---: |
| the root mean square, as in T-3294 | 0.40 | 0.36 to 0.37 |
| the middle size, as also in [#3687](../turn-once/README.md) | 0.38 to 0.39 | 0.31 to 0.35 |
| a likely turn for every single drift | 0.39 to 0.40 | 0.36 to 0.37 |

Degrees a minute. The first number is for normal turns, the second for turns shaped like what ships leave over. Drawing the seasons again moves a number by 0.01 to 0.04.

- **Two things make the range.** Whether one whale of a pair is replaced or both: 0.03 to 0.07. How the turn is taken out: 0.01 to 0.02, and up to 0.05 with both replaced.
- **Why does it matter whether one or both are replaced?** Probably because the whales of the real pairs drift faster, 0.56 in the middle against 0.45 for strangers. That is within what seasons of strangers show, 0.37 to 0.58 ([output](results/spread.txt)). Beside a slower drift a turn shows more.
- **With the same 5% for every way** the sizes lie farther apart, 0.39 to 0.48 by the root mean square and 0.32 to 0.42 by the middle size ([output](results/need.txt)). But the first then denies a true turn in 7 to 13% of the made-up seasons and the second in 4 to 8%.
- **This fits #3687** by @abarsegov. With the 0.36 of the known ships and one whale replaced they get 1.2 to 1.6%, and up to 8.4% when the passages are drawn again. We get 1.0 to 2.7% in that way, and 2.5 to 10.6% with both replaced.

**The 0.36 itself hangs on one passage.** It comes from 20 stretches of 14 passages. One of them gives 43% of the sum of squares, without it 0.28 are left. So new passages would help, but not surely: if they come from the same source as the known ones, 75 of them would show that a turn is smaller than 0.32 with a chance of 25%, and smaller than 0.41 with 56% ([output](results/passages.txt), the known ones are drawn again too). The 21 known days gave 14.

**What the known ships leave over is not the scatter of single directions.** Every second direction alone gives nearly the same, 0.31 and 0.39, and 0.33 is common to both ([output](results/halves.txt)). So it is a turn, a wrong way of the ship, or something that pulls neighbouring directions aside together, such as an echo or another sound. The directions are 5 s apart, so all that lasts longer than some 10 s is in both halves. One ship cannot tell which.

[Commands](../README.md#two-ships-at-once-off-cape-hatteras)
