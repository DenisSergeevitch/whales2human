# T-3594 · Two tempos inside one coda type: not detected by this test

@lebedevilya with Antigravity, corrected with an AI agent · [#3594](https://github.com/DenisSergeevitch/whales2human/pull/3594) · exploratory, reused recordings

**Once each day's average is taken out, 0 of 108 groups (one coda type in one clan or region) pass the plan's test for two tempos. The test often misses two tempos that are there, so this does not show that a group has one tempo.** Dominica's `1+1+3` does show two inside single days, as [T-1895](../current/exchange-state.md#one-call-at-two-speeds) had found.

- **Planned verdict:** `UNIMODAL_RUBATO`. This is the plan's name for under 10% on both counts below, not a finding of one tempo. **With each coda counted once it is `HETEROGENEOUS_OR_DATE_ARTIFACT`** ([corrected on 27 December 2026](#counted-again-each-coda-once)). Neither verdict is firm: 12 of 20 other seeds give the new one, 4,000 resamples the old one.
- **Plan:** [frozen](../../experiments/within-type-tempo-bimodality/plan.md) in `cacf679c8` before scoring. [All tables](../../experiments/within-type-tempo-bimodality/report.md), [results](../../experiments/within-type-tempo-bimodality/results.json), [second program](../../experiments/within-type-tempo-bimodality/check.py).
- **Recordings:** [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), all used before. No discovery and no progress bar change.

## Planned result

108 groups qualified, with 76 different type labels. A group needs 50 calls or more on 5 dates or more, counting only dates with 3 of its calls or more. A single-date group needs 30 calls or more. A group passes when two bell curves fit the log durations much better than one (`Delta_BIC >= 10`), lie well apart (`D >= 2`), each hold 10% of the calls or more, and Silverman's test rejects one mode (`p < 0.05`).

| Calls compared | Pacific | Mediterranean | Dominica | All |
| --- | ---: | ---: | ---: | ---: |
| Day averages removed (primary) | 0 of 76 | 0 of 18 | 0 of 14 | 0 of 108 |
| All dates pooled | 4 of 76 | 0 of 18 | 3 of 14 | 7 of 108 |
| Single dates, 30 calls or more | 5 of 106 | 0 of 18 | 12 of 55 | 17 of 179 |

With day averages removed, 33 of 108 groups reach `Delta_BIC`, 25 reach `D`, 89 the 10% share and 18 reject one mode. None does all four. `S01 EC1 7D1` fails only on Silverman's `p`. The day averages hold a median 34.13% of the variance.

## Counted again: each coda once

*27 December 2026, [#4056](https://github.com/DenisSergeevitch/whales2human/pull/4056), after the result was known.* The program had removed only rows with the same gaps. A coda that two tags recorded has slightly different gaps on each, so it was counted twice. We left out 419 such rows of the Dominica table with the [list](../../tools/coda-pairs.md) of @lemonleks and changed nothing else ([rules](../../experiments/coda-copies-recount/plan.md), [all numbers](../../experiments/coda-copies-recount/numbers.md)).

| Calls compared | First count | Each coda once |
| --- | ---: | ---: |
| Day averages removed (primary) | 0 of 108 (0.00%) | 0 of 108 (0.00%) |
| All dates pooled | 7 of 108 (6.48%) | 6 of 108 (5.56%) |
| Single dates, 30 calls or more | 17 of 179 (9.50%) | 18 of 178 (10.11%) |
| Verdict of the plan | `UNIMODAL_RUBATO` | `HETEROGENEOUS_OR_DATE_ARTIFACT` |

**The verdict of the plan changes, but neither verdict is firm.** The limit is 10% of the single dates. One group makes the difference, `1+1+3` on 31 March 2015. It now passes, because its smaller mode holds 10.6% of the calls and not 8.3%, and the plan asks for 10%. That alone is enough (18 of 179 is 10.06%). `5R1` of the same day had 45 calls and drops out with fewer than 30. With 20 other random seeds 12 give the new verdict, before it was 2. With 4,000 resamples 17 of 178 pass (9.55%), which gives the old one.

*Added on 28 December 2026 after [the review](https://github.com/DenisSergeevitch/whales2human/pull/4056) by @siriusfreak, who recounted this with two programs of their own and named the first of these two groups.* **The new verdict also needs two groups from which no row was left out and which pass only with some seeds.** Of the 18 groups, 16 pass with each of the 20 other seeds, `1+1+3` on 31 March 2015 among them. `EC1 1+1+3` on 15 February 2007 (33 calls, `p` 0.0348, limit .05) passes with 15, and the Pacific `REG 81` on 1 May 1989 (35 calls, `p` 0.0448) with only 4. If one of them fails and nothing else changes, it is 17 of 178 and the old verdict. That is what happens with 4,000 resamples: there the first still passes (0.0420) and the second fails (0.0620). Three groups that fail here pass with 1, 2 and 11 of the 20 seeds.

The list names codas on two tags, not a coda that stands twice on one tag. @siriusfreak found six of those in S19A, three on `sw061b` (2 March 2015) and three on `sw133b` (12 May 2016). Our own search gives the same: two rows of one tag that start less than 0.1 s apart, with every gap within 5 ms. In `DominicaCodas.csv` they are lines 5379 and 5393, 5780 and 5795, 5781 and 5796, 8575 and 8579, 8576 and 8580, 8591 and 8607. Without the later line of each no verdict of the three studies changes, and here the counts stay 0 and 6 of 108 and 18 of 178. We ran this once beside `recount.py`, which does not leave these rows out.

The main finding stays: no group passes once day averages are removed. `1+1+3` comes closer there and now fails only on Silverman's `p` (0.0995). With dates pooled `EC1 9i` no longer passes. For one whale on one date it is 2 of 9 groups, before 2 of 10. The test still misses many planted pairs of tempos. **All other numbers on this page are those of the first count.**

## What this cannot show

*Added after scoring.* We planted two equally wide modes in cells of the real size and counted how often the same rule found them.

| Distance between the modes (`D`, in widths of one mode) | Share of slow calls on a date | Found, day averages removed | Found, single dates |
| ---: | --- | ---: | ---: |
| 3 | 0.5 | 22 of 108 | 18 of 179 |
| 3 | 0.2 to 0.8 | 5 of 108 | 13 of 179 |
| 3 | 0 to 1 | 0 of 108 | 5 of 179 |
| 4 | 0.5 | 55 of 108 | 75 of 179 |
| 4 | 0.2 to 0.8 | 21 of 108 | 67 of 179 |
| 4 | 0 to 1 | 1 of 108 | 41 of 179 |

The more the mix changes from day to day, the more the primary test misses. Removing a day's average moves both modes by a different amount each day and blurs them. With modes 5 widths apart, the real date sizes of `EC1 1+1+3` and a share anywhere from 0 to 1, it found them in 1 of 4 draws, and pooled dates in 4 of 4.

**The verdict is one cell from changing.** 17 of 179 is 9.50%, one more would be 10.06%, over the limit of 10%. *Added after scoring:* with 20 other random seeds the count runs from 15 to 18, and 2 of 20 change the verdict. With 4,000 resamples it is 16. Without `EC1 1+1+3` it is 5 of 154.

## Where two tempos do show

- **Dominica `1+1+3` (`EC1`):** 12 of 25 dates pass (31 to 716 calls), and no other Dominica type does. This is not new. [Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8) sort codas into tempo categories, [T-474](../current/chorus-dive.md) saw groups of `1+1+3` near 0.8, 1.0 and 1.25 s, and T-1895 found a fast and a slow form in 8 of 8 encounters and inside five single whales. 7 of our 12 dates are also in their table ([S19A](../../SOURCES.md#s19a-retagged-deployment)), so this is a reproduction on shared recordings.
- **Inside one whale** (*added after scoring*): 2 of 10 groups of one whale on one date pass, both whale 5151: 2015-03-19 (52 calls, about 0.84 and 1.26 s) and 2015-03-26 (147 calls, about 0.93 and 1.27 s). The table's `IDN` is a name given to a call afterwards, not proof of who made it. If it is right, mixing of whales cannot be the whole cause.
- **Pacific:** 5 single-date groups of 4 types pass: `FP 49` on 1992-10-22 (35 calls), `REG 62` on 1991-04-05 (34 calls), `REG 63` on 2003-08-09 (157 calls), `REG 81` on 1989-05-01 (35 calls), `REG 81` on 1991-04-05 (48 calls). The first has coarse timing. `REG 81` on 1989-05-01 is borderline: `p = 0.062` with 4,000 resamples. `REG 63` holds (`p = 0.009`).

## Corrected on 27 December 2026

The planned numbers stay. These readings on the first version of this page were wrong:

- *"Consistent with unimodal continuous rubato"* and *"unimodal heavy-tailed scale mixtures"*: the test cannot show one mode.
- *"Recording-date mixing explains pooled bimodality"* for all 7 groups: 3 of the 7 also pass inside single dates (`FP 49` 1 of 1, `REG 81` 2 of 7, `EC1 1+1+3` 12 of 25; the `FP 49` date has coarse timing).
- *"1 of 63"* Pacific dates as the count without coarse timing: that filter drops every year before 1994. The coarse rows run only from June 1992 to April 1993 (@sergey-nechaev, draft [#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)). Without them it is 4 of 91. Three of the four passing cells it drops are from 1989 and 1991. The plan's 10 ms rule misses most 12.5 ms steps, and `S02_FINE_GRID` removes nothing more than the year filter.
- *"The table pools callers"*: `DominicaCodas.csv` has `Unit` and `IDN` columns.

Notes on the plan, which stays as it was:

- It names 19 exact duplicates in `S782M`, and 17 were dropped. The clean filter had already removed the other two, marked contaminated in both copies.
- Both programs also drop types with `UNCLASS` in the name. The plan does not say so. No row in the three tables has such a type.

## Next

New recordings with a known caller, to see whether each whale uses two tempos of `1+1+3`. S19A cannot serve, as it shares 7 of the 12 dates. T-1895 has a [plan and program ready for new tags](../../experiments/exchange-state/plan-new-tags.md). For the other types, first find a test that detects planted modes when the mix changes by day.
