# T-2544 · Two-minute departures after staggered returns

The close Gulf of California group began its next listed deep dive within two minutes in **6 of 26 gaps**, compared with **1.67 of 26 expected** at matched times (+16.67 percentage points). The mostly distant group gave **12 of 73 versus 13.96 expected** (−2.68 points). In two of eight planned clock stresses the close-group surplus reversed. The five-point excess required by the [frozen plan](plan.md) **was not established**. The diagnostic concerns published dive boundaries from two previously used groups.

29 December 2026 · @SeiOkami with OpenAI Codex · [#4636](https://github.com/DenisSergeevitch/whales2human/pull/4636) · parent [T-2544](../../theories/failed/companion-gain.md) · [plan commit](https://github.com/SeiOkami/whales2human/blob/bb9646e2d648e5b0d735bf660182ad7d9c08e1c2/experiments/phase-matched-departures/plan.md).

## How we matched the gaps

[T-2544](../../theories/failed/companion-gain.md#the-first-two-minutes) used shifted companion records and found an excess between one and two minutes. Here A's listed departure indexes a gap between two of B's listed deep dives. We kept only cases where the previous returns of A and B were separated by more than five minutes. Each control is the same elapsed second in a different gap between B's deep dives, from the same six-hour UTC band and within 24 hours, when A is also between deep dives and their prior returns are staggered. Each B gap contributes at most one observed index. The sum of the control fractions gives the expected count.

| Group | Oriented indexes | In time window | B strictly between dives | After stagger screen | Distinct B gaps | With controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March, close | 1,383 | 684 | 160 | 65 | 49 | 26 |
| April, mostly distant | 2,187 | 1,545 | 203 | 130 | 101 | 73 |

The matched March set has 20 cases without a subsequent listed deep-dive start within two minutes. Of the 23 unsupported March indexes, four had a start in two minutes. The April matched set has 61 cases without a start within two minutes, and four of 28 unsupported indexes had one. The March controls use 37 unique B gaps, 18 also indexed as actual gaps and 11 reused across indexes. The April controls use 108 unique B gaps, 50 also indexed as actual gaps and 53 reused across indexes. A itself departed during the control outcome window at 17.3% of the March and 20.9% of the April control weight. These repetitions and crossovers limit what the comparison can resolve.

| Study arm | March observed / matched | March expected | March difference, pp | April observed / matched | April expected | April difference, pp |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Staggered returns | 6 / 26 | 1.667 | +16.67 | 12 / 73 | 13.958 | −2.68 |
| All prior-return separations | 31 / 96 | 23.356 | +7.96 | 20 / 141 | 20.676 | −0.48 |
| A's age within 120 s | 1 / 8 | 0 | +12.50 | 4 / 29 | 4.333 | −1.15 |
| Original matching on those same tighter subsets | 1 / 8 | 0 | +12.50 | 4 / 29 | 5.567 | −5.40 |

Including all return separations changes the roster as well as the comparison. Closer matching on A's age leaves just eight March indexes, one with a positive endpoint, and increases the weight of April control crossovers to 42.2%. The stronger matching has too little March support for a separate claim.

| B tag | March observed / matched | March expected | B tag | April observed / matched | April expected |
| --- | ---: | ---: | --- | ---: | ---: |
| 4400837 | 3 / 8 | 1 | 4400829 | 1 / 7 | 2.5 |
| 4405841 | 2 / 11 | 0.333 | 4405883 | 8 / 44 | 6.858 |
| 4405843 | 0 / 1 | 0 | 4405910 | 3 / 20 | 3.6 |
| 4405963 | 1 / 6 | 0.333 | 4405922 | 0 / 2 | 1 |

## Clock and influence checks

Deleting each March tag in both roles and rematching leaves +6.67 to +19.05 percentage points, with 7 to 24 matched gaps. Excluding both orientations of the timing-sensitive 4405841/4405963 pair from selection gives 5 of 22 versus 1.67 expected (+15.15 points). Fixed −120 s and +120 s shifts of one tag at a time give −3.47 to +16.67 points in March. Shifting 4400837 +120 s gives 1 of 26 versus 1.5 expected. Shifting 4405841 −120 s gives 2 of 24 versus 2.83 expected. The shifts are sensitivity checks, with no fitted clock adjustment. April's eight shifts span −3.04 to +1.35 points.

The nominal timing contrast survives matching B's age and UTC band. It can reverse within the planned clock stresses. One close encounter and one decoy cannot resolve population uncertainty or establish a common-cycle explanation. The list preserves completed dives only, without continuous pressure, prior motion or sound. B may have made shallow excursions or started a descent earlier than the listed boundary. A's status as a completed deep dive requires future evidence. Individual reception, continuous surface state and proximity at these landmarks are unknown. A next test would use independent groups of pressure and audio tags with verified relative clocks, caller attribution, arrival and measured pre-cue movement.

## Post hoc review of control support and timing

[@cheack independently confirmed the main figures](https://github.com/DenisSergeevitch/whales2human/pull/4636#issuecomment-8178792195) and checked how many controls support the March estimate. A recipient-first recount of the pinned manifest found the same pattern. Only 3 of the 26 matched sets contained a control departure within 120 s, and those sets account for the entire expected count of 1.667. There were 14 sets with one control, three with two, eight with three, and one with six. Three of the six observed departures had no corresponding positive control. Four of the six came from March 28 and two from March 29, counting by UTC date of A's departure within this one encounter.

| March check | Observed / matched | Expected |
| --- | ---: | ---: |
| First 60 s | 1 / 26 | 1.00 |
| First 120 s, original comparison | 6 / 26 | 1.67 |
| First 180 s | 6 / 26 | 3.33 |
| First 300 s | 13 / 26 | 7.67 |
| After 120 s through 240 s | 1 / 26 | 4.50 |
| First 120 s, no UTC band | 10 / 43 | 61/21 (2.905 to three decimals) |
| First 120 s, three-hour UTC bands | 5 / 17 | 1.50 |

The first five rows use the original matched sets. The last two rematch while retaining the 24-hour distance limit. All rows use the original anchor and control coverage screen. The nominal surplus survives changing the UTC band, with different opportunities eligible, but there is no surplus in the first minute or from two to four minutes. The sparse controls make the baseline sensitive to a few sets. These checks leave the frozen verdict in place.

Run `python -I experiments/phase-matched-departures/followup.py` offline to verify the control counts, dates and exact expectations. Expect `FOLLOW-UP CHECK PASS`.

## Replay

Use Python 3.11+ and Git from the repository root, with the base commit and its [T-2405 manifest](../up-together/dives.csv) in the local object store. No downloads or auxiliary packages. The [plan](plan.md#inputs-and-reuse) pins the 2,106-row derived table of Irvine, Mate, Palacios and Follett (2019), [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0. No original rows or timestamps are added here.

```sh
python -I experiments/phase-matched-departures/score.py
python -I experiments/phase-matched-departures/check.py
```

Expect `CHECK PASS (29 complete variant rosters and summaries)`, `close: matched=26 observed=6 expected=5/3 tight_matched=8` and `VERDICT: material excess not established`. The second implementation directly scans intervals and independently recounts all matched cases, exclusions, outcomes and summaries with exact fractions. Both implementations are by the contributing agent. Synthetic checks cover exact return and departure boundaries, the separation of five minutes, the horizon of 120 seconds, the UTC band boundary and changing future outcome times while matching keys stay fixed in the example.

Use `python -I experiments/phase-matched-departures/score.py --cases` for all opportunities and misses. Each line gives the panel, variant, B tag and within-tag gap ordinal, then A tag, A ordinal, observed outcome and a list of control tuples. Each control tuple is B's gap ordinal, A's gap ordinal, B's outcome, A's crossover and the close A-age flag. An empty control list marks an unsupported case. Ordinals are one-based ending-row positions in each tag's time-ordered source list.
