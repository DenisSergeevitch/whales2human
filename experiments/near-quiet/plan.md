# Plan: does a hunting whale make slow clicks less often when another hunts near its direction?

Written on 2026-12-25, before the relation was computed for any recorder named below. Owner @abarsegov, with a Claude Code agent.

## Question

[T-2803](https://github.com/DenisSergeevitch/whales2human/pull/2803) by @1nkfox (open) counted the slow clicks of each hunting whale at the entrance to the Gulf of Maine. After the score they saw that a whale with another one near in direction, less than 30 degrees away, makes about half as many for each such neighbour: x0.55 (0.44 to 0.69). They call it a lead, because it was found on recordings they knew, and it is weak without the season 2023 (x0.71).

We ask whether it holds inside the Gulf of Maine, at other places and in other years. The sound is the usual clicks of the neighbour. The behaviour is slow clicks of a whale that hunts in the same recording of 5 or 9 minutes. Both are counted in the same recording, so this is no forecast.

## Seen before

- **The recordings are ours and known for other questions:** pace, course, starts and stops ([S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)). Slow clicks were never looked for in them.
- **For this plan** we counted recordings, whales, whales with a neighbour, and callers. How callers and neighbours go together was not computed.
- **The entrance** (Northeast Channel, 2022 to 2025) was used to choose the rule. Its scores are in [known.txt](known.txt).

T-2803 names two other recorders for its own next test, `AE22023-705` and `WIL2020-371`. We leave these out and do not use them.

## Which rows of slow clicks count

Chance makes rows too. We moved every click by up to 2 s and searched again. At the entrance a third of the rows remain. At most recorders inside the Gulf more than half remain (45 of 148, 29 of 69, 36 of 40, 32 of 48, 49 of 59, 65 of 67, 38 of 57, 23 of 25), and off Virginia, `VAC2019-510`, all of them (426 after, 350 before).

So only **steady** rows count here, with a scatter of the gaps below 0.06. At the entrance 7 of 163 calls are then left to chance. The neighbour effect there is x0.54 (0.36 to 0.76) with this limit and x0.57 without it. We saw both before we chose. Recorders off Virginia to Florida are left out: 13 of their 131 steady callers are hunting whales.

## Data

Thirteen recorders with four hydrophones at five places inside the Gulf of Maine, February 2021 to March 2025, 16,575 recordings in which a first look had found clicks. [`arrays.json`](arrays.json) names the folder of each and the shape of its array. [`whales.csv.gz`](whales.csv.gz) lists the whales, [`rows.csv`](rows.csv) the rows of slow clicks. [Counts](count.txt): 25,473 whales, half of them with another near, 198 steady callers, **83 of them hunting whales**, more than half at Georges Basin.

## Count

1. **Whale:** a direction with 30 usual clicks or more within 6 degrees and 20 intervals of 0.25 to 1.6 s, 13 degrees or more from the next, as in [T-2122](../../discoveries/slow-click-audience.md).
2. **Caller:** a steady row of five slow clicks or more, by the search of [T-2038](../../discoveries/slow-click-listeners.md). Rows closer than 15 degrees to an earlier caller of the recording are the same caller.
3. **Call of a whale:** the whale nearest to the caller, if less than 6 degrees away. A caller from any direction would meet each whale in q = 12/360 of cases. With K whales the nearest one gets (1 - q)/(1 - Kq), the others -q/(1 - Kq), which is 0 on average for a caller that does not hunt.
4. **Near:** the number of other whales less than 30 degrees away. **Farther:** the number of all others.
5. **Model:** calls of a whale = rate of its day x f^near x g^farther. The day is a UTC day of one recorder, short and long recordings apart. Its rate drops out.

## Rule

`python3 near.py score`, once, all thirteen recorders together. f is the effect of each near whale.

- 95% interval from 2,000 draws of whole weeks of a recorder.
- p from random signs for the weeks: how far the callers of each week stand from what f = 1 expects.

| Verdict | When |
| --- | --- |
| **Held** | upper end below 1 and p < .05 |
| **As large as at the entrance is excluded** | lower end above 0.54 |
| Undecided | otherwise |

Both of the first two can be true: held, but smaller.

**Reported without a vote:** whales farther off, whales of one recording compared, 13 to 19 and 20 to 29 degrees apart, the whales in this direction one to two hours before and after, rows below 0.04, all rows, each recorder left out.

**We expect** "held".

## What the test can see

Planted callers on the real lists, as many on each day as there are, 42% of them hunting whales ([output](power.txt)). In the lines with spread the effect differs from week to week, by a factor of 1.65 for one standard deviation.

| True f | Spread between weeks | Held | As large as at the entrance excluded |
| ---: | --- | ---: | ---: |
| x1.00 | none | 4% | 72% |
| x1.00 | yes | 3% | 68% |
| x0.85 | none | 14% | 42% |
| x0.70 | none | 39% | 16% |
| x0.54 | none | 79% | 2% |
| x0.54 | yes | 57% | 4% |
| x0.40 | none | 98% | 0% |

So an effect as large as at the entrance is found in about four of five studies, and in three of five if it differs from week to week. x0.70, the value without 2023, is found in two of five. With no effect the rule says "held" in 3 to 4% and excludes the large effect in about 70%.

## What it cannot tell

- **Why.** A whale may hold back beside another, or whales that never make slow clicks may be those that keep together. T-2803 says so too.
- **Near in direction is not near.** Two whales 20 degrees apart may be kilometres from each other. This blurs an effect of closeness and does not make one.
- **One whale written down twice** would give each entry half of the calls. We looked at this at the entrance. The clicks of a near pair fall at all places between each other's, as those of pairs far apart do, and with as little scatter.
- **The same whales** may return, and 36 of the 83 calls come from one recorder.

---

**Two names corrected after the score, 2026-12-25.** The plan above is as frozen. It says five places and puts more than half of the 83 callers at Georges Basin. The places are four. The callers, 52 of 83, belong to `georges2022` and `georges2024`, which is AEON2, 85 km inside the Northeast Channel. Our short name was misleading. Data, count and rule are not touched.
