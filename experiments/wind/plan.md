# Plan · Do whales call differently when the sea is loud?

Frozen before any call measure was compared with wind. Owner @boris-timofeenko.

**Idea.** Wind makes most of the noise in the open sea at the pitch of sperm whale clicks. People and many animals speak up, slow down or say things again when it is loud. If a coda is a message to another whale, a loud sea should make it longer, slower or more often repeated. If codas are only a by-product of the whale's state, noise should change nothing. The weather does not listen to whales, so the direction of cause is clear.

**Three explanations.** *Adjustment:* more clicks, slower calls or more repeats in strong wind. *No adjustment:* no link. *Loss:* the recordist misses faint clicks and calls in strong wind. That makes calls look **shorter** and breaks up runs of one type, so it works against the first explanation.

## Data

| Role | Source | Dates in expeditions of 3 dates or more |
| --- | --- | ---: |
| First test | [S02](../../SOURCES.md#s02-pacific-codas) Pacific | 206 in 24 |
| Second test | [S782M](../../SOURCES.md#s782m-mediterranean-dialects) Mediterranean, `clean` rows | 83 in 16 |
| Second test | [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv` | 90 in 7 |

Wind: daily mean at 10 m from ERA5 by the archive of Open-Meteo, local day, nearest sea cell at the median position of the expedition. Seen so far: dates, places and counts. All three catalogues served other questions, such as the [moon](../moon/plan.md). @yes-i-like-pina-coladas collected wind for Galápagos days in [#686](https://github.com/DenisSergeevitch/whales2human/pull/686). We know of no test of wind against calls.

## Measure

- **Unit:** one place and date with 5 calls. **Expedition:** one place and year with 3 such dates.
- **Count:** ln(clicks) minus the mean of the collection and clan, mean over the date.
- **Tempo:** ln(duration) minus the mean of the collection, clan and click count, calls of 3 to 10 clicks, mean over the date.
- **Repeats:** share of neighboring calls of one type minus the share expected for a random order of the same calls. Dates with 20 calls and a known order only, so not Dominica: 182 dates in the Pacific, 64 in the Mediterranean.
- **Noise:** ln of wind speed, not below 1 m/s. Noise in decibels rises about in step with it.
- **Score:** correlation after centering both inside each expedition. Dates count equally. Given as the change from 3 to 10 m/s.
- **Comparison:** each expedition gets the wind of the same calendar days, moved by −7 to +7 days, of one of twelve other years (6 before, 6 after), 20,000 times. This keeps season and spells of wind.

**Amended before any score:** eleven other years (6 before, 5 after). The sixth year after the Balearic expedition of 2021 has not happened yet.

## Verdict

- **P1.** Pacific, two-sided p < .0167 for any of the three measures.
- **P2.** The same sign in the pooled other seas (Repeats: Mediterranean) with one-sided p < .05.
- **Adjustment supported:** P1 and P2, with a sign toward more, slower or repeated. **Loss or something else:** P1 and P2 with the other sign. **Lead:** P1 only. **Not shown:** P1 fails.
- All seas are scored once and reported with 95% intervals.

## Sensitivity, before the real score

Give every expedition a wind of another year, add a change of 0, 5, 10 and 20% from 3 to 10 m/s (for Repeats 0, 5 and 10 points), and count how often P1 finds it. At 0 each measure must pass in 0 to 4% of sets.

## Check

A second program: ranks inside expeditions, and as comparison a turn of the wind among the working days of the expedition by a random number of days. It keeps the choice of the crew, who stay in port in strong wind.

## What a miss would not show

Crews work on calmer days, so strong wind is rare. Whales can dive below some of the noise. Loudness of clicks is not in the catalogues, and calling louder would be the simplest adjustment.
