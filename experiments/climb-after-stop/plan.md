# Plan. When a neighbour's depth track ends, does a hunting sperm whale climb?

Written on 2026-12-25, before any score of this question existed. Owner @apodgaiko, with Claude Code (Claude Fable 5.2), which chose the question, wrote the plan and the program.
Track ID to follow the pull request number. Parents: [T-1229 · A companion falls silent](../../theories/current/companion-stop.md) and [T-1760 · Newcomer](../../theories/current/newcomer.md).

## Question

On tags, a whale seems to end its own hunt sooner once its companion has stopped clicking ([T-1229](../../theories/current/companion-stop.md), [T-2501](../../theories/current/three-more-pairs.md), [T-2477](../../theories/current/companion-done.md)). The lead is open, it rests on few pairs, and it is about timing.
In the Gulf of Mexico the same idea, scored on silences of single recorders, stayed undecided ([T-2599](../../theories/current/joint-silence.md)); that page asks for pairs with a known distance.
The seafloor recorders of ADEON give pairs of whales with a depth every minute. A whale that ends its hunt climbs. **If the end of a neighbour's hunt prompts a whale to leave, it should climb in the two minutes after the neighbour's depth track ends.**
If each whale ends its hunt on its own clock, the end of a neighbour's track should not tell what the listener's depth does next, once its own movement and the group's shared movement are taken out.

| Item | Choice |
| --- | --- |
| Acoustic distinction | The neighbour's regular clicks with a surface echo stop giving a depth: the neighbour has a depth in two minutes running and none in the third. Counted as cue **A** only if the neighbour was **not sinking** in its last minute (a whale that ends a hunt is level or rising; a sinking whale that drops out is more likely lost by the tracker). |
| Caller | The neighbour: another click train of the same recording, in a listed pair with the listener. |
| Recipient | The listener: a whale with a depth before and after. |
| Prediction time | The end of minute `s−1`, the last minute in which the neighbour has a depth. Everything on the right of the regression is known then, except the cue itself, which is the absence of the neighbour's depth in minute `s`. |
| Behaviour and horizon | The listener's climb from the middle of minute `s−1` to the middle of minute `s+1` (120 s), in metres, positive towards the surface. |
| Expected direction | Positive: more climb after A than without a stop. |
| Unit of comparison | The encounter (station-days of one site at most two days apart). Cases of one encounter are not independent. Comparisons are made inside recordings. |
| Strongest rival | A shared schedule. Whales near one recorder hunt at a [shared depth](../../discoveries/shared-depth.md) and may end dives together for a common reason (the prey patch, the time since the group dived). It predicts a climb that had already begun before the stop and that follows the company's movement. A second rival is the tracker: a stop is mostly a broken track, not a silence. |

**Closest result.** [T-1760](../../theories/current/newcomer.md) (@AndreyBobrov, [#1760](https://github.com/DenisSergeevitch/whales2human/pull/1760)) used the same minute tables for the mirror cue: after a **new** depth track appears, residents moved +1.7 m (−3.3 to +4.2) more in the next minute, 237 cases on 24 station-days.
It did not score the **end** of a track, nor the direction of the listener's move, nor a neighbour that was level or rising. [T-2069](../../theories/failed/start-stop.md) asked whether a whale starts or stops clicking within a minute of another (no depth).
[T-1255](../../theories/failed/neighbour-clicks.md) looked at pace, pauses and approach after a neighbour's clicks. [T-1692](../../theories/failed/depth-disagreement.md), [T-1789](../../theories/current/depth-refresh.md), [T-2035](../../theories/current/depth-yield.md) and [T-2562](../../theories/failed/descent-asymmetry.md) relate a neighbour's **depth** to the listener's vertical speed while both are tracked.
No page or pull request relates the end of a neighbour's depth track to the listener's climb. The observation that separates the two explanations: an extra climb after real stops, absent for stops dealt at random inside the recording and for stop minutes borrowed from other days.

## Status of the data

**Planned test on reused recordings.** All three ADEON seasons were scored before for other questions ([T-1257](../../discoveries/shared-depth.md), T-1522, T-1254, T-1255, T-1760, T-1692, T-1789, T-2035, T-2562, T-2576 and others), and I have read those pages. So this is not an independent set of encounters and it can move no check of the progress bar.
There is no split into training and test: no quantity is learned except the six regression coefficients, and the forecast check below leaves one encounter out at a time. All views of one encounter stay together everywhere.

**What I saw before freezing this plan.** The real relation between the cue and the outcome was never computed. The design mode of the program deals the stop flags at random inside each recording before any estimate. I saw:

- the counts of cases, cues, encounters, station-days and sites given under [Who qualifies](#who-qualifies);
- the distribution of the outcome over all cases together, with and without a stop: mean −16.9 m, sd 57.5 m, quartiles −47.5 / −9.1 / +17.7 m, 845 climbing, 1,164 sinking, 2 level;
- how often a track ends: 161 of 1,023, 244 of 1,226 and 112 of 1,115 whale-minutes of established whales in the three seasons (16%, 20%, 10%);
- estimates for stops dealt at random, and for dealt stops with planted climbs ([design.txt](design.txt));
- **by accident, one real descriptive figure.** A crash-test of the scoring code on dealt flags printed a line that reads the tables directly: the listener has no depth in minute `s+1` in 98 of 321 cases after A (30.5%), 99 of 315 after B (31.4%) and 424 of 1,999 otherwise (21.2%). This is not the outcome of this plan (the climb of listeners that keep a depth), and it does not separate A from B. It is reported again with the result, without a vote.

**Rules changed during the blind design, in this order.** Each change was made with the stops dealt at random or without any stop, and none after a real score.

1. First version: every stop as the cue, one regression over all cases with an intercept, station-days as the unit, smallest effect 14.4 m (one listener in five). Its unit checks failed three times, on my own thresholds: depths reach 994.7 m, deeper than the recorder (the sea floor around a recorder is not level); one-minute steps above 150 m exist (largest 246.7 m); the first form of the rate check gave 475 of 597 rows with the same sign, below my 80%. The checks now read as in [design.txt](design.txt) and the rule on steps above 150 m was added to the cases.
2. With stops dealt at random inside recordings, the regression over all cases gave −2.80 m on average (sd 2.01) instead of 0: recordings with many stops differ from others. The estimate is now made **inside recordings** (dealt mean +0.16 m).
3. A track ends in 10 to 20% of whale-minutes, far more often than a hunt ends, and in 216 of 439 stop cases every stopping neighbour was sinking. The cue was narrowed to **A, a neighbour that was not sinking**, with the stop of a sinking neighbour (B) kept in the model as a control. The smallest effect moved from 14.4 m (one in five) to 18 m (one in four), because the test with half as many cue cases cannot decide on less.
4. Two heavy station-days, `ble20180910` and `ble20180911`, are consecutive. The unit became the encounter.
5. The sensitivity by recording length was merged into two classes (4 or 5 minutes, 9 or 18 minutes) after dealt flags gave absurd figures on a class with 4 cue cases.

## Inputs

Nine tables in [`experiments/adeon/`](../adeon/), all derived by @abarsegov from the [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) recordings (University of New Hampshire and JASCO Applied Sciences, archived at NOAA NCEI, <https://doi.org/10.25921/0ysj-0c90>) and listed as [S2576](../../SOURCES.md#s2576-adeon-minute-tables). The minute tables are the corrected ones of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) ([what was corrected](../adeon/range-fix.md)). No sound is read and nothing is downloaded.
Terms: the tables are contributor work under this repository's MIT licence. The NCEI page of the recordings names no licence; it asks for a citation and gives no warranty. I treat the recordings as link only.

| File | Use | SHA-256 |
| --- | --- | --- |
| `corrected/season-minutes.csv` | minutes of 2017-2018 | `10a67e1d35da9334a925a0f61aab3f84b57c9dbe904bd96bbde989fdfcde4306` |
| `corrected/first-minutes.csv` | minutes of 2018-2019 | `0a71789342d135f64ca4ee6b96d8adf07df646c069ae6774d6312c73b4d26267` |
| `corrected/vertical-minutes.csv` | minutes of 2019-2020 | `090db1560d2633a0e1a38e062c1493c2bbeedf49a78494790a2365056adb9fd2` |
| `season-pairs.csv` | pairs of 2017-2018 | `3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0` |
| `first-pairs.csv` | pairs of 2018-2019 | `f120926c4910ca3a6c1fd0a9ae0e0043d95af3be51bea410cd0b11941f4f03eb` |
| `heading-pairs.csv` | pairs of 2019-2020 | `3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d` |
| `corrected/season-windows.csv` | unit checks only | `3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44` |
| `corrected/heading-windows.csv` | unit checks only | `e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e` |
| `corrected/vertical-forecasts.csv` | unit checks only | `dea95a93535869449cab0834752a74f495b124d1ed64f29826623042e5adeb35` |

The program stops if a checksum differs.

**What a row means** (from [`vertical.py`](../adeon/vertical.py), which made the tables). A minute table has one row per recording, whale and minute: `recording, station_day, minutes, whale, minute, depth, range`. `whale` is a click train, numbered inside the recording; the number means nothing in another recording. Minute `k` covers seconds 60k to 60k+60 of the recording. `minutes` is the number of whole minutes of the recording (4 or 18 in 2017-2018, 5 or 9 in the other seasons).
`depth` is metres below the surface at the middle of the minute, from a robust line through the depths of that minute's clicks that have a surface echo. A row exists only with at least 12 such clicks spread over at least 36 s, a horizontal range of at most 3,500 m and a fitted vertical speed below 2.5 m/s. `range` is one horizontal distance from the recorder per whale. `station_day` is the three-letter site and the date (`ble20180910`).
A pair table lists two whales of one recording that were heard together for at least 20 s, at least 5° apart, and that are not echoes of each other. I use a pair row only if both whales have at least one row in the minute table.

**Units and signs** of every column used were checked without any stop or case; the 18 checks and their figures are in [design.txt](design.txt). Among them: speed × time against the change of depth (2019-2020 forecast table: same sign in 186 of 202 rows with 0.5 m/s or more, and the change of depth per minute is 0.672 to 1.002 times rate × 60 s when regressed either way, where 0.5 or 2 would mean a wrong minute length and a negative value a wrong sign), and the window tables against the minute tables (a minute is 60 s in both seasons that have windows).

## Who qualifies

A **case** is a listener `L` and a minute `s` of one recording with `2 ≤ s ≤ minutes − 2`. Write `d[t]` for the depth of `L` in minute `t`. Cases are taken in the order season, recording name (as text), whale (as a number), minute.

1. `L` has a depth in minutes `s−2`, `s−1` and `s+1`. A depth in minute `s` is not required.
2. **Company**: the whales in a listed pair with `L` that have a depth in minutes `s−2` and `s−1`. The company must not be empty.
3. Own last climb `p = d[s−2] − d[s−1]` and outcome `Y = d[s−1] − d[s+1]`, both in metres, positive towards the surface. A case with `|p| > 150` or `|Y| > 300` is dropped (2.5 m/s is the cap of the tables' own fit, so such a step joins two different tracks). The same test is **not** applied to the company's steps.
4. A company whale **stops** if it has no depth in minute `s`. Its last climb is its depth in `s−2` less its depth in `s−1`.
5. **A = 1** if at least one company whale stops and its last climb is `≥ 0` (not sinking). **B = 1** if at least one company whale stops and A = 0 (every stopping whale was sinking). Otherwise both are 0.
6. Other columns: `D = d[s−1] / 100`; `K` = number of company whales; `M` = mean last climb of all company whales, stopped or not.

Abstentions: a listener without a listed pair, without company in those two minutes, or without a depth in minute `s+1` gives no case. A recording gives no case if it has fewer than 4 minutes.

**Counts** (from the design run, no outcome involved): 2,011 cases, of which 223 A, 214 B and 1,574 without a stop; 3 more cases dropped by rule 3. 648 listeners in 254 recordings on 54 station-days in 38 encounters. A occurs in 99 recordings, 34 station-days and 24 encounters; 88 recordings hold A and other cases (211 A cases).
By season: 2017-2018 619 cases, 80 A, 82 B, 8 encounters (6 with A); 2018-2019 632, 77, 73, 17 (9); 2019-2020 760, 66, 59, 13 (9). By site, A: Blake Escarpment (`ble`) 218, `sav` 4, `wil` 1. The heaviest encounters by A: `ble20180910` 70 (31%), `ble20191003` 27, `ble20200703` 26, `ble20191028` 22, `ble20200626` 19.

**Encounter** (rule copied from [`experiments/adeon-trains/README.md`](../adeon-trains/README.md#is-anything-reserved-in-here)): sort the station-days that hold a case; a station-day joins the encounter of the previous station-day of the same site if their dates are at most two days apart, else it opens a new one. An encounter is named after its first station-day.

## Score

**Estimate.** Inside each recording, subtract the recording's mean over its cases from `Y` and from each of `p, D, K, M, B, A`. Then fit `Y` on these six columns by ordinary least squares without an intercept, over all cases (normal equations, Gaussian elimination with partial pivoting, 64-bit floats; a fit counts as undetermined if a pivot is below 10⁻⁹ times the larger of 1 and that column's sum of squares). **β is the coefficient of A**: the extra climb in metres over two minutes after the stop of a neighbour that was not sinking, compared with cases of the same recording without a stop, at equal own last climb, depth, company size and company movement. The coefficient of B is reported beside it.

**Random numbers.** One generator everywhere: `state ← (state × 6364136223846793005 + 1442695040888963407) mod 2^64`, then `below(n) = (state >> 33) mod n`. The state starts at the seed and the first draw uses the first update. Seed `S = 20261225`.

**Interval.** Take the matrix of sums of products of the centred columns for each encounter, encounters in the order of their names. One resample with `G` encounters present (38 for all cases): draw `G` times `below(G)` and add the matrices drawn; fit. 4,000 resamples with seed `S`; undetermined fits are dropped and counted. Sort the `n` coefficients; the 95% interval runs from the value at index `floor(0.025 n)` to the one at index `ceil(0.975 n) − 1`, counting from 0. The interval of B uses the same seed.

**Decoy stops from another day** (200 rotations, seed `S+1`). For each recording of the minute tables, its **stop minutes** are: A-minutes, the minutes `m` (2 ≤ m ≤ minutes − 2) in which some whale that is in a listed pair has a depth in `m−2` and `m−1`, none in `m`, and was not sinking; B-minutes, the same for sinking whales, less the A-minutes. The **pool** of a recording with cases is every recording of the same season, site and `minutes` on another station-day, in the order of their names.
One rotation: go through the recordings that hold a case in the order season, name; for each with a non-empty pool draw one donor, `pool[below(len(pool))]`. Each case gets A = 1 if its minute is an A-minute of its recording's donor, B = 1 if it is a B-minute. Cases of recordings with an empty pool are left out of that rotation. Centre inside recordings and fit as above; an undetermined fit is skipped and counted. `p = (1 + number of decoy coefficients ≥ β) / (1 + valid rotations)`. Reported with it: the number of valid rotations, the mean number of decoy A cases, and the mean, sd, smallest and largest decoy coefficient.

**Stops dealt again inside each recording** (1,999 deals, seed `S+2`). One deal: for each recording in the order of its first case, take its cases in order and shuffle their (A, B) flag pairs: for `i` from the last position down to 1, `j = below(i + 1)`, swap the flags at `i` and `j`. Fit as above. `p = (1 + number ≥ β) / 2000`. Mean, sd and range are reported.

**Each encounter left out.** β from all cases but those of one encounter, for each of the 38: smallest, largest, how many above 0.

**Forecast.** For each encounter, fit on the other encounters once with and once without the column A, and sum the squared errors of the left-out encounter's centred `Y`. Gain = 1 − (error with A) / (error without A), over all encounters together.

**Without the heaviest encounter.** The encounter with the most A cases (ties by name) is left out: β and interval as above with seed `S+3`.

**Seasons.** β and interval in each season alone, seeds `S+4`, `S+5`, `S+6` in the order of time.

## Decision

Smallest effect that counts: **K\* = 18 m**. Decided before scoring, in this order:

- **CONFIRMED** if the interval of β lies above 0 **and** the decoy p is below 0.025 **and** the deal p is below 0.025 **and** β is above 0 in each of the three seasons (a season without an estimate counts as not above 0) **and** β is above 0 without the heaviest encounter **and** the forecast gain is above 0.
- Otherwise **REFUTED** if the upper end of the interval is below K\*: an extra climb of 18 m is excluded.
- Otherwise **INCONCLUSIVE**.

**Where K\* comes from.** A sperm whale that ends a hunt stops its regular clicks and returns to the surface at 1.4 m/s (sd 0.2); descents run at 1.2 m/s (0.1) (Watwood et al. 2006, [S814W](../../SOURCES.md#s814w-published-dive-cycles), Atlantic tags). I take the lower figure. A listener that leaves when the neighbour's track ends, and is on a steady ascent for the last 60 s of the 120 s, climbs 72 m more than it would have. If **one listener in four** does so, the mean extra climb is 72 / 4 = 18 m. This is also about one ordinary minute's change of depth (median 16 to 21 m by season).
K\* is large on purpose. The collection cannot decide on less: with one listener in eight (9 m) the interval alone would call it in 64 of 100 trials. A REFUTED verdict therefore excludes only a strong and prompt following. The leads of T-1229 and T-2599 imply an effect of a few cases in a hundred, which this test cannot see and does not touch.

## What could this study detect?

From [design.txt](design.txt), all with stops dealt at random inside recordings, so that any real link is destroyed and a known one can be planted. Planting: put the dealt A cases in a random order (same generator, same shuffle) and add 72 m to `Y` of the first share of them.

- **Groups:** 38 encounters, 24 with the cue; the heaviest holds 31% of the A cases.
- **Precision:** over 100 deals with 1,000 resamples each, the half-width of the 95% interval has median 6.93 m, 90th percentile 8.78 m, largest 11.40 m, against K\*/2 = 9.0 m (ratio 0.77). The dealt coefficient has mean +0.16 m and sd 3.93 m.
- **Interval alone, of 100 deals:** nothing planted: above 0 in 7, ends below K\* in 93. One in four climbs (K\*): above 0 in 98, below K\* in 0, neither in 2. One in eight (K\*/2): 64, 30, 6. One in four climbs but half of the climbers lose their depth and drop out of the cases: 72, 24, 4 (mean coefficient +10.61 m).
- **Without the heaviest encounter** (1,546 cases, 153 A): half-width median 7.64 m; nothing planted 3 / 95 / 2; K\* planted 94 / 2 / 4.
- **The whole frozen rule on 20 dealt worlds each** (400 resamples, 50 rotations and 199 deals a world to save time): nothing planted: CONFIRMED 0, REFUTED 20, INCONCLUSIVE 0. K\* planted: CONFIRMED 18, REFUTED 0, INCONCLUSIVE 2.

The interval alone is too narrow by a little (above 0 in 7 of 100 with nothing planted, 2.5 expected). That is why CONFIRMED also needs the decoys, the deals, the seasons and the forecast.

## Reported without a vote

Each is β and its interval under one changed choice, with seeds `S+10`, `S+11`, … in this order: (1) every stop as one cue, sinking or not; (2) A only if the neighbour rose by 18 m or more in its last minute; (3) one mean for all cases in place of recording means; (4) station-days drawn in place of encounters; (5) no covariates, only A and B; (6) the outcome over one minute, `d[s] − d[s+1]`, for listeners with a depth in `s`; (7) the outcome replaced by the own last climb `p`, with `p` taken out of the model: had the climb begun before the stop?; (8) A cases only where the stopped whale has no depth for the rest of the recording; (9) without A cases in which another whale's first depth falls in minute `s` or `s+1` (a track that may only have broken and been renumbered); (10) the number of consecutive minutes the listener has had a depth in place of `K`; (11) recordings of 4 or 5 minutes; (12) recordings of 9 or 18 minutes; (13) and (14) A cases at or below, and above, the median difference of `range` between listener and stopped whale.
Also: how often a listener with company has no depth in minute `s+1`, after A, after B and otherwise (the figure already seen, above), and a table by encounter.

## Limits known in advance

- **A stop is the end of a depth track, not a silence.** The table has a row only when a depth could be computed. Many whales without one are still clicking ([correction on T-1760](../../theories/current/newcomer.md)). Most stops are therefore broken tracks, which dilutes any real effect. The planted effects are stated per cue case and carry the same dilution.
- **A whale that leaves soon falls silent.** Regular clicks end early in the ascent (Watwood et al. 2006). A listener that responds may give no depth in minute `s+1` and no case. The planted scenario with half of the climbers lost covers this; the dropout is reported.
- **Shared causes.** A CONFIRMED verdict would show timing, not hearing: a shared prey patch, a shared dive clock, or noise that breaks one track and biases another (dolphins hide sperm whale clicks, [T-2760](../../theories/current/dolphin-masking.md)) would do the same. The range does not give the distance between two whales, so who could hear whom is not known.
- **One place.** 218 of 223 A cases are from Blake Escarpment, and one encounter holds 31%.
- **Roles are local.** A whale number is a click train of one recording. The same animal may appear under another number after a gap, in the same recording or the next.
- **Reused recordings.** No verdict here is a confirmation on independent encounters.
- The `range` behind the depth uses one value per whale for the whole track.

## Order of work and commands

1. This plan, the program and the design output are committed together, before any score.
2. `python3 -I experiments/climb-after-stop/climb_after_stop.py score` is run once. It writes `results.json`, `encounters.csv` and `output.txt`.
3. A second program, `recount.py`, written afterwards from this text with another parser and exact arithmetic where it can, must give the same counts, β, interval, p-values and verdict.
4. The result page and the records follow in a later commit. This plan is not edited after step 1 except under the two headings below.

```sh
python3 -I experiments/climb-after-stop/climb_after_stop.py design   # about 2 minutes, rewrites design.txt, no real score
python3 -I experiments/climb-after-stop/climb_after_stop.py score    # the frozen test
```

## Changes before scoring

None after the freeze.

## Found after scoring

Scored once on 2026-12-25, after the commit `0bdf06fb0` that holds this plan. Verdict REFUTED: [result](../../theories/failed/climb-after-stop.md). The text above this heading is unchanged since that commit, except for the two links of item 4.

1. **Layout of `results.json`.** A chained assignment in `score()` stores the readings without a vote as a list of two items, the readings and the next unused seed, where one table was meant. No number is affected. The frozen program is left as it was, and `recount.py` reads the first item.
2. **Questions added after the score**, in [`after_score.py`](after_score.py) ([output](after-score.txt)), seeds 20261255 to 20261259, none with a vote: the difference of the coefficients of A and B with an interval over encounters; and stops dealt again inside the recordings for the season 2018-2019, for recordings of 9 or 18 minutes, for recordings of 4 or 5 minutes and for every stop as one cue. They were chosen because two unplanned intervals lay above 0.
3. **A second upper end**, from the spread of the deals in place of the interval (estimate + 1.96 × sd of the deals = 10.5 m), is given on the result page. The plan's rule uses the interval alone; both are below K\*.
4. **Two links corrected** in the paragraph "Closest result": the pages of T-1692 and T-2562 are in `theories/failed/`, not `theories/current/`. No other character above this heading changed; `git diff 0bdf06fb0 -- experiments/climb-after-stop/plan.md` shows it.
5. **An open correction of one lander, found at publication.** [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) (open, @abarsegov) says that the lander AMAR384 leaned another way from autumn 2019 on. 331 cases, 49 of them A, come from it from 3 October 2019 on. Its corrected tables are not merged and were not used. `after_score.py` gained one reading without every recording of AMAR384 from 1 October 2019 on, seeds 20261260 and 20261261: +1.87 m (−3.18 to +6.43) for all seasons, +6.14 m (−5.64 to +12.93) for the season 2018-2019. No vote.
6. **Published** on 2026-12-25 as [#2988](https://github.com/DenisSergeevitch/whales2human/pull/2988); the track is T-2988.
7. `recount.py` was written after the score, from this text. Its first version summed 1,999 unlike fractions for a mean and did not finish in six minutes; the mean and sd of the decoys and deals are now taken in floats from the exact values. Everything else in it is exact.
