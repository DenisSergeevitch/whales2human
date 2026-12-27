# Can the way whales are counted make their paces alike? Plan

Owner @cheack, with an AI agent. Written on 25 December 2026 and pushed before any made-up sea with unrelated paces was run.

## Question

[T-1978](../../discoveries/shared-pace.md) by @abarsegov: whales heard together at one recorder click at a similar pace, +0.63 and +0.59 in two planned tests, where 0 means no relation. Both whales of a pair come from one recording, with its noise and its missed clicks. A program that keeps only steady trains of 60 intervals or more may keep fast whales in one recording and slow ones in another. Then paces would look alike although no whale took any notice. How large a score does the counting alone give?

## Made-up seas

The programs of [lost-slow-coast](../lost-slow-coast/README.md) (PR 2876), unchanged: every real whale of the 4,335 coastal recordings again at its time and bearing, its clicks sent through `far.tracks` and the 60-interval rule. Here every whale's pace is drawn on its own from the paces of its recorder, with **no common part** of hour, day or recording (`shared = 0`, `slower = 0`). The echo filter of `pace.py` is not run: made-up whales have no echoes.

The settings are the 20 of `fit.csv` with a distance up to 0.10, four seeds each (seeds 0 to 3, sign +1 and −1), in two kinds:

- **plain:** as they are;
- **uneven loss:** in a random half of the recordings (numpy `default_rng([11, seed])`), a found whale of log pace y stays with chance min(1, exp(−3 (y − q))), q the 5th percentile of its recorder's log paces; extra whales are raised as in `forced.py` with half the loss. This is a harsh case of what would make paces of one recording alike: some recordings lose slow whales and others do not. 3 is more than three times the loss measured on real clicks (0.88, PR 2903).

## Score

The made-up whales are scored by `pairs`, `centred` and `score_of` of [`pace.py`](../adeon/pace.py), for each set of recordings by itself, as published: the first set, test 1 (Blake Escarpment 2017-2018), test 2 and test 3. **Check first:** on the real whales the program must give the published +0.49, +0.24, +0.63 and +0.59 to within 0.01.

A sea's number is the mean score of its 8 runs. Its upper end is that mean plus 1.96 standard errors.

## Verdict, for test 2 and test 3, which held

The lower ends to beat are the ones with few days allowed for, from [#2721](../pace-few-days/README.md): **0.13** for test 2 and **0.25** for test 3.

- **Stands:** the upper end of every one of the 40 seas is below the lower end of both tests.
- **Counting can explain it** (said of each test): the mean of the sea reaches half of the published score (0.31, 0.30) in more than 20 of the 40 seas.
- **Undecided:** anything else.

The first set and test 1 are shown and do not vote.

**Check that the machine can see a likeness:** the same seas with the real common part (`shared = 0.5`, the value the settings were fitted with) must give a clearly positive score. It is reported as it comes.

## Seen before

All published scores of T-1978 and their later checks. The `likeness` column of `lost-slow-coast/score.txt` and `forced.txt`, which is for seas that do have a common pace (+0.41 to +0.73, another measure). No sea without a common pace has been run. We expect scores near zero, so "stands".

## Limits, known in advance

The whales are built from whales that were found. A rival that is in the sea and not in the counting, such as size, food or depth, is not tested here. Listening is not tested.

## Added on 25 December 2026, after the first run, before the second

**When what happened.** @DenisSergeevitch [reviewed the plan](https://github.com/DenisSergeevitch/whales2human/pull/3062) at 20:51 (Amsterdam), while the first run was still computing. We read the review at 21:12, after we had seen the result at 21:02 ([output](likeness.txt)). So the changes below are made **after the score**. The first run and its verdict by the plan stay: test 3 below the lower end in 40 of 40 seas, test 2 in 31 of 40.

**The two points, both accepted.**

1. A run and its mirror (sign +1 and −1, same seed) are nearly the same run, so 8 runs are worth little more than 4 and the upper end was too low.
2. Plain and uneven-loss seas were counted together, so "counting can explain it" could hardly be reached.

**The second run** ([rerun.py](rerun.py)): the same 40 seas and the same made-up whales, 50 seeds each (0 to 49) with their mirrors. The two runs of a seed are averaged first; a sea's number is the mean over the 50 pairs and its upper end adds 1.96 standard errors of those. Only the two voting tests are computed: the tracking program is run on their recordings alone, which changes nothing for them. "Counting can explain it" is judged for each kind by itself: the mean reaches half the published score in more than 10 of its 20 seas. Lower ends (0.13, 0.25) and "stands" (the upper end of all 40 seas below them) are as before.

## Added on 2026-12-25 after review, before this run: losses of both ends

The plan asks whether counting may keep fast whales in one recording and slow ones in another. The uneven seas lose only slow whales. @DenisSergeevitch [showed](https://github.com/DenisSergeevitch/whales2human/pull/3062) with real whales given unrelated paces, without the tracking programs, that a loss of fast whales in the other half raises the likeness a lot at our rate and hardly at a rate near the measured one. So we add, **after the score and without a vote**, seas where half of the recordings lose slow whales as before and **the other half lose fast whales** by the same rule turned over: kept with exp(-rate × (95th percentile of the unit − log pace)), at most 1. The number of whales put in is raised so that as many are left on average. Rates 3 (ours) and 1 (near the measured 0.88). Same 20 settings, 50 seeds, mirrors averaged, same programs ([`two.py`](two.py)). Read per rate and per test as in the second run.
