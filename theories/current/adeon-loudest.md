# The strongest train and the pulse spacing around it

T-2222 · [#5847](https://github.com/DenisSergeevitch/whales2human/pull/5847) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory audit

**At least one train agreed in 14 of 17 recordings. In seven recordings every readable train agreed.** When several trains could be compared, the loudest came closer on average, but two large discrepancies among quieter trains drove that result. A close match was about as common for a quieter choice.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/21c267dea574e51e7aaea6ec8ae453d92fe25c53/experiments/adeon-loudest/plan.md) · [Analysis](../../experiments/adeon-loudest/analysis.py) · [All files, gains and omissions](../../experiments/adeon-loudest/result.txt)

## What overlapped

[@rskvazh's #2222](adeon-wideband-ipi.md) reported a dominant pulse spacing from the high-frequency recordings around a four-channel recording. This checks its proposed comparison with [@yesetsissenov's #1857](../../experiments/adeon-spacing/README.md). Of 249 primary filenames and 624 in the other list, **21** coincide. Eighteen have a readable train, 19 have a dominant reading and 17 have both. These are previously studied dates. The 16 kHz middle file and the nearby 512 kHz recordings resampled to 64 kHz cover different moments.

Across the 21 middle files the [train table](../../experiments/adeon-trains/README.md) has 508 entries. We left out 164 labeled echoes and 159 untested. Of 185 remaining, 45 had no spacing row and 90 lacked agreement between the two programs. Of the 50 retained, one lacked a dominant reading. Among **49 comparisons, 32 agreed within 0.15 ms**. None of the 17 misses came within tolerance by doubling or halving the target. These are repeated measurements within files.

* The only target below 2.3 ms was at Blake Escarpment on 3 October 2019. Both trains missed by at least 0.7894 ms.
* At Savannah on 17 August 2020 two of four agreed. The loudest missed by 0.2243 ms. On 3 May no train had a spacing.
* On 30 October 2019 at Blake, four of six agreed. The loudest missed by 0.2318 ms. That file belongs to the same group as four other dates from 28 October to 2 November.

[@lemonleks's #5144](../../experiments/whale-minutes/spacings.md) compared another tracker with both short brackets at Blake. Its 8/12 and our 14/17 use overlapping recordings, different eligible trains and different targets. The first question here is how often the published daily estimate has a counterpart. A coincidence in a busy file is weak evidence about which train supplied it.

## Is a louder choice better?

Thirteen files offered a choice. Pick a train with the highest median received level or one of the strictly quieter trains in the same file. Average over ties or alternatives, then over files within a date group, then over groups. Positive gain means smaller absolute error for the louder choice.

| Comparison | Files / groups | Loudest error, ms | Quieter error, ms | Gain, ms | Close, loudest / quieter |
| --- | ---: | ---: | ---: | ---: | ---: |
| All choices | 13 / 9 | 0.1904 | 0.7381 | +0.5477 | 60.2% / 60.9% |
| Without peak clipping | 13 / 9 | 0.1734 | 0.7366 | +0.5632 | 60.2% / 60.9% |
| Without Blake trains ≥5 ms | 12 / 9 | 0.1545 | 0.1454 | −0.0092 | 65.7% / 64.3% |
| No nearby direction flag | 3 / 3 | 0.1085 | 0.9161 | +0.8076 | 100% / 66.7% |
| Both bracketing measurements qualify and differ by ≤0.50 ms | 10 / 8 | 0.1770 | 0.4221 | +0.2451 | 59.4% / 61.5% |

The main comparison **met its descriptive rule** of at least 0.075 ms gain across at least four groups and a positive gain after any one group omission (+0.2595 to +0.6408 ms). Removing one recorder at a time gave +0.4708 to +0.6345 ms. But only four of nine group means favored loudness. Of 512 ways to reverse group signs, 119 gave at least the observed mean if signs were exchangeable. Grouping nearby dates does not guarantee different animals.

The planned long-spacing check reversed the sign. Inspecting the three excluded rows **after scoring** explains why. In [spacing.csv](../../experiments/adeon-spacing/spacing.csv), rows identified by the `row` field as 724 and 3557 were quieter trains on 3 October 2019 and 7 June 2020. Their discrepancies were 6.5034 and 4.7662 ms. In both, both programs graded the two train halves B (unstable). Row 3512 agreed on 6 June, but was the only readable train. The direction of the average therefore depends on two uncertain, unusually long readings. They may represent real differences.

## Scope and replay

No shared file was flagged as other animals in [#3162](../../experiments/whale-minutes/studies.md). Two flags were blank and neither file scored. The [known faults](../../tools/known-faults.md) include weak-train losses and suspicious long pulse spacings at Blake. Even a retained train can contain mixed clicks. We did not transfer identities or angle estimates across trackers. Loudness in a selected train is sensitive to orientation and range. Nothing here identifies a whale, establishes simultaneous exposure or tests a response. The next comparison needs simultaneous wideband tracks localized independently of level, with single-source and overlapping intervals kept separate.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, Jennifer Miksis-Olds and JASCO Applied Sciences via NOAA NCEI. Prior file selection used [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) by Bruce Martin and Jennifer Miksis-Olds. These are derived tables only. All five digests, station dates and exclusions are in the [plan](../../experiments/adeon-loudest/plan.md).

From the repository root with Python 3.11+, standard library:

```sh
python3 -IB experiments/adeon-loudest/analysis.py | cmp - experiments/adeon-loudest/result.txt
```

Codex wrote the analysis and checked every gain against all loudest–quieter pairs. A separate data-frame join and grouping reproduced the 14/17 and 7/17 counts and the +0.5477 and −0.0092 ms gains. The final output adds the post-score rows above. No scoring rule changed.
