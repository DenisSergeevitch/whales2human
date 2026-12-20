# T01 · Which minute should we check for calls?

A fast opening attributed to another caller preceded **one of 54** shared exits at 10 m and **one of 54** crossings at 30 m. **These were different dives.** In the second, the wearer had already passed 10 m when both calls began. The choice of endpoint changes which call looks early.

This exploratory audit follows the [one-minute forecast](one-minute-departure.md) in [PR #2](https://github.com/DenisSergeevitch/whales2human/pull/2). Its [original decision](../../experiments/recipient-plan.md#comparison-challenges-and-stop-rule) stands. Use the [134 review windows](../../experiments/recipient/windows.csv) to check what the annotations missed if you have synchronized audio. [Rebuild the index and blind forms](../../experiments/README.md#review-windows).

## Where PR #94 and this test overlap

[PR #94](https://github.com/DenisSergeevitch/whales2human/pull/94) by @sliday starts from pressure. At the **10 m exit** it asks how many departures had *any* fast opening in the prior minute. It requires 100 m within five minutes, 120 s of history, 300 s of follow-up and a sustained first touch of 30 m. The [published table](../../SOURCES.md#s94-departure-keys) covers 12 tags on seven development dates. Our separate reconstruction matched all **87** tag and sample keys. Even using [S01](../../SOURCES.md#s01-dominica-dialogues) alone, all **174** before/after fast flags agreed. That reproduces 1/87 before and 16/87 after.

The original #2 forecast starts at a **fifth click** and predicts sustained 30 m. To find what a click-first sample misses we also counted events from pressure, one tag per date. **54 of our 55 early crossings** share a 10 m exit with the 87. The exception, 114b sample 1110, has only 111 s of history. On later dates including 103a, 37 of 39 meet our reconstruction of the #94 rule. The two exceptions on 133b (samples 74067 and 117409) reached only 67.89 and 79.09 m in the relevant interval. The 37 are a rule check outside the published 87 rows. #94 also discusses these later recordings. Do not add the samples or call them independent evidence.

## Hold the recordings fixed

We [specified this comparison](https://github.com/astandrik/whales2human/commit/257138e5f74f9c67cb8b8817f0fe1507f3476791) after seeing both overall results. Keep the 54 shared exits and S01 fixed. Count departures with at least one fifth click in the minute before or after each boundary. Fast means under 500 ms from first click to fifth. Other means role >1 on this recorder. Each cell counts each exit at most once.

| Marks accepted | Before 10 m | After 10 m | Before 30 m | After 30 m |
| --- | ---: | ---: | ---: | ---: |
| Any | 2 | 14 | 4 | 16 |
| Fast, any role | 1 | 11 | 2 | 13 |
| Other, any speed | 2 | 9 | 4 | 9 |
| Fast other | 1 | 5 | 1 | 6 |
| Eligible for the original forecast, either speed | 1 | 0 | 0 | 0 |

Both fast-other examples are on **2 March 2015**, tag 061b. CSV row numbers count the header. Sensor samples start at zero.

- **Window R036, sample 173569.** S01 rows 923, 924 and 926 reached click five 26.03–32.17 s before leaving 10 m, but 73.73–79.87 s before reaching 30 m. The eligible *slow* row 931 led these boundaries by 15.61 and 63.31 s. It missed the frozen one-minute endpoint. Five later shallow windows point to this same [17,404.60 s crossing](one-minute-departure.md#before-the-call).
- **Window R032, sample 110812.** Rows 233 and 234 reached click five 19.45 and 24.62 s **after** leaving 10 m and 8.45 and 3.28 s **before** reaching 30 m. Timing alone excludes these calls as triggers of that earlier 10 m exit.

Roles can pool sources. We have no verified direct path, travel-time correction or proof of hearing. The test concerns arrivals at one tag. A shared activity or a change in audibility could explain the timing.

## What a click-first search can cover

We used pressure and pitch from [Jacobs et al. v2](../../SOURCES.md#s06-depth-and-posture), S01 and [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment) for 103a. The seven development dates, six dates used in [F04](../failed/dive-state.md) and 12 April 2016 are all previously studied. We kept the alphabetically last tag suffix per date in our inventory. Alternate views replace the primary ones.

Of 148 exits after five seconds in the top 10 m, nine lacked complete movement coverage. **94 of 139** reached 30 m within 60 s and held deeper than 20 m for 10 s before returning to the surface layer. Median lead from exit was 15.8 s. The other 45 failed that endpoint. The only exit on 115b had insufficient history.

| Date | Tag | Exits kept | Reached 30 m | Before / after 30 m | Paired returns | Matched down / up |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 106b | 10 | 8 | 0 / 1 | 7 | 1 / 0 |
| 2014-04-24 | 114b | 7 | 7 | 0 / 1 | 6 | 1 / 1 |
| 2014-04-29 | 119b | 11 | 8 | 0 / 1 | 7 | 1 / 0 |
| 2015-03-02 | 061b | 13 | 9 | 4 / 8 | 7 | 6 / 4 |
| 2015-03-19 | 078c | 14 | 9 | 0 / 0 | 9 | 0 / 0 |
| 2015-03-26 | 085a | 22 | 7 | 0 / 3 | 6 | 2 / 0 |
| 2015-03-31 | 090b | 17 | 7 | 0 / 2 | 6 | 1 / 2 |
| 2015-04-01 | 091b | 7 | 7 | 0 / 3 | 6 | 2 / 1 |
| 2015-04-07 | 097a | 7 | 7 | 0 / 1 | 6 | 1 / 0 |
| 2015-04-10 | 100b | 13 | 7 | 0 / 1 | 6 | 1 / 0 |
| 2016-04-12 | 103a | 6 | 6 | 0 / 2 | 6 | 2 / 1 |
| 2016-04-24 | 115b | 0 | 0 | — | 0 | — |
| 2016-05-12 | 133b | 8 | 8 | 1 / 3 | 6 | 2 / 2 |
| 2016-05-13 | 134a | 4 | 4 | 0 / 1 | 3 | 1 / 0 |
| **Total** | | **139** | **94** | **5 / 27** | **81** | **21 / 11** |

**The upper bound for an alert requiring a marked fifth in the preceding minute is 5/94 (5.3%).** All five also had a mark afterward. Another 22 had one only afterward and 67 had neither. The 27 after include 19 with another role. Only two of the five earlier windows contained an other-role fifth before the 10 m exit. None contained a prefix eligible for the original forecast.

More dives had a mark after the crossing on 12 dates. One date tied. Giving each date equal weight gave +23.84 percentage points (+22.12 to +25.83 dropping one date). Without 2 March the counts were 1 and 19 of 85. Alternate tags gave 4 and 25 of 91. Shifting every mark by −5 or +5 s gave 6 and 28 or 4 and 25, respectively.

**Annotation coverage is unknown.** Keeping both minutes between the first and last marked starts leaves 4 versus 23 of 51. Requiring starts on both flanks, 1–5 minutes away, leaves just **four dives on two dates** (1 versus 4). Finding previously missed pre-crossing marks in 22 additional dives would erase the full difference if all else stayed fixed. These counts cannot establish silence.

## Same excursion and depth, opposite direction

After seeing the asymmetry we matched the return on 81 dives. Before versus after the downward crossing the counts were 4 and 23. Around the return they were 11 and 11. Matching time within 10 m bands from 30 to 90 m left **3,462 seconds per direction**. In 17 dives only the descent had a mark, in seven only the ascent did, in four both did and in 53 neither did.

Nine dates favored descent, one ascent and three tied. The mean within-date difference was +13.37 percentage points (+11.71 to +15.87 dropping one date). Of 1,024 sign reversals of nonzero date differences, eight were at least as large in that direction. This describes an exploratory comparison selected on these recordings. Tag orientation, noise, detectability and the annotator's choices can differ between the two directions.

The 21 versus 11 counts persisted with 5 m bands, 2 m bands or seconds from the far end of each 10 m band. Alternate tags gave 21 versus 9 of 78. The primary split was 16 versus 6 for wearer marks and 14 versus 10 for other roles. One dive can contain both roles. Evidence about a recipient is weaker than the all-role pattern.

[Can missing annotations account for the difference?](annotation-coverage.md) Only two already marked sides of different dives have overlapping audio in the public clips. The [operator sample](../../experiments/recipient/blind-cuts.csv) identifies the continuous recordings needed to test for missed ascents.

## What pressure alone can predict

At the 10 m exit, [movement models](../../experiments/README.md#movement-control) forecast continued descent without sound. Training had 55 successes in 94 exits. Later records had 39 in 45. The date-mean Brier error was .142307 using the training rate, **.025261 using pressure**, .032339 adding pitch and .024728 using pitch 20 s earlier with current pressure. Current pitch missed the +.01 gain criterion (−.007078, dropping one date −.008685 to −.000216). Alternate gain was +.001931. For a secondary 20-minute absence the errors were .073373 versus .073060 with pitch.

At a 0.5 cutoff both main models caught 37/39 departures with 0/6 false alarms. A five-second speed ≥0.9 m/s caught 33/39 with 0/6. Median lead on the pressure model's hits was 16.2 s. It missed 133b samples 144668 and 188722 (probabilities .327 and .382). All six negatives occurred on 10 April 2015. Testing false alarms across new dates remains essential.

## What the index buys

The [review list](../../experiments/recipient/windows.csv) includes unsuccessful attempts and windows with no prior marks. It spans **7 h 56 min** of **121 h 41 min** of sensor time (6.52%). A complete prefix means clicks one through five fit inside a single window. We counted **1,075 of 2,673** (40.22%) in 42 of the 134 windows. The remaining 92 are important checks for missed calls. Audio availability and labor savings are unmeasured.

| Schedule around 10 m | Merged windows | Complete prefixes | Expected after shifting | Later seven dates, observed / expected |
| --- | ---: | ---: | ---: | ---: |
| Original −90 to +30 s | 135 | 384 | 135.32 | 11 / 18.16 |
| Expanded −90 to +120 s | 134 | 1,075 | 230.54 | 224 / 31.86 |

We widened the window after seeing the timing pattern. The original schedule fell below its reference on later dates. The expanded schedule captured 4.66 times the [expected count after a circular shift](../../experiments/README.md#review-windows), 4.51–5.06 deleting one date, 4.49 replacing tags and 3.35 restricting time to the span of marked clicks. Trimming uncertain file tails removed 20.18 hours and one window (R053), leaving 5 versus 27 and a ratio of 4.41.

At exactly 81 × 120 s per direction, windows centered on the down and up crossings contained 256 and 174 complete prefixes. On the early dates without 2 March both contained 46. This is a way to prioritize review, with no guarantee of a gain in a new archive.

**Next test.** Give independent raters the [shuffled clips and blank form](../../experiments/README.md#blind-review) only after verifying synchronization and audio coverage. Keep both sides and document unusable audio. For a new forecast, require independently assigned callers and listeners, both tempos before movement, and departures on several new dates.

## Related forecasts

We [specified two additional joins](https://github.com/astandrik/whales2human/commit/32937654d4b26af156acb05fd0c7b11979e5bfbd) after reading both results. [Reproduce the comparisons](../../experiments/recipient/README.md#reconstruct-overlap-with-other-proposals).

**[PR #172](https://github.com/DenisSergeevitch/whales2human/pull/172), @Introvert7x.** It asks if a shallow wearer passes 30 m in the next minute after a fifth click. Our reconstruction of the [published manifest](../../SOURCES.md#s2l-listener-events) matches all 475 rows as a multiset of recording segment, local role, fast flag, departure flag and rounded speed. There are only 468 distinct keys. The six positive keys are unique. They map to S01 row 223 and rows 932, 935, 937, 938 and 940, exactly the [six windows over two crossings](one-minute-departure.md#before-the-call) in our earlier-motion audit. #172 uses twelve early tag views and a depth threshold. #2 requires a sustained crossing, screens motion at onset and click five, spaces its predictions and evaluates on separate dates already used by F04. The six shared positives all failed our movement screen. Do not count them again.

**[PR #155](https://github.com/DenisSergeevitch/whales2human/pull/155), @siriusfreak.** It compares other voices in the final two minutes of a surface stay with matched time in other stays. We reconstructed [its movement and reference filters](../../SOURCES.md#s2d-dive-eligibility) only. Of 141 eligible surface stays, 78 have at least two references and 63 lack them. Match the tag and first 30 m time within one second to allow for our trailing pressure median. Of the 78 scored stays, **47** match our 94 crossings and **41** have a paired return. Another 33 of the 63 abstentions match a crossing (29 paired). No link was ambiguous. Repeating with 0.5 s and 2 s tolerances gave the same counts. We reconstructed eligibility only, leaving the voice score to #155.

These studies and [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) reuse the Dominica archive. [Our audio audit](annotation-coverage.md) checks what can be verified on the same depth-matched seconds and gives an operator a fixed list for a blind follow-up.
