# T-625 · Does one day update the next days' opening tempo?

A first-day update reduced average absolute log error by **10.73%**
across 109 Pacific site-days. But it improved four test years, tied
two and lost five. Without Galápagos the gain shrank from .032043
to .000089. **Inconclusive.** The descriptive year sign check yielded
264/2,048 (.129), above the frozen .05 limit.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[#625](https://github.com/DenisSergeevitch/whales2human/pull/625) ·
[Plan](../../experiments/field-season-plan.md) ·
[Reproduction](../../experiments/README.md#first-day-forecast)
· Exploratory archive reuse.

## A prediction before the next day's calls

The first two intervals give an opening rate of two divided by
their combined seconds. For each site and date in
[Hersh et al. S02](../../SOURCES.md#s02-pacific-codas), take the
median natural log rate among usable codas. Given the first archived
day in a new calendar year at a site, predict that value for every
later archived day there that year. A new caller mix could make
recent calls useful. If the repertoire is stable, many historical
days could do better.

History H is the median daily value over all earlier years at that
site. The update averages H and the first day's value equally. We
also try the first day alone and averaging H with the most recent
qualifying day **before** that year. No later target updates the
forecast. Each day needs five calls with at least three marked
clicks and both opening gaps at least 15 ms. At least two historical
days are needed. We never replace an unusable first date.

From 24,237 calls we excluded 37 with incomplete or conflicting dates
and 176 failing the opening rule. The remaining 24,024 usable openings
feed the daily summaries. The archive spans 256 site-days and 52
site-years. Seventeen site-years had no later day. Five more had too
few first-day calls, 17 lacked historical support, and one had no
usable later target. Of 204 days after a first date, 92 had no
forecast and three lacked a usable target. There were 12 scored
site-years at five sites over 11 years. Each site-year owes its
weight to the calendar rather than the number of marked codas.

## Results on exactly the same days

We average absolute log errors over days at each site in a year,
then sites in that year, then years. Gain is history minus update.
The year omission column keeps forecasts fixed. A year's data can
enter the history for later years.

| Year | Site | Days | H | Update | First only | Earlier update | Year gain | Gain omitting year |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1987 | GAL | 29 | 0.12607 | 0.13039 | 0.16889 | 0.12373 | -0.00432 | +0.03568 |
| 1989 | GAL | 12 | 0.23413 | 0.25094 | 0.27092 | 0.28836 | -0.01681 | +0.03693 |
| 1991 | GAL | 2 | 0.37413 | 0.37413 | 0.37413 | 0.37413 | +0.00000 | +0.03525 |
| 1993 | ECU | 2 | 0.16824 | 0.16824 | 0.18844 | 0.16824 | +0.00000 | +0.03525 |
| 1995 | GAL | 7 | 0.32674 | 0.33001 | 0.33389 | 0.43649 | -0.00327 | +0.03557 |
| 1999 | GAL | 10 | 0.32216 | 0.23206 | 0.14668 | 0.32200 | +0.09010 | +0.02624 |
| 2007 | JPN\_Og | 5 | 0.18927 | 0.21373 | 0.24035 | 0.21241 | -0.02446 | +0.03769 |
| 2008 | JPN\_Ku | 3 | 0.22751 | 0.33616 | 0.53151 | 0.24462 | -0.05755 | +0.04100 |
| 2008 | JPN\_Og | 7 | 0.34728 | 0.35372 | 0.36016 | 0.34766 | -0.05755 | +0.04100 |
| 2010 | NZL\_S | 3 | 0.27872 | 0.19636 | 0.36174 | 0.29360 | +0.08236 | +0.02701 |
| 2013 | GAL | 13 | 0.51123 | 0.25240 | 0.28140 | 0.30949 | +0.25883 | +0.00936 |
| 2014 | GAL | 16 | 0.46665 | 0.43906 | 0.41147 | 0.36441 | +0.02759 | +0.03249 |

The two 2008 sites share one year gain. Overall, the update scored
.266569 against .298612 for H, .293069 for first day alone and
.289909 for the earlier update. Pooling all days gave a gain of
.037717. The descriptive sign reference assumes independent,
symmetric year gains. Shared histories, recurrent animals and
repeated recording methods can violate those assumptions.

| Challenge | Days | Sites | Years | H | Update | Gain | Pooled gain |
|---|---:|---:|---:|---:|---:|---:|---:|
| Remove GAL | 20 | 4 | 4 | .230905 | .230816 | +.000089 | −.012313 |
| Wait at least seven days | 80 | 4 | 10 | .287349 | .260567 | +.026781 | +.036894 |
| Distinct opening pairs per day | 109 | 5 | 11 | .299064 | .266243 | +.032821 | +.038316 |

Galápagos supplied 89 of 109 days. On 11 February 2013 there,
the target was 2.32990 log units. Forecasts of 1.56184 and 1.93268
gave the largest individual gain, .37084. NZL_S on 11 September
2010 provided a largest positive weighted contribution (+.00777).
Five days later the very same shift from 1.85320 to 1.59687 moved
away from a target of 2.04490. That day gave the largest loss
(.25633 unweighted, .00777 weighted). Altogether 2013 supplied
.258826 / 11 = .02353 of the .03204 gain.

Sites without a score were BAK, BOW, CHL_N, CHL_S, EAS, ESP, KIR,
MID, MNP, MRQ, NRU, NZL_N, PAL, PAN, PER, PNG, SOC and TON.
Unscored archive years were 1978, 1985, 1992, 1994, 1996, 2000,
2001, 2003, 2004, 2006, 2009, 2011, 2012, 2015 and 2017.

[Independent recalculation](../../experiments/field_season_check.py)
rebuilt the history for each day separately. All targets and forecasts
agreed within 1e−12 across 218 primary and deduplicated rows.
Unlike the [fourth-gap comparison](https://github.com/DenisSergeevitch/whales2human/pull/623),
this tests a new day's aggregate before hearing it. It cannot
identify a caller, a listener or a response. Effort, recording
conditions and selection can change observed daily tempo. The next
test needs new years at several sites outside Galápagos, with
similar effort on first and later days and a fixed marking protocol.
