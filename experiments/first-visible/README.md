# The first hunting click after a slow click

[T-2827](../../theories/current/slow-click-beat.md) · [Slow-click guide](../../theories/current/slow-click-summary.md) · [#4372](https://github.com/DenisSergeevitch/whales2human/pull/4372) · [Frozen plan](plan.md) at `1b39288a93` · [Scores by week](output.txt) · @ormeilu · 28 December 2026

**Predicting the first recorded hunting click 20 ms late increased phase error by 8.61 ms.** At earlier times in the same hunting trains, with simulated loss of clicks, the increase was 6.92 ms. Adding a known 20 ms delay to those controls changed the score by **+8.98 ms**. The forecast failed on these records. We still cannot say when the sound reached a hunting whale.

## Which beat?

A loud slow click can hide other clicks. [#3723](../slow-phase/README.md) removed the first second entirely. On the pairs with three later clicks in both windows the advantage of delaying the forecast was −1.32 ms relative to controls. Even a planted delay changed the control score by only +0.08 ms. Here the forecast starts at the slow click, before any apparent miss. [#4028](https://github.com/DenisSergeevitch/whales2human/pull/4028) starts after an apparent missed beat in a different archive.

We kept [the same 162 matches](plan.md#fixed-panel). Three previous hunting clicks from direction B set the period and the time left to the next beat. They end at least 250 ms before the slow click from direction A. For each match, an earlier comparison in the same file, direction and bout has the same time since the last reference and two similar gaps. The first mark in the next three seconds counts, even inside the first second. We measure its distance to the nearest beat. Missing a whole cycle on a perfect clock leaves the distance unchanged. Losing a mark on an irregular clock can change it.

The [T-2827 exports](../slow-click-beat/) contain 44,552 hunting marks and 8,889 slow ticks counted across 804 cases in 509 recordings. Of 7,281 interior ticks, 1,547 could be interpolated, 49 lacked the full span, 395 had competing ticks, 4,165 failed the history screen and 963 had no earlier match. The remaining 162 pairs span 106 cases, 96 recordings, 71 dates and 37 weeks. The 162 distinct comparison centers can share clicks. Three real and five comparison windows had no mark within three seconds. They earn zero gain, without implying silence.

## Can clustered losses change the answer?

[T-2827](../slow-click-beat/after_score.txt) counted 30.3%, 13.1%, 7.2% and 3.5% fewer hunting clicks in successive quarters of the first second than at times from other days. We used those deficits as hypothetical risks of deleting each comparison mark. We held the observed side fixed. With one random dead time, for example, 30.3% of windows lose the first quarter and 13.1% lose at least the first half second. Independent losses give the same chance per mark but can leave an earlier mark visible while hiding a later one.

Gain is the reduction in absolute phase error from moving the predicted grid 20 ms later. Positive differences favor a delay at the real tick. We averaged pairs within weeks, then weeks equally. Descriptive 95% ranges use the spread of week means. Unmeasured dependence across weeks can make them too narrow.

| Comparison | Real minus comparison gain, ms | Descriptive range, ms |
| --- | ---: | ---: |
| No added loss | −1.13 | −6.12 to +3.85 |
| One random dead time | −1.68 | −6.53 to +3.16 |
| Independent losses | −1.71 | −6.57 to +3.15 |
| Largest possible comparison gain (primary) | −1.87 | −6.73 to +2.99 |
| Smallest possible comparison gain | −1.54 | −6.40 to +3.31 |
| Quarter before the tick, no added loss | +3.18 | −0.64 to +7.01 |

**The two endpoints are only 0.33 ms apart.** That bounds how much clustering alone moves the point estimate under these fixed per-mark risks. The uncertainty across weeks is much larger. If losses depend on phase within a quarter, the risks themselves can change. Extra peaks, merged clicks, changes to detection before export and errors in the deficit estimates also lie outside this bound.

To get the endpoints, track the chance that all marks through each position are lost. The first chance is fixed. Each next chance can range from zero to the smaller of the previous chance and the current deletion risk. This works because even two adjacent risks sum to less than one. The difference between successive chances gives the probability of each first survivor. [One calculation](score.py) tries every extreme sequence. [Another](check.py) divides probability into 1,000 equal slots, enough for the exact thousandths in the loss table. In each slot forced to lose the first click it picks the best or worst later click up to the first one that must survive. As these choices narrow, the earliest optimum can only move earlier. Both calculations agree for every match.

## Checks against the prediction

* The primary difference missed the required +2 ms. Real gain itself was negative (−8.61 ms, −11.99 to −5.23). The 2022 export gave +4.03 ms on 48 pairs, 2023 gave −9.36 on 61 and 2024–25 gave −3.88 on 53. Omitting the busiest week (12 August 2024, 19 pairs) gave −2.00 ms.
* Before simulated losses the real gain beat the comparison 60 times, tied 53 and lost 49. Pair counts give each match the same vote and ignore magnitudes. At AMAR511 file `20220721T044110Z`, case 1, tick 10 the difference was −40 ms. At `20220526T102110Z`, case 1, tick 7 it was +40 ms.
* Removing all B marks from the cue onward and adding one exactly at the cue left all 162 matches and reference clocks intact. Offsetting B by −0.1 and +0.1 ms kept all matches and gave −1.87 and −1.81 ms. This checks timestamp precision only. The direction, full bout and interpolation screens still rely on later evidence.
* Moving every post-center comparison mark 20 ms later before applying the common dead time raised expected gain by +8.98 ms (+5.85 to +12.12). This is a change in **gain**, not the absolute gain of the shifted series. The earlier three-beat test used different follow-up and support. This exercise cannot attribute the improvement to one design change or estimate power for a whale's response.

## Replay and limits

From the repository root, Python 3.11+ standard library, no downloads or manual labels.

```sh
python3 -I experiments/first-visible/score.py
python3 -I experiments/first-visible/check.py
```

Expect 162 pairs in 37 weeks, primary −1.8707 ms, upper −1.5438 and plant +8.9836. [Input hashes and rules](plan.md). The two programs reuse the separate matching implementations from #3723. OpenAI Codex designed this exploratory audit, wrote the two calculations and compared their results. Both use the same previously examined material. The local plan commit preceded scoring. The results and recount were committed before the draft opened.

[University of New Hampshire and JASCO Applied Sciences, AEON (2025)](https://doi.org/10.25921/3xxc-dy12), [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), via NOAA NCEI, found by @yesetsissenov. Directions and detector by @abarsegov, timing exports by @maxim-k. No new audio or timing tables. These are directions on a seabed recorder. Echoes, source overlap, changing local activity and selection of whole bouts remain possible. A decisive test needs independent sound at the hunter, a measured arrival and verified emissions through the recorder gap.
