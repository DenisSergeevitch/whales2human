# Plan: at Savannah Deep and Wilmington, are whales an hour apart alike in depth?

Written on 2026-12-25, 20:57 UTC, before any two whales of different recordings were compared at these two places with a distance between them. Owner @cheack, with a Claude Code agent.

**Why.** [What hunting whales share lasts an hour or two](../../discoveries/shared-hour.md) (T-2097, @abarsegov) rests almost wholly on Blake Escarpment. It names what would refute it: *"at another site with distances, whales an hour apart, too far away to be one, that are no more alike than whales of other days."* We run that test for depth, at the two sites where the [shared depth](../../discoveries/shared-depth-elsewhere.md) of one recording held.

## Data

[`elsewhere.csv`](../depth-elsewhere/elsewhere.csv) of T-2559, SHA-256 in the program. One row per whale: recorder and deployment (`sav…` Savannah Deep, `wil…` Wilmington), start time of the recording, middle depth after the way down, horizontal distance and bearing from the recorder. No audio.

**Seen before this plan:** at these two sites, two whales of one recording correlate at +0.43 and whales of other recordings of the same calendar day at +0.12 (0.05 to 0.22), with no distance limit, so one whale heard again counts there. Both sites were about 12 to 14% of a pooled count in T-2097. The two tables of Blake Escarpment, used below to set the line and to measure power, were seen in full.

**Known doubts about the table.** Open pull requests [#2967](https://github.com/DenisSergeevitch/whales2human/pull/2967) and [#3016](https://github.com/DenisSergeevitch/whales2human/pull/3016) place these depths again from the sound. We use the table as it is in `main` and say so on the result page.

## Rules

- **Depth of a whale:** `Whales.plain()` of [`elsewhere.py`](../depth-elsewhere/elsewhere.py), unchanged: from the depth we take what is usual for the deployment, the distance (a parabola) and the bearing (cosine and sine), fitted by least squares for each site, then divide by the spread at that site. A site is the first three letters of the deployment.
- **Second version, against the place:** `Whales.strangers()`, unchanged: less the mean of the whales of the same site that hunted within 700 m of the spot three days or more before or after, at least three of them.
- **Partner of a whale:** a whale of the same site, in another recording, started **0.2 to 1.5 hours** before or after, 15 degrees apart or more as seen from the recorder, and **too far away to be the same whale**: the two places are at least 2 m/s times the time between the recordings apart, and never less than 2.4 km (2 m/s for 20 minutes). This is the rule of `--other` in [`hour.py`](../moves-together/hour.py).
- **Score:** as `hour.py`: each whale with a partner gives the mean product of its depth and its partners' depths. A whale weighs 1 / square root of the number of such whales of its station-day. Score = weighted mean. 0 is no relation.
- **Interval:** whole station-days drawn 20,000 times, 95%. Few days carry the weight here, so both arms are widened by `factor` of [`cover.py`](../day-intervals/cover.py) (T-2716) from the day weights. **The widened interval decides.**

## What decides

The line: half of the score that the same program gives for Blake Escarpment (`escarpment.csv`), same partners, same version.

| Verdict | Rule |
| --- | --- |
| **HELD** | the widened lower end is above 0 for both versions |
| **CONTRADICTED** | the widened upper end of the plain version lies below the line, or that of the version against the place below its line |
| **UNDECIDED** | anything else |

We expect HELD to be uncertain and UNDECIDED likely: there are only two small sites and the far rule removes many pairs. If neither interval can clear 0 or the line in the power runs, the page will say that these tables cannot test it.

## Power, before the score

Station-days of Blake Escarpment are drawn until they hold as many whales with a partner as the two sites together, 300 times, and scored by the same rules: how often HELD? The same with the depths of whole station-days dealt anew among whales, so that there is nothing to find: how often HELD or CONTRADICTED? Only counts of the two test sites (whales, partners, station-days) are read before this.

## Without a vote

1.5 to 6 hours and three days or more, at both sites. Without the far rule. Far rule with 1 km added, and with 2.5 m/s. Each site alone. The same recording less 0.2 to 1.5 hours. Without the heaviest station-day.

## Cannot say

Whether whales hear each other: food or water of the hour would do the same. Depths come from echoes and can share errors within a day, which whales of other days do not share. So HELD would mean "alike within an hour in this table", not why.

## Added on 2026-12-25, after the counts and power, before the score

- The two sites give **84 whales with a partner on 16 station-days** (11 and 5), 160 pairs ([count](count.txt)). That is little.
- **Power** ([output](power.txt)): with whales as at Blake Escarpment the verdict would be HELD in only 69 of 300 draws (23%), CONTRADICTED in 10, UNDECIDED in 221. With nothing to find: HELD 19 (6%), CONTRADICTED 152 (51%). So **UNDECIDED is the likely outcome**, and it will not count against the finding.
- In the power runs the widening factor is computed once, from the day weights of the two test sites, not anew for every draw.
- A station-day is one site on one date. The line comes out at +0.17 (plain) and +0.16 (against the place), half of +0.35 and +0.33.
