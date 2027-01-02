# Plan: after a clean beginning, does a neighbour change its click pace?

Written 28 December 2026, before any listener pace around these beginnings was computed. Owner @a-sido. Exploratory: the same recorder and recordings already served [T-3944](../../theories/current/already-clicking.md) and the development half of [T-2069](../../theories/failed/start-stop.md).

## Why this question, and why not the turning test

[T-3944](../../theories/current/already-clicking.md) marked 1,272 beginnings at `BLE2018-384` and left a turning test unrun. Its [gate](../turn-to-starter/gate.md) required 910 effective listeners and found 447. The published list leaves 104 clean beginnings, 62 of them with at least one followed neighbour, and 138 listener votes. That is far below the gate. The [open track](../../LOG.md) still says a turning test needs twice as many clean beginnings. [T-4566](https://github.com/DenisSergeevitch/whales2human/pull/4566) already scored turning after a listed appearance, which is not a clean start. No open pull request owns a clean-beginning turning score, and the present sample still cannot carry that test. This plan does not read any course.

[T-2069](../../theories/failed/start-stop.md) found that a neighbour's click pace moved by −0.02% after listed starts and stops, inside a 1% limit. Its own page says most of those starts are whales that turn into hearing, so a listener may have heard them all along. T-3944 then showed that about half of listed beginnings already had a faint train. The remaining question is narrower: when a beginning is clean by T-3944's published rule, does a neighbour change pace more than after a beginning that already had that train?

Closest results: T-3944, T-2069, and the open listed-appearance turning test T-4566. Shared recordings: `BLE2018-384`, November 2018 to November 2019. The observation that separates the explanations is a larger listener pace change after clean beginnings than after beginnings with a faint train, beyond the listener's own earlier change.

## Two explanations

1. A clean beginning is news. A neighbour that is already clicking lengthens its interval in the next minute, more than after a beginning that was already faintly audible, and more than its own change a minute earlier.
2. The neighbour's pace follows its own hunt and the shared minute. Clean and already-clicking beginnings then give the same change, or the clean change is no larger than the earlier change.

A recorder hearing both tracks does not show that either whale heard the other. A pace change is not a turn, a word, or a reply.

## Who qualifies

Inputs, already in the repository:

| File | SHA-256 |
| --- | --- |
| `experiments/turn-to-starter/results/marks.csv` | `917958a3abb405f23b1df9bd96ca31a0e399636f89ddbced0296a758a053c9f9` |
| `experiments/whale-minutes/minutes/BLE2018-384.csv.gz` | `26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377` |
| `experiments/whale-minutes/recordings/BLE2018-384.csv.gz` | `ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a` |
| `experiments/whale-minutes/days.csv` | `9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308` |

Recorder `BLE2018-384` only. Leave out days whose `days.csv` `kind` is `other`. Keep days with empty `kind`, and report the score without them. Leave out a recording whose `fit` is empty or under 70.

A **beginning** is a row of `marks.csv`. Its minute is `m = floor(begin / 60)`, with `begin` in seconds from the start of the recording. The outcome minute is `m + 1`. The baseline minute is `m - 1`. The earlier minute is `m - 2`. Because every marked beginning has `begin >= 60` and the clean rule requires `clicks_60_to_120`, both earlier minutes lie before the beginning when those rows exist.

**Clean arm.** The published rule of [T-3944](../../theories/current/already-clicking.md#how-to-use-it): `faint_train_before` = `no`, `after_noise` = `no`, `loud` of 18 or more, `clicks_before` of 3 or less, and `clicks_60_to_120` present and of 3 or less.

**Already-clicking arm.** `faint_train_before` = `yes`, `after_noise` = `no`, and `loud` of 18 or more. The loudness cut matches the clean arm. Beginnings after the hourly hum stay out of both arms.

**Listener.** Another whale in the same recording, not the beginner. The beginner is the whale whose bearing in minute `m - 1` is closest to the beginning's `bearing` and within 6 degrees. If no such whale exists, use minute `m`. If still none, the beginning is abstained. A listener must:

- have a `minutes` row in `m - 1` and `m + 1`, each with `clicks` of 5 or more and a finite `interval` above 0;
- have a bearing in minute `m - 1` at least 15 degrees from the beginning's `bearing`, measured as the smaller angle around the circle;
- have a bearing in minute `m - 1` more than 6 degrees from the beginner's bearing, so one track is not counted as its own listener.

Each listener is one case. Several listeners at one beginning are several cases. One UTC day of this recorder is the cluster.

**Abstain** when the recording ends before minute `m + 1`, when the listener lacks either required minute, or when the beginner cannot be told from the tables. Missing annotation is not silence: a listener without a minute row is lost follow-up, not a pace of zero.

## Score

For a case, pace change is `ln(interval of minute m+1 / interval of minute m-1)`. Positive means the listener clicks more slowly. The earlier change is `ln(interval of minute m-1 / interval of minute m-2)` when minute `m - 2` also has `clicks` of 5 or more and a finite interval. The **excess** is the pace change minus that earlier change. A case without the earlier minute can enter the raw change and not the excess.

Within one day, average the excess of that day's cases. The arm score is the mean of those day means, days with at least one excess case. The **primary contrast** uses only days that have at least one excess case in both arms: mean over those days of (clean day mean minus already-clicking day mean).

The prediction is that this contrast is greater than 0. The claim fails if the contrast is at most 0. It is inconclusive if the floor is missed, or if the contrast is greater than 0 but the day-bootstrap interval includes 0.

**Floor, before scoring:** at least 30 clean excess cases, 30 already-clicking excess cases, and 8 paired days. Below that, the verdict is inconclusive and the contrast is still reported.

**Uncertainty.** Draw the paired days with replacement, 20,000 times, seed `20261228`, and take the 2.5th and 97.5th percentiles of the contrast. Report beside that the 2.5th and 97.5th percentiles of the paired day contrasts themselves, labelled as the spread of days, not as an interval for the mean.

**Shift comparison.** On each of 2,000 draws, seed `20261228`, keep each day's case counts and reassign the arm labels of that day's excess cases. The one-sided p is the share of draws whose contrast is at least the observed contrast. This breaks the clean label and keeps the day.

**Other checks, no separate vote.** The same contrast on raw pace change; the clean arm alone against its own earlier change; the score without the busiest paired day; the score without days of empty `kind`; odd weeks and even weeks separately. T-3944 made its faint-train rules on the odd weeks. The clean rule used here is the published rule, not a new cut.

## What could this study detect?

On minutes of this recorder that lie more than two minutes from any marked beginning, and that have a usable interval in the next minute, the standard deviation of the log interval change is about 0.157. With about 100 listener cases the standard error of a mean change is about 0.016, so a difference of about 5% is the rough scale this sample can see. T-2069's 1% limit is below that scale. A failed or inconclusive result here does not replace T-2069, and a pass would still be exploratory on reused recordings.

The eligibility counts above were read from `marks.csv` and from whether minute rows exist. No listener interval around a beginning was read for this plan.

## What this cannot decide

- Whether the clean rule still includes whales that clicked too faintly for T-3944's search. That page already estimates 7 to 21% missed at 18 dB and louder.
- Whether the two tracks are two whales, or whether either heard the other.
- Turning. The turning test remains unrun, for want of clean beginnings.
- Any other recorder. The faint-train marks exist only for `BLE2018-384`.
