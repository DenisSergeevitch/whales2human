# Joint pulse measurements lose more sources with a far exit

T-1857 · [#5878](https://github.com/DenisSergeevitch/whales2human/pull/5878) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory simulation audit

**Even giving every missing source to the near-exit group, 91/209 near versus 29/115 far sources were recovered.** The smallest possible difference is 18.32 percentage points. Having *two readings at all* accounts for most of it. Requiring them to agree within 0.30 ms loses only one further source.

[First plan](https://github.com/weals-theater/whales2human/blob/e2b87fab8ffdcfd06f479bc66e9b9ab434439983/experiments/exit-selection/plan.md) · [Results for every exclusion](../../experiments/exit-selection/result.txt) · [Code](../../experiments/exit-selection/analysis.py)

## What the denominators change

In [@yesetsissenov’s simulation](../../experiments/adeon-spacing/README.md#the-planted-whales) the gap between pulses varies more with angle for a far exit. All nine large errors against the simulated on-axis gap occurred among 29 far-exit trains in the 124 accepted multi-pulse trains. [#2231](id-plantedrisk.md) studied errors after selection. [#5871](https://github.com/DenisSergeevitch/whales2human/pull/5871) checked field measurement coverage. Here the unit is the original planted source, including all those without a row.

The [generator](../../experiments/adeon_spacing_planted.py) creates three sources per host. For each seed and index it marks every fourth combination by the sum modulo four as a single pulse plus reflections. The other 324 sources have multiple pulses. A source gets one vote if any of its rows qualifies. In the joint columns both readings must be on the same row.

| Published setting | Sources with a row | First reading | Second reading | Both readings | Within 0.30 ms |
|---|---:|---:|---:|---:|---:|
| Near exit | 122 | 98 | 95 | 91 | 91 |
| Far exit | 115 | 45 | 45 | 30 | 29 |
| Single pulse, 108 planted | 82 | 3 | 6 | 1 | 1 |

The 124 accepted multi-pulse trains represent 120 sources. Of 324 originally planted, 87 have no row and 117 have rows but no accepted gap. The missing 87 have unknown exit settings in the export. This loss could happen in detection, tracking, matching or measurement. Reassigning all missing labels from near to far moves the recovery advantage from 18.32 to 60.23 points. Far exits account for 35.49–62.35% of all planted multi-pulse sources versus just 24.17% of recovered ones. These bounds use only published labels and counts. They need no assumptions about recording duration, random number replay or why sources went missing.

## Could the mix of hosts explain it?

Keep the far count and number of recoveries in each host, then place its far labels uniformly among its multi-pulse sources. Adding another far label in a host can only increase or preserve its recovered far count if we take labels in the same shuffled order. Thus making every missing label near gives the largest lower-tail probability for the observed 29. This is a reference under exchangeability within host, conditional on the published simulation design.

Under the most favorable assignment for that explanation the expected recovered far count is 36.83 and the probability of 29 or fewer is 0.00588. Under the other extreme they are 57.67 and 4.29 × 10⁻¹⁶. Polynomial multiplication and independent enumeration of recovered subsets within hosts give identical exact fractions.

- Across 51 date omissions the smallest near advantage is 16.87 points (drop 3 October 2019) and the largest tail is 0.0161 (drop 31 October 2019). Both meet the planned limits of 10 points and 0.05.
- The lower advantages are 10.49 points on quiet hosts and 26.68 on busy ones. Both are positive, as required. On quiet hosts alone the upper probability is 0.105.
- Removing the whole 28 October to 4 November 2019 encounter leaves at least 19.00 points but allows a tail of 0.0559. Removing BLE3 allows 0.127. SAV3 alone had no recoveries and no near sources, leaving that comparison undefined.

## Scope and replay

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by UNH and JASCO via NOAA NCEI, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) selection by Martin and Miksis-Olds. All 144 reused development hosts in [the manifest](../../experiments/adeon-spacing/planted-hosts.csv), 26 November 2018 through 1 December 2020. We used [exported measurements](../../experiments/adeon-spacing/planted.csv) without rereading sound. The generator controls the pulse shapes and mixture. Its recovery probabilities do not estimate how common any geometry, spacing or error is in real animals. A stronger check would hold a synthetic source and host fixed while varying only the exit, logging every detection and pairing loss.

From the repository root run `python3 -IB experiments/exit-selection/analysis.py` with Python 3.11+ and the standard library.
