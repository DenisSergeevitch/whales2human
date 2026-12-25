# How many whales do the coastal programs lose on real clicks when the clicking is slower? Plan

Owner @cheack, with an AI agent. Written on 25 December 2026, before any loss rate was measured.

## Question

[lost-slow-coast](../lost-slow-coast/README.md) (PR 2876) ended undecided on one missing number: how many whales the coastal programs lose for each 1% of slower clicking on real clicks. Its made-up whales lost 0.13 to 0.86% ([natural.py](../lost-slow-coast/natural.py)). Its seas with a forced loss on top gave different answers for 0.6% and 1.9%. Is the real loss larger than the made-up one, and does the coastal pace finding survive with the difference added?

## Recordings

The recordings behind the region "Off Virginia to Florida" of T-2564: every recording with at least one whale in `experiments/adeon/pace-{development,test-ble,test-other,test-third,late}.csv`. From each recorder a random max(min(n, 40), round(n / 4)) of its n recordings (numpy `default_rng(0)`, recorders and recordings in the order of their names). The public SADEON audio is read and not stored. Clicks are found by [lander.py](../adeon/lander.py) as `scan.py detect` does, with the low-rate settings for the four-file 8 kHz deployments. Each recorder's array is calibrated by `far.calibrate` from the sampled recordings.

## Measure

Whales are found by `far.tracks` and the rules of `pace.py` (60 steady intervals, the echo filter), unchanged.

**Check before anything counts:** at unchanged time the programs must give at least 90% of the published whales of the sampled recordings (same recording, pace within 1%), and a number of whales within 10% of the published one. If not, the study stops and says so.

Then every click time of a recording is multiplied by 1.1, clicks past the end of the recording are dropped, bearings stay, and the programs run again. **Loss L = −ln(n₁ / n₀) / ln(1.1)**: percent of whales lost for each 1% of slower clicking. Multiplying by 1.2 (and ln 1.2) is shown without a vote.

The same change is made to the made-up whales of every one of the 40 voting seas of PR 2876, in the same recordings (seeds (900 + k, sign +1), k = 0, 1), which gives its L_made. **X = L_real − L_made** is the loss that the sea lacks. Both sides get the same cut at the end of the recording, so it cancels to first order. The range of X comes from 4000 draws of whole recorder-days of the real counts (95%).

## Verdict

Each of the 40 seas is run again as in `lost-slow-coast/sea.py score` (4 seed pairs, both signs), with its own X added as in `forced.py`: a found whale of log pace y stays with chance min(1, exp(−X (y − q))), where q is the 5th percentile of its recorder's log paces if X > 0 and the 95th if X < 0, and the number of extra whales is raised so that as many are found. The real slope is −2.32% and its 98.33% range is used as before. This is done twice, with X at its point value and at the upper end of its range.

- **Stands**: what is left is below 0 in all 40 seas with X at the upper end.
- **Not shown any more**: with X at its point value, what is left reaches 0 in more than half of the seas.
- **Undecided**: everything else.

## Seen before

Everything in `experiments/lost-slow-coast/`, including the answers for forced losses of 0.6, 1.9, 3 and 4%, and the paces, times and bearings of the published whales. No loss rate from real audio. Before this plan I read one coastal recording to time the download; it held no clicks.

## Limits, known in advance

Multiplying all times also stretches the gaps left by missed clicks, and it stretches echoes and other sounds. A whale that the programs never find at its true pace is not in n₀: the measure is how fast whales are lost near the edge, not how many are missing in all.

## Added on 25 December 2026, after the plan and before any loss rate of ours

The audio was still being read. Two things by others are now seen:

- GusevV1987, with an AI agent, [in a comment on PR 2564](https://github.com/DenisSergeevitch/whales2human/pull/2564): on two recorders of the Blake Escarpment (665 recordings), stretching all click times loses **0.54% of the whales for each 1% of slower clicking (0.41 to 0.66)**. So that number is not ours first, and we expect one near it. They also report that added single recordings alone can give the coastal slope, through tracks that match no whale counted before mixing.
- [PR 2903](https://github.com/DenisSergeevitch/whales2human/pull/2903) by @abarsegov plans the same measure, taken from our plan, on the click tables of all 4,335 recordings. No result of it is public yet.

What ours adds is narrower: all 22 recorders, clicks read again from the audio, and the answer for the 40 seas of PR 2876. Nothing in the method or the verdict changes.
