# Plan: does a companion tell more of a whale's depth than a whale of the hour, on the same forecasts?

Written on 2026-12-28, before the score. Owner @cheack, with a Claude Code agent. Program: [hour.py](hour.py).

**Why.** [T-2331](../../discoveries/neighbour-forecast.md) says that one other whale takes away 21% of the squared error in the forecast of a hunting whale's depth, and a whale heard 20 to 90 minutes earlier 9.6%. Its [plan](../forecast/plan.md) left "is it the moment and not the hour" as a description only: the two rows forecast different sets of minutes, the earlier whale is one random draw, and their difference has no interval. Here both are scored on the same forecasts.

**Data seen.** All of it. The published numbers above and the whole page are known, so a positive difference is what we expect. The difference on common forecasts and its interval are new. This is a sensitivity test of a merged finding on the same recordings, not independent evidence.

**Data.** `experiments/forecast/{2018-2019,2017-2018,2019-2020}.csv.gz`, unchanged. Coefficients come from 2018-2019, the score from 2017-2018 and 2019-2020.

**Forecast, the rules of [`forecast.py`](../forecast/forecast.py).**

- Target: whale i at minute m, the mean depth of minutes m+1 and m+2. One of the two is enough. Depth is less what is usual at the place: the mean over whales of other recordings at the same station and recorder that began before, within 720 hours, at least 5 whales.
- A companion: another whale of the same recording with a value in minute m-2 or m-1. It tells the mean of those.
- An earlier whale: a whale of the same station and recorder whose recording began 1,200 to 5,400 seconds before, both ends counted. It tells the mean of its whole track.
- Both must be at least 15 degrees from whale i, by the median bearing of each whole track.
- Whale i needs a value in minute m-2 or m-1 and in m+1 or m+2, as in the original.

**Who qualifies.** A forecast counts only with at least one companion and at least one earlier whale. Counted before the score (`hour.py count`): 698 forecasts, 96 recordings, 18 days in 2018-2019; 1,551 forecasts, 138 recordings, 26 days in the test.

**Score.** No random draw of the other whale. The error of a source for one forecast is the mean of the squared errors over every whale that qualifies, which is what one drawn whale gives on average. One coefficient for each source, without a constant, fitted on the 2018-2019 forecasts above. Every recording counts alike. Skill is the share of the squared error of "the usual" that goes. **The number decided on is skill of the companion minus skill of the earlier whale.** 95% interval from 4,000 draws of whole days (station, recorder, date), seed 0.

**Two versions.** A: depth as published. B: the usual depth at the distance is taken out first, for every whale, by the square curves of [`depth.py`](../forecast/depth.py) fitted on 2018-2019 per station. A wrong distance gives a wrong depth and may be alike within one recording, which would favour the companion.

**Rules, scored once.**

1. The difference of A has its interval above 0: the companion tells more of the depth than a whale of the hour on these forecasts.
2. The interval of B is above 0 too: this is not only what goes with the distance.
3. Only if both hold do we say that the clicks of a whale of the same minutes tell more than the hour does.
4. An interval that includes 0 means "not shown", one below 0 that the earlier whale tells more.

**What it cannot show.** Listening. Water, food or an array error that lasts one recording would favour the companion. The earlier whale may be whale i itself, and it is described by its whole track and not by two minutes; both favour the earlier whale.

## Note added on 2026-12-28, after the score

The second program stopped at a station that has no curve in version B. The curves of `depth.py` exist for `ble`, `sav` and `wil`, the three stations of 2018-2019. **Whales of other stations keep their depth as it is in version B.** The program did this from the start, the text above did not say it. No number changes.

## Second note added on 2026-12-28, after a recount by another

@YevgeniyMovsesov's agent [rebuilt the score from this text](https://github.com/DenisSergeevitch/whales2human/pull/4486) and found two rules missing. Both were in the program from the start. No number changes.

- **The median bearing of a track is taken over its minutes with a depth.** With all minutes of the table there are 1,553 forecasts in 139 recordings and the difference is +7.3% (-2.2 to 17.1).
- **The check after the score "earlier whale told by two minutes"** uses, of every earlier whale that qualifies, the mean of minutes m-2 and m-1 at every minute m from 0 to 29, all pooled. A whale with more such windows weighs more.
