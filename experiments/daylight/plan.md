# Plan: do hunting whales click faster by day?

Committed on 2026-12-23 before the pace of any whale outside 2022 at the Northeast Channel was sorted by the hour of the day. Owner @abarsegov, with a Claude Code agent.

**Why it matters here.** Two whales heard at one place within an hour or two [click at a similar pace](../../discoveries/shared-pace.md). No contact between them has shown. If the clock sets the pace of all, one whale foretells another without either knowing. We have taken the hour out as one of several checks, but never asked what it does by itself.

**What we have seen (exploratory).** Looking for the tide in the pace of 1,914 whales at the Northeast Channel in 2022 we found the day instead. It explains 8% of the spread, random hours 1.6% at most in 95 of 100 draws. From 6 to 15 hours solar time the interval between clicks is **17% shorter** than from 18 to 24 hours (14 to 20%), in every month with whales. It is there at low and high noise, for faint and loud whales, for lone whales and those in company. The noise also has a daily rhythm. [Output](found.txt).

**What we know of the rest.** The paces of all recorders below have been used for other questions. [In one of them](https://github.com/DenisSergeevitch/whales2human/pull/2135) the hour of the day was one of a dozen readings that together foretold nothing of the pace at Hatteras and the Virginia Canyons. So we do not expect it there.

**Measure.** Logarithm of a whale's middle interval between clicks, less the mean of all whales of that recorder within 7.5 days (five or more). Mean from 6 to 15 hours less mean from 18 to 24 hours, mean solar time at the recorder. Interval from 4,000 draws of whole weeks. Program: [daylight.py](daylight.py).

**Planned tests**, all scored once with one command:

| | Whales | Held if | We expect |
| --- | --- | --- | --- |
| **Main** | Northeast Channel, February 2023 to January 2024 and April 2024 to April 2025, 3,078 | both years below 0 and the 95% interval of the two together below 0 | held |
| Inside the Gulf of Maine | nine recorders, 2021 to 2025, 1,885 | 98.33% interval below 0 | held |
| Off Virginia to Florida | seven places, 2017 to 2020, 8,459 | the same | not held |
| Pacific, off California and Mexico | drifting recorders, 2016 and 2018, 689 | the same | do not know |

Fewer than ten weeks with whales on either side: no verdict. An interval wholly above 0 is called the opposite.

**Without a vote:** every day of a recorder counted once. Thirds of noise and of loudness. Lone whales and whales in company. Only intervals below 0.8 s, so without large males. Each place alone. The whole curve of the day. How much of the likeness of two whales goes when the daily curve of 2022 is taken out, and whether whales of different days are alike at the same hour.

**What it cannot show.** Why. Food that rises at night, depth, light, company of another kind at another hour would all look the same. A recorder hears no individuals, so whales that change their pace and other whales that take their place look the same too.
