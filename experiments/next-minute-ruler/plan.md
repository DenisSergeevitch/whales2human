# Plan: could a listener that copies a tenth of its neighbour's real change have gone unseen in five next-minute tests?

Written on 2 January 2027, before the score. Owner @lenin2001, with Claude Code (Claude Opus 5.6), which chose the question and wrote the programs. **An audit of five finished tests on recordings used before. Exploratory, no claim about whales, no check of the progress bar can pass.**

## The question

Five open requests by @kviz781 ask the same thing of five behaviours. Two hunting whales are followed by one recorder on the sea floor. Does the change that whale A made from one minute to the next foretell the change that whale B makes in the minute after, beyond B's own last change? The requests are [#5687](https://github.com/DenisSergeevitch/whales2human/pull/5687) (click pace), [#5691](https://github.com/DenisSergeevitch/whales2human/pull/5691) (bearing), [#5699](https://github.com/DenisSergeevitch/whales2human/pull/5699) (height over the horizon), [#5697](https://github.com/DenisSergeevitch/whales2human/pull/5697) (loudness) and [#5695](https://github.com/DenisSergeevitch/whales2human/pull/5695) (number of clicks). All five say `NOT_SUPPORTED`. The last three add that the test has "strong sensitivity to even a 10% linear coupling", because a made-up whale B that adds 0.10 of A's **measured** change was found.

A whale can only follow what its neighbour really does. A measured change is the real change plus the errors of two minutes, and the forecast knows these errors too. So a whale that follows the errors is easier to find than one that follows the neighbour. **How much of a measured change from minute to minute is real, and is a whale that copies a tenth of the real change still excluded?**

## Closest result, shared encounters, and what tells the explanations apart

**In one sentence:** the closest result is [T-5544](../../theories/current/true-gap.md) by @rashevskiivv, which found with two recorders that the same kindness had hidden followers of the sideways course in [T-2331](../../discoveries/neighbour-forecast.md); we share all its encounters and all those of the five requests (the tables of [T-2986](../../tools/whale-minutes.md)); and the observation that separates "no such follower" from "the ruler hides it" is how much of a one-minute change a second recorder sees too.

- What is new here: other tests, and changes from one minute to the next instead of levels over two minutes. A change takes the errors of two minutes and little of what lasts, so it should suffer more. Three of the five behaviours (height, loudness, number of clicks) have never been held against a second recorder as far as we found. A search of the log, the plans and the open requests for a slope limit or a ruler for this series found none.
- In his reviews of #5695, #5697, #5698 and #5699 @DenisSergeevitch asked for a limit on the slope in place of the single planted run. This plan gives it, for the change as measured and for the real one.
- [T-5654](https://github.com/DenisSergeevitch/whales2human/pull/5654) by @evendontask and [T-5636](../follower-share/README.md) by @lari4 ask related questions of T-2331. From T-5636 we take that nothing is planted on the rows that are scored: the limit is read from the slope itself.
- **Strongest rival of our own correction:** what we call error is a real quick change that the second recorder misses, because it hears the whale from another side. 281 m at 2 to 3 km are some 6 degrees. This can matter for loudness, as the clicks are a narrow beam.

## Data

- `experiments/whale-minutes` at `ef4e491149`: `days.csv`, `recordings`, `whales`, `minutes`. By @lemonleks, made from the recordings of ADEON and AEON.
- The single clicks of `BLE2018-384` and `BLE2019-705` from 28 October to 26 November 2019, from the release of T-2986 ([checksums](inputs.sha256)). Both recorders then lay at Blake Escarpment, 281 m apart. For a look without a vote the clicks of all 32 recorders.
- Everything has been used before, and the results of the five requests are public. **What we had seen when this was written:** their pages and reviews, among it a slope of 0.0259 for the bearing in a review of #5691, and the results of T-5544, which gives no number for a change from minute to minute. We counted cases ([output](count.txt)), and tried the programs on outcomes drawn by lot and a made-up second reading. That trial did not hide the spread of the published changes, nor the look with two halves of the clicks, of which we read the part on the pace: both halves see 0.88 of a change. It has no vote. No slope and no comparison of the two recorders has been looked at.

## The five tests, as they are

The rules are those of the requests, and [our program](score.py) finds their cases to the last one: 16,531, 19,569, 19,117, 19,117 and 19,569.

- **Tracks.** A day that is not `other` in `days.csv`; a recording with `fit` of 70 or more; at VAC2018-510 and VAC2019-510 no track with `interval` of 1.4 or more and `low` of 0.9 or more; `uneven` from 0.5 to below 10; `steady` of 60 or more. (The requests also blank the mark `sperm` on some days. That does not change their first panel, which we audit.)
- **A case** is an ordered pair A, B of such tracks in one recording and a minute t. A has the value and a bearing in the minutes t-1, t, t+1 and t+2, B in t-1, t and t+1. Their bearings in minute t are 15 degrees or more apart.
- **Values of a minute,** from the table: natural log of `interval`; `bearing`; `height`; `loud`; natural log of `clicks` + 1. A change is the later value less the earlier, for the bearing round the circle.
- **The slope** is that of B's change from t to t+1 on A's change from t-1 to t, by least squares over all cases, with a constant and B's own change from t-1 to t beside it.

## The ruler

- **One whale on two recorders.** Direct clicks: those with a whale number and no echo mark. The rule is that of T-5544, written anew. Take two tracks of recordings that begin less than 1,200 s apart, and all differences between a click time on the first and one on the second recorder that lie between 49 and 53 s, the lead of the first clock. Find the 12 ms with most of them. They must hold 12 or more, and at least twice as many as any 12 ms more than 0.1 s away. Within two recordings the pair with most common clicks goes first, and each track counts once. The middle of its differences is the shift. This gives 289 whales on 12 days, as in T-5544.
- **Two readings of one change.** The first is the published one: the value of the table for minutes m-1 and m of a track that passes the rule above. The second comes from the clicks of the other recorder in the same two times of 60 s, moved by the shift. Each 60 s must lie wholly between the first and the last click of that track. Pace: log of the middle of the steady intervals that end in the 60 s, 5 or more (steady: it and the one before last more than 0.35 and less than 2 s and differ by less than a fifth of the later one). Bearing, height, loudness: middle value of 8 or more clicks, the bearing worked out round the mean direction. Number: log of the clicks + 1.
- Each recorder serves once as the table and once as the other, both are put together. That gives 481 to 492 changes. We first meant to ask for four minutes in a row as in the cases. The recordings of the two overlap so that this leaves one way round only and half of the changes. So we dropped it, by the counts alone, and keep it as a look.
- **The real part** of a published change is the covariance of both readings over the variance of the published one. **The error** is that variance less the covariance.

## The count

A slope on a change with errors is too small by the real part, if the errors have nothing to do with the other whale. So the part of the real change that B copies is the slope over the real part. The ruler is from one place and a few weeks, and there are two ways to carry it over to all cases. We use both:

1. the real part is the same everywhere,
2. the error is the same everywhere. Then the real part is 1 less the error over the variance of A's change in the cases, beside B's own last change.

The 95% range of the copied part comes from 10,000 draws. In each we draw recorder-days of the cases with replacement (303 to 345) and, apart from them, the 12 days of the ruler. Where the real part of a draw is 0.02 or less, nothing limits the copied part in that draw, and it counts as an infinite one at either end. Seed 5733.

**For each test,** of the claim that a copy of a tenth is excluded:

- **falls** if the upper end is 0.10 or more both ways,
- **stands** if it is below 0.10 both ways,
- **cannot tell** otherwise.

**For the series:** TOO STRONG if it falls in three or more of the five, STANDS if it stands in four or five, else MIXED. Nothing else has a vote. The upper ends themselves are the result that others can use: how much could have been copied unseen.

**What we expect:** it stands for the pace and falls for bearing and height. Bearings are off by about a degree for some 20 s (known faults), and the table rounds heights to whole degrees. For loudness and number we have no guess.

**What would show us wrong:** STANDS. Then the published sentence was right although its trial was too kind, and the page will say that first.

## What could this audit detect?

Made-up whales, 300 days with 50 cases each, a ruler of 12 days with 30 changes each, 200 studies for each line ([output](test.txt)). Where two thirds or a third of a change is real and nobody copies, the word is "stands" in 200 and 186 of 200. Where a tenth is real it is "falls" in 146 and "cannot tell" in 36: such a ruler cannot exclude a tenth, and the rule says so. Where a tenth is copied, "stands" is wrong in 13, 6 and 4 of 200. So the rule can say either word, and wrongly says "stands" in up to 6.5% of such studies, a little over the 2.5% that the range promises, because the copy that is already in B's own last change is taken out with it (the middle estimate is 0.093, 0.092 and 0.088 for 0.100).

## Looks without a vote, fixed now

`score.py after`: only Blake Escarpment, only the other places, without the largest day, without each place; the ruler by the rule of four minutes, and with each recorder alone as the table; without the largest hundredth of A's changes; the same slope for A's change in the same minute as B's, and for A's change after it, which B cannot have answered.

With the clicks of all places: each minute is split into every other click and the clicks between them (pace: every other steady interval, 3 or more in each half; else 4 clicks or more in each). What both halves see is at most the real part, as an error that lasts some seconds is in both. It tells whether the ruler of these weeks is like that of other places. For pace and loudness, where such slow errors are not known, the halves also tell how much of a **quicker** answer the tests see: B's minute moves by a tenth of A's path u seconds earlier, as (1 - u/60) of A's present and u/60 of its last minute, for u of 60, 30 and 10, planted from one half and read with the other, also into B's own last change. For bearing and height this is not tried.

A second program, written from this text without the functions of the first, counts the slopes, the ruler and the words again.

## What it will not show

Whether whales follow each other, hear each other or answer. One recorder gives a bearing and not a course. Errors that both recorders share count as real, so the real part may be smaller still. No limit for depth: #5689 has 4,424 cases at five recorders, @cheack has already tried its rule with planted whales, and T-5544 has the error of the depth.
