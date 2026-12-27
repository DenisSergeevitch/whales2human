# Plan: do killer whales swim off when they hear pilot whales, and how fast?

Owner: @NikitaZhidkov, with Claude Code. Written on 2026-12-24, before any movement during or just after a sound was computed.

## Question

[Selbmann et al. 2026](https://doi.org/10.1038/s41598-026-35574-7) played 15 minutes of pilot whale sounds to eight tagged killer whales off Iceland. They report that the whales fled: while travelling they swam at 2.7 m/s instead of 1.5 m/s. We ask two things.

1. Did the whales get away faster than they often do by themselves, given how they swam just before?
2. Was it the pilot whale sound, or would any noise from the same boat do the same?

If yes, how large is the reaction and how soon does it come? This project has no measure of how fast a whole whale reacts to a voice.

Recipient: the tagged whale. Sound: pilot whale sounds, or noise at the same level from the same loudspeaker. Prediction time: the start of the sound. Behaviour: distance covered in a straight line in the next 15 minutes. Expected direction: more.

## Closest results

- The paper's movement model used 24 five-minute steps "from 8 experiments" as its data points and had no term for the single whale. So a few whales are counted many times.
- [T-89](../../theories/failed/positive-control.md) and [open PR #2056](https://github.com/DenisSergeevitch/whales2human/pull/2056) asked a similar question about sperm whales, sonar and killer whale sounds. Both ran out of usable cases (1 of 31 and 4 of 31). They share no animal with this plan.
- T-2555 (dolphins and the whistles of team mates) is another species, place and data set.

We found no use of this paper or its tables in LOG.md, SOURCES.md, theories/ or the titles and texts of the pull requests.

## Rivals and what separates them

| Explanation | What it predicts |
| --- | --- |
| The whales react to pilot whale sound | More distance than usual after the same kind of 15 minutes, and more than with noise |
| Whales speed up by themselves; a slow whale tends to be faster later | No more than at ordinary moments of the same whale, matched for speed before |
| Any sound or the boat ahead does it | More than usual, but the same with noise |
| It had begun before the sound | The 15 minutes before the sound already stand out |
| One or two whales carry it | Gone when one whale is left out |

## Data

Supplement of the paper, licence CC BY-NC-ND 4.0. It is linked and not copied here.

| File | Content | SHA-256 |
| --- | --- | --- |
| `41598_2026_35574_MOESM6_ESM.csv` | Position every 5 minutes, 1,488 rows, 8 whales | `af1b87edd154a33a6000b469e7d14376f2a5094ab4899617239d11a37fe099c1` |
| `41598_2026_35574_MOESM3_ESM.csv` | Published direction score, 15 trials | `973ca45ca6de2f5d9e9ac6f15738161a90bc2938c855ae87433570c532ad4ab6` |

Independent units: **8 whales**, 8 trials with pilot whale sound (three recordings), 5 trials with noise (three recordings), on 5 of the same 8 whales. The two trials with a rising tone cannot be used: the table has no positions during them. All eight whales meet the condition of the claim (a pilot whale trial with full positions before, during and after). Whale oo23_181b has a cruder track, drawn as straight lines between sightings. Whale oo22_228a has a record of only 29 rows.

## What was already seen

- The whole text of the paper, its tables and supplement text. So we know that the authors saw four whales turn away and most speed up. The verdict is therefore a test of a known claim, not a blind discovery. No figure was opened.
- In the tables: column names, row counts, the place of each trial, missing cells, stimulus and order.
- Swimming at ordinary times. The program blanks every step under a sound and for 15 minutes after it, and the rule was tuned on the rest.
- **Not seen:** any speed or distance during or up to 15 minutes after a sound, and any value of the direction score beyond the means printed in the paper.

## Method in words

1. A step goes from one row to the next (5 minutes), as in the authors' program. A trial starts at the first row marked with the sound. The rows are not cut exactly at the start of the sound; from the printed clock times the second trial of a whale can be off by about 2.5 minutes.
2. **Distance made good** is the straight line from the first to the last point of 15 minutes, divided by 15 minutes, in m/s. It is high for a whale that is both fast and straight. **Path speed** is the mean length of the three steps, in m/s.
3. **Ordinary windows**: every row of a whale with 15 minutes before and 15 after, none of these six steps lying in a sound or in the 15 minutes after one.
4. **Expected value**: the whale's own mean over its ordinary windows, plus 0.158 × (made good before − own mean) + 0.471 × (path speed before − own mean). The two weights come from a least-squares fit on the ordinary windows of all whales together, each whale centred on its own mean.
5. **Excess** = made good during the sound − expected value. The main number is the mean excess of the eight whales.
6. **Chance**: draw one ordinary leftover per whale, take the mean, 200,000 times. A whale with fewer than 30 ordinary windows (only oo22_228a) draws from the leftovers of all. p is two-sided. The 95% range is the observed mean minus the 97.5% and 2.5% points of these draws.
7. **Pilot minus noise**: difference of the two excesses in each of the 5 whales that heard both, with chance from two draws per whale.

## Decision rule

**The whales moved** needs all of these:

- mean excess above 0 with p ≤ 0.05;
- with any one whale left out, still above 0 with p ≤ 0.10;
- without both weak records (oo23_181b and oo22_228a), above 0 with p ≤ 0.10;
- with the start moved one row earlier or later, still above 0;
- the same score taken 15 minutes too early does not reach both p ≤ 0.05 and half the main number.

**It was the pilot whale sound** needs all of these: mean difference above 0, p ≤ 0.05 against ordinary leftovers, and Student's t over the five whales of at least 2.132 (5% in the upper tail).

| Verdict | When |
| --- | --- |
| Yes, to pilot whale sound | Both hold |
| Yes to a playback, kind open | Only the first holds |
| No | The first fails and the upper end of the range is below 0.6 m/s, half the published 1.2 m/s |
| Undecided | Anything else |

## Can the rule tell the difference?

1,000 made-up experiments per line. Starts were put at ordinary moments of the real records, so each whale keeps its own rhythm and gaps. An added speed was planted along the course swum before. "Spread" is how much the reaction differs between whales. The published size is +1.0 m/s against noise and +1.2 m/s against no sound.

| Planted | Moved | Pilot over noise | Both | No |
| --- | ---: | ---: | ---: | ---: |
| Nothing | 0.7% | 1.1% | 0.1% | 98.9% |
| Nothing, sounds start when slow | 0.7% | 0.5% | 0.1% | 99.3% |
| Pilot +0.3, noise 0, spread 0 | 14.2% | 8.8% | 5.1% | 83.0% |
| Pilot +0.3, noise 0, spread 0.6 | 32.9% | 15.3% | 11.6% | 56.6% |
| Pilot +0.5, noise 0, spread 0 | 42.6% | 20.8% | 14.8% | 50.0% |
| Pilot +0.5, noise 0, spread 0.6 | 53.6% | 27.8% | 23.9% | 35.0% |
| Pilot +0.7, noise 0, spread 0 | 75.7% | 46.3% | 40.4% | 13.2% |
| Pilot +0.7, noise 0, spread 0.6 | 70.3% | 38.1% | 34.3% | 16.4% |
| Pilot +1.0, noise 0, spread 0 | 93.3% | 75.5% | 72.8% | 0.6% |
| Pilot +1.0, noise 0, spread 0.6 | 91.0% | 59.7% | 57.9% | 2.7% |
| Pilot +1.2, noise 0, spread 0 | 97.1% | 87.8% | 86.2% | 0.0% |
| Pilot +1.2, noise 0, spread 0.6 | 96.2% | 74.6% | 73.5% | 0.3% |
| Any sound +0.7, spread 0 | 74.5% | 1.9% | 1.9% | 15.0% |
| Any sound +0.7, spread 0.6 | 73.0% | 5.3% | 4.9% | 14.2% |
| Any sound +1.2, spread 0 | 97.5% | 2.2% | 2.2% | 0.0% |
| Any sound +1.2, spread 0.6 | 95.6% | 6.6% | 6.6% | 0.4% |
| +1.0 begun 15 min before the sound | 0.4% | 13.6% | 0.3% | 82.0% |
| One whale +3, others 0 | 3.9% | 1.3% | 0.0% | 52.0% |

So the first answer is found in at least 91% of cases of the published size and falsely in 0.7%. The second is found in 60% to 88% and falsely in at most 6.6%, when every whale reacts to any sound but by different amounts. "Pilot whale sound" as a whole is thus somewhat easier to miss than to claim wrongly. A reaction that began before the sound, or one whale alone, is turned down (0.4% and 3.9%).

A plain test that compares the 24 steps with all others says yes in 13% of experiments where nothing happened, and in 65% when sounds start only after a slow spell. The published kind of test for the direction score (stimulus and order, eight whales as groups) says yes in 18% of tables of pure noise. That is why both are redone here.

## Reported beside the verdict, without a vote

- Every whale's speeds, excess and rank among its own ordinary windows, for both sounds.
- **Delay**: the same excess for each of the first six 5-minute blocks. The delay is given as the first block with p ≤ 0.05. It cannot be finer than about 5 minutes.
- A range from the differences between whales (Student's t), since other whales may react differently.
- The published direction score: its means and model again, and an exact test that swaps the two sounds within each of the 5 whales (32 ways, so p cannot be below 1/32 for one side or 1/16 for two).

## What it cannot show

- Direction. The table lacks the place of the loudspeaker, so "away" rests on the published score.
- That the whales took the sound for pilot whales, or were afraid.
- The boat's role beyond the noise trials. The boat was there in both.
- Anything about sperm whales or codas. It is another species, the sound is another species' voice, and it lasted 15 minutes. It can only give a yardstick for the size and the pace of a reaction.
- The movement model of the paper was not run again (it needs R, which is not installed here).

## Commands

```sh
python3 -I experiments/killer-whale-flight/flight.py selftest
python3 -I experiments/killer-whale-flight/flight.py calibrate DIR
python3 -I experiments/killer-whale-flight/flight.py score DIR
```

`DIR` holds the two files above. Needs numpy (2.4.1 used).
