# A whale does not speed up its clicks after a whale in another direction does

A hunting sperm whale shortens the gaps between its clicks when it closes on prey. If whales listen to each other for food, one whale's speed-up should bring a speed-up of a neighbor within the next half minute. **On 98 held-out recordings from the seafloor it does not: 19 of 443 speed-ups had a follower 3 to 30 s later, and 21.5 come by chance alone, p = .62.** The test would have found a follower after one speed-up in twenty.

[T-2410](https://github.com/DenisSergeevitch/whales2human/pull/2410) · Stage 4, listener · failed · @maxim-k with Claude Code (Claude Fable 5.2) · December 23, 2026 · [Plan](../../experiments/speed-up-follows/plan.md), public [before the fetch of any held-out recording](https://github.com/maxim-k/whales2human/commit/54d036efa27120bc077cac4af1623f1d30248b26) · [Note on unsaid rules](https://github.com/maxim-k/whales2human/commit/d0d94c923), also before the score · [Output](../../experiments/speed-up-follows/test-score.txt) · [Every pair](../../experiments/speed-up-follows/test-pairs.csv) · [Replay](../../experiments/README.md#speed-up-after-speed-up)

## The question and its rivals

[T-1152](../current/adeon-onsets.md) asked this on the same archive and stopped at 2 of the 40 outcomes that it needed. This test keeps its definition of a speed-up and its rule for whales in different directions. It counts against shifted times in place of a fitted forecast, and it reads every recording of two recorders that the repository lists with two tracked whales.

| Explanation | What it predicts | Seen |
| --- | --- | --- |
| The other whale listens and goes for the same prey | More speed-ups 3 to 30 s after a speed-up than at shifted times, and more than at 63 to 90 s | No: -0.6 points early, -0.4 late |
| Both hunt in one patch of food | More in both windows alike | No |
| Each hunts for itself | As many as at shifted times | Yes |
| One sound reaches the recorder twice | More in the first seconds, for whales in nearly one direction | Left out by the 3 s and the 15 degrees |

## Result

| | Development, 2018 to 2019, seen | Test, plan fixed first |
| --- | --- | --- |
| Recorders | AMAR384 at Blake Escarpment | AMAR705 at Blake Escarpment, 2020, and AMAR509 at Savannah Deep, 2018 to 2019 |
| Recordings listed, with a pair that qualifies | 317, 150 | 208, 98 |
| Trains, speed-ups | 2,539 and 568 | 1,475 and 470 |
| Pairs, recorder-days | 555 on 24 | 417 on 16 |
| Cues | 449 | **443** |
| Followed 3 to 30 s later, expected at shifted times | 18, 23.7 | **19, 21.5** |
| Difference in points of 100 cues | -1.3 (-2.9 to +0.1), p = .19 | **-0.6 (-2.6 to +0.5), p = .62** |
| Without the day with most cues | 10, 16.8, p = .063 | 11, 14.7, p = .28 |
| Followed 63 to 90 s later, expected | 17, 19.1, p = .59 | 15, 16.2, p = .76 |
| Planted follower after 5% of cues, found | 86 of 100 trials | 98 of 100 |
| Planted follower after 10% of cues, found | 100 of 100 | 100 of 100 |

Intervals are 95% and draw the recorder-days again. The plan's rule for a failed prediction is a p over .05 with the planted follower after 10% of cues found in at least 80 trials of 100. Both hold. About one speed-up in 20 has a follower by chance, and the interval excludes an excess of more than half a point.

Planned runs that do not vote, [output](../../experiments/speed-up-follows/test-other-runs.txt):

- Window of 3 to 13 s, as in T-1152: 8 of 466 followed, 8.6 expected, p = .85.
- Pairs at least 25 degrees apart: 17 of 361, 18.2 expected, p = .78.
- Without the 10 recorder-days that T-1152 and T-1060 read: 4 of 156, 4.5 expected, p = .80.

The development season hinted at fewer followers than chance. The test season does not repeat that.

## Found in review: the shifted times also moved some cues

@siriusfreak [checked the score](https://github.com/DenisSergeevitch/whales2human/pull/2410#pullrequestreview-6487785802) with a separate program and found one flaw in the comparison. The plan shifts the speed-ups of the second whale of a pair. Those speed-ups are outcomes in one direction and cues in the other. A shifted cue can land in the last 30 s of the span and drop out, so the shifted worlds count a slightly different set of cues from the real 443. The plan and the program stay as they were scored. The count under the other reading keeps the cues of both whales at their real times and shifts only the speed-ups of the other whale, [program](../../experiments/speed-up-follows/fixed_cues.py), [output](../../experiments/speed-up-follows/test-other-runs.txt).

| | As planned | Cues kept, found in review |
| --- | --- | --- |
| Test, 3 to 30 s | 19 of 443, 21.5 expected, p = .62 | 19 of 443, 21.7 expected, p = .50 |
| Test, 63 to 90 s | 15 of 326, 16.2 expected, p = .76 | 15 of 326, 15.9 expected, p = .89 |
| Development, 3 to 30 s | 18 of 449, 23.7 expected, p = .19 | 18 of 449, 23.3 expected, p = .23 |
| Development, 63 to 90 s | 17 of 350, 19.1 expected, p = .59 | 17 of 350, 19.5 expected, p = .55 |

The reviewer's own program gives 21.9 expected and p = .55 for the test. The three counts differ by the draws of the shifts. No verdict changes.

The 443 cues are 225 different speed-ups. A speed-up of a whale that is in several pairs counts once for each pair, as the plan says. The interval draws whole recorder-days, so it does not treat the repeats as separate trials.

## Counts and what fell out

- All 208 listed recordings gave a click table. Both array fits passed: 99.2% and 98.4% of the fit clicks lie on the ellipsoid.
- 110 recordings have no pair that qualifies. Their trains are together for less than 180 s, or come closer than 15 degrees, or have a median gap outside 0.3 to 2.0 s.
- 396 of the 417 pairs come from Blake Escarpment and 21 from Savannah Deep. 16 of the 40 listed recorder-days have a pair, and 15 have a cue. July 6, 2020 holds 31% of the cues.
- 494 speed-ups lie in the common spans. 443 cues have 30 s of span after them.
- [`recordings.csv`](../../experiments/dive-starts/recordings.csv) of T-1523 holds the size and SHA-256 of every recording read here.

## Closest results and shared recordings

- T-1152: same question and cue, 0 followers of 2 on its test recordings. It read 3 of the recorder-days of this test, and T-1060 read 7. The run without those 10 days agrees.
- [T-2066](https://github.com/DenisSergeevitch/whales2human/pull/2066): marked feeding buzzes on tagged pairs, 773 buzzes, +2.0 points, p = .73. Other whales, another sea, two clocks. This test has one clock and no marked buzzes. Both find no follower.
- [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069): whales start and stop clicking independently. This test adds that they change pace independently at the moment of a speed-up.
- The shared course and depth, T-1255, and the newcomer test read the same recordings for other questions. The development and the test season at Blake Escarpment may hold some of the same whales. No date is in both.

## A check by a second program

A Claude Sonnet agent wrote its own program from the plan alone. It saw neither the code nor the tables of this test. On the development season it reached every count: 2,539 trains, 568 speed-ups, 555 pairs on 24 days, 449 cues with 18 followed, and 17 of 350 at 63 to 90 s. It listed eight rules that the plan left unsaid. They went into the plan as a note before the score. On the test recordings [the same program](../../experiments/speed-up-follows/recount.py), unchanged, reached 1,475 trains, 470 speed-ups, 417 pairs on 16 days, 443 cues with 19 followed, and 15 of 326 at 63 to 90 s.

## Why not feeding buzzes

The first idea was the buzz itself. On the development recordings it failed as a measurement, and the plan reports it.

- The search took runs of at least 8 clicks with even gaps of 12 to 120 ms from within 10 degrees of a tracked whale, and found 328 runs.
- A whale that buzzes stops its slow clicks. Here the slow clicks of the tracked whale went on during the runs, at 1.3 to 1.6 a second against 1.1 to 1.3 before. So most runs are clicks of several sources that line up by chance.
- One clear buzz of 88 clicks at 28 ms was 26 dB weaker than the slow clicks of its whale. At 16 kHz and a few kilometers, most buzzes stay under the noise.

**A trap for others:** on these recorders a run of fast even clicks from the direction of a whale is not a buzz of that whale until its slow clicks stop.

## Weak points

- A speed-up is a pattern in the gaps. This test does not show that it is a hunt for prey. After a speed-up a long pause comes less often than at a steady moment, 32% against 45% within 10 s.
- Nearly all pairs come from one site, and one day holds a third of the cues.
- Trains are pieces of a track. A pair of trains is not a pair of known animals, and one whale in three pairs gives three cues.
- All times are arrivals at the recorder. The direction of a whale does not say who hears whom, or which whale would react.
- The count excludes a follower within 3 to 30 s. A reaction over minutes, or a turn without a change of pace, stays open.

## What would move it

Feeding buzzes that a second sensor confirms, on whales with known places. That needs tags and an array together, or an array that records higher than 16 kHz on all hydrophones.
