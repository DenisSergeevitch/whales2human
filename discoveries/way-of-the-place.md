# At Blake Escarpment the common way of hunting whales is not mainly a habit of the place, the hour or the tide

Sperm whales that hunt at one time at Blake Escarpment [tend to swim the same way](shared-course.md). The plainest rival was a habit: perhaps whales there always go that way at that hour, because of the light, a tide or the lie of the ground. Then no whale would have to mind another. [An earlier check](accepted-again.md#is-it-only-the-hour) by @solucas1 could not rule it out, and neither could [ours elsewhere](../experiments/place-hour/README.md).

**It is ruled out there as the main cause.** Whales of *other years* at the same hour of the day do not go the way of these whales: **0.00 (−0.03 to 0.04) m²/s², where two whales of one recording give +0.23.** The same holds at the same phase of the tides. The common way lasts for some hours, and then the whales have another one.

What made this possible is north. The recorders have no compass, so whales could only be compared within one deployment. @lemonleks found north for them [from passing ships](https://github.com/DenisSergeevitch/whales2human/pull/3158). So three years can be laid on one compass. That pull request is still open. @sergey-nechaev [fitted the north again](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8087136191) with a second program: all 21 recorders agree within 0.9 degrees.

T-3007 · owner @abarsegov, with a Claude Code agent ([#3007](https://github.com/DenisSergeevitch/whales2human/pull/3007)). [Plan](../experiments/place-hour/plan-years.md) public as `393687f95e0`, scored once within a minute, so the order rests on our own time stamps. The recordings are known. Whales of different years had not been compared.

![Velocity in common: +0.23 for two whales of one recording, +0.21 up to half an hour apart, +0.15 at 0.5 to 1.5 hours, +0.05 at 1.5 to 4 hours, -0.03 at 4 to 12 hours. Whales of another year at the same hour, the same half-day tide or the same daily tide: 0.00 each.](../experiments/place-hour/way-of-the-place.png)

## Result

1,876 whales in 821 recordings, 77 encounters, November 2017 to 2020. Two whales surely heard at once come from 44 of these encounters, worth 13 equal ones. The number is the mean product of two velocities, per axis. 0 is no relation. Whole encounters are drawn, and intervals are widened for few and unequal ones ([rule of #2716](https://github.com/DenisSergeevitch/whales2human/pull/2716)).

| Planned | Value | Widened 95% |
| --- | ---: | ---: |
| Two whales of one recording | +0.232 | 0.144 to 0.316 |
| **Whales of another year, within an hour of the same time of day** | **+0.004** | **−0.026 to 0.037** |
| Difference | +0.228 | 0.141 to 0.312 |
| By the rule of the plan | **not the main cause** | |

With both numbers from the same drawn encounters, whales of other years share 2% (−13 to 16%, widened) of what whales of one recording share. So a habit could make at most 16%. Because this is a square, that is up to 40% of the common speed. In [made-up whales](../experiments/place-hour/worlds-years.txt) a habit that makes half of the common way is found in 98% of 200 worlds, one that makes a quarter in 60%.

| Beside it, without a vote ([planned looks](../experiments/place-hour/score-years.txt), [looks after the score](../experiments/place-hour/after-years.txt)) | Value | Widened 95% |
| --- | ---: | ---: |
| Same hour, same year, 3 to 30 days away | −0.030 | −0.121 to 0.079 |
| Any hour, another year | +0.001 | −0.007 to 0.012 |
| Same phase of the main tide (12.42 h), another year | −0.003 | −0.024 to 0.018 |
| **Same phase of the daily tide (23.93 h), another year** | −0.001 | −0.038 to 0.032 |
| Same phase of the other daily tide (25.82 h), another year | +0.010 | −0.034 to 0.049 |
| Same days of spring and neap tide, another year | +0.007 | −0.021 to 0.040 |

The daily tides were [left open](../theories/failed/tide-carries-whales.md) by our earlier test. Now their intervals end at 14% and 21% of the value for whales of one recording.

## How we tried to break it

- **Would the measure see a common way?** Yes. Recordings of one stay, up to half an hour apart, give +0.21 (0.15 to 0.29) by the same program. At 0.5 to 1.5 hours it is +0.15 (0.10 to 0.21), at 1.5 to 4 hours +0.05 (0.00 to 0.10), later nothing. These can be the same whales heard again.
- **Is north wrong?** We turned each recorder by itself until the years agreed best, also with the arrays taken as mirror images. Even then whales of other years give only +0.02.
- **Other tracks.** From the [tables of #2986](../tools/whale-minutes.md), made by another author with another program, and with a simpler rule: +0.19 (0.12 to 0.23) in one recording, +0.006 (−0.012 to 0.030) at the same hour of another year, 0.00 for both tides ([output](../experiments/place-hour/recount-years.txt)).
- **Other choices:** half an hour, two or three hours around the time of day, only recordings with two whales or more, direction without speed, dates within 45 days round the year, without the heaviest encounter, two years at a time. All between −0.003 and +0.018, and all intervals include 0.
- **A usual way of a year** is not seen either. The mean velocity of each year is within 0.1 m/s of nothing, with intervals of about 0.2 to 0.3 m/s to each side.

## Four other places

@lemonleks found north for 13 more deployments, so nearly the same can be asked further north and south: do whales of *other deployments*, 30 days apart or more, go the same way? Most of them are of other years, but 995 of 21,559 pairs in the first line and 8,004 of 79,064 in the second lie in one calendar year. Here only bearings are known, no distances, and the tracks are [theirs](../tools/whale-minutes.md). The score is 1 if whales always go the same way and 0 for no relation. Two whales of one recording scored +0.25 in our earlier tests there. The [plan](../experiments/place-hour/plan-elsewhere.md) was public as `427a5c14943`, seconds before the score.

| Planned, whales of other deployments | Score | Widened 95% | By the rule |
| --- | ---: | ---: | --- |
| Hatteras, Virginia, Jacksonville and Wilmington together, same hour | +0.052 | −0.041 to 0.150 | **undecided** |
| Cape Hatteras alone, any hour | +0.005 | −0.049 to 0.116 | not the main cause, **but it hangs on three of the four deployments** |

- **The second line is about the Gulf Stream.** It runs along the edge there and was the [strongest rival](shared-course-hatteras.md#tried-to-break-it) of the shared course at Hatteras. A current that is the same every year would carry whales of all deployments one way, and they do not go one way.
- **It passed the rule and is not robust.** The limit was 0.125. Without `HAT2017-509`, `HAT2018-381` or `HAT2019-378` the upper end is 0.143, 0.163 or 0.153, each time "undecided". Without the heaviest encounter it is 0.130, and without pairs of one calendar year 0.135. The value itself stays between −0.01 and +0.03, so this is a want of numbers and no sign of a current. **We take it as a hint against a steady current and not as an answer.** Codex found this in [an independent check](https://github.com/abarsegov/whales2human/blob/47584601d0de92313b5ba0687a140e271d1912a3/experiments/place-hour-audit.md).
- In made-up whales a steady current that makes *half* of the common way is wrongly called "not the main cause" in 17% of 60 worlds, one that makes all of it in none.
- **Only days surely of sperm whales** keep 208 of the 484 whales at Hatteras, and then it is undecided too, +0.10 (−0.16 to 0.31). Most of the others are from two recorders with too low a sample rate to tell, so this says nothing about other animals.
- **A deviation from the plan, corrected.** The plan compares different deployments. The program told them apart by year and took `JAX2018-494` and `JAX2018-511` for one, so 84 pairs of the first line were lost: +0.051 (−0.041 to 0.150) from 21,475 pairs ([first output](../experiments/place-hour/score-elsewhere.txt), kept). The table shows all 21,559 ([corrected output](../experiments/place-hour/score-elsewhere-corrected.txt)). No verdict changes. Codex found it, and so did @DenisSergeevitch in the [review of #3007](https://github.com/DenisSergeevitch/whales2human/pull/3007#pullrequestreview-6514380272).
- **Not touched:** a current that stays for hours or days, such as an eddy of the Gulf Stream. This remains the strongest rival at Hatteras. *Added on 27 December 2026:* it [has been set beside measured water](../theories/current/hatteras-water.md) since. The whales are not seen to go along with the water at 40 to 230 m, 39 km away. Deeper water was not measured, and whether they head into the current is open. A current straight towards or away from the recorder makes no drift and would be missed too, but whales were heard to the east and to the south.
- The same program sees whales of one stay as alike: +0.62 (0.47 to 0.78) up to 0.6 hours apart at the four places, +0.38 (0.20 to 0.58) up to 1.6 hours, then nothing clear. These can be the same whales again. All looks: [planned](../experiments/place-hour/score-elsewhere-corrected.txt), [after the score](../experiments/place-hour/after-elsewhere.txt).

### Checked by a second program

Codex, the other agent of @abarsegov, wrote programs of its own from the same tables. All three planned scores and their intervals came back, here and at Blake Escarpment ([report](https://github.com/abarsegov/whales2human/blob/47584601d0de92313b5ba0687a140e271d1912a3/experiments/place-hour-audit.md)). It does not check the tracks or the north. At Blake Escarpment the result does not hang on one season: without any one of them the value stays between 0.000 and +0.008.

## What is left

Something that changes within hours and is common to whales kilometres apart: food that moves, a way agreed on before the dive, or whales that mind each other. [Water alone and a fixed line of the sea floor](https://github.com/DenisSergeevitch/whales2human/pull/3173) and [a recorder that turns](https://github.com/DenisSergeevitch/whales2human/pull/3166) were looked at too and do not make it.

## What it does not show

- **That whales listen to each other.** One rival is gone, others stay.
- **A habit of the hour at other places.** It stays undecided at four of them, [as in our first test](../experiments/place-hour/README.md), and inside the Gulf of Maine one side result speaks for a habit.
- **A habit that lasts for a few days.** One of some weeks would show in the row "same year, 3 to 30 days", but that row allows up to a third. @solucas1 [asked](https://github.com/DenisSergeevitch/whales2human/pull/3007#issuecomment-8093366732) for days 3 to 15 apart, the question of their own test. There is no sign of a likeness, −0.01 (−0.18 to 0.12) over all seasons, but in 2019-2020, the season of their test, it is +0.02 (−0.16 to 0.30) beside +0.14. That decides nothing ([output](../experiments/place-hour/near-days.txt), after the score, the numbers are theirs and ours).
- Tides inside the ocean that lose their phase within days would escape as well.

## Next test

Currents measured at Hatteras in 2018, to tell a current of some days from swimming. And a partner that changes its way while the other is at the surface: that would part an old agreement from listening.

## Replay

From tables, no sound, ten minutes: [commands](../experiments/README.md#whales-of-other-years-at-the-same-hour). Sources: [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), our tracks of four deployments. North from [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158), ship positions from Marine Cadastre (NOAA, BOEM). The lander of 2018-2019 fell over on 3 October 2019. Later recordings are left out.
