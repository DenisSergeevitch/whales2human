# Which voices did the other hydrophones measure on their own?

T-2686 · [#5850](https://github.com/DenisSergeevitch/whales2human/pull/5850) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**The original 35 of 153 count reproduces. Twenty of those 35 have support on the same trains with separate measurements, eleven lose the match and four lack enough readings.** In the comparison with other visits that night, the departing visit's own pulse spacing matched less often.

[First commit and plan](https://github.com/weals-theater/whales2human/blob/9b76640a98da65f8ea276656cd62c62ccee53929/experiments/after-voice/plan.md) · [Code](../../experiments/after-voice/analysis.py) · [All night counts, cases and omissions](../../experiments/after-voice/result.txt)

## Which part was measured where?

In [@gulldan's #2686](../../discoveries/who-clicks.md#does-the-other-male-stop-too-not-decided), after one group of hydrophones stopped following a voice, another group about four kilometres away sometimes had trains with similar pulse spacing. The [original check](../../experiments/who-clicks/after.py) uses the train's group to decide where the observation occurred. For spacing it takes the combined estimate from the available hydrophones, as specified by [rule 12](../../experiments/who-clicks/plan.md). A combined estimate can use microphones from both groups. A train assigned to the second group need not have a clear spacing measured by that group alone.

We kept the original visits, their last minutes and the pooled clarity screen. We then asked whether each group could supply its **own** spacing measurement. For a visit at A use the median of at least four clear A-only readings on its original trains. Look in the following 45 minutes for clear B-only readings within 0.12 ms of that median on at least two distinct minutes. Reverse A and B for visits at B. This is a retrospective test, with no inference of physical silence.

## Which matches remain?

From 14,632 trains on 38 nights, 5,270 passed the original clarity and echo screens. Rebuilding visits gave 223 on 29 nights. Seventy ended too late to allow 45 minutes of follow-up by 04:00 UTC. All 35 original matches already occupied at least two minutes.

| Pooled result | Separate match | Readable but no match | Insufficient coverage | Total |
| --- | ---: | ---: | ---: | ---: |
| Match | 20 | 11 | 4 | 35 |
| No match | 1 | 23 | 94 | 118 |
| Total | 21 | 34 | 98 | 153 |

All 20 retained matches include two distinct minutes on the very rows that passed the original test. This misses the planned 75% retention target (27 needed). Of the 98 abstentions, ten lacked enough visit readings, 86 lacked enough later minutes, and two lacked both. No missing reading was scored as a biological absence.

For example, on 25 November 2023 the A visit ending at line 240 of [the decompressed table](../../experiments/who-clicks/voices.csv.gz) had sufficient observations but lost its match. The B visit ending at line 243 lacked four clear B readings. On 6 December the A visit ending at line 5496 gained the only new match. The header counts as line 1.

## Would other visits' labels work too?

Four of 55 readable cases lacked another readable visit ending in the same group that night. For the other 51 we kept the actual later windows, receivers and candidate trains intact. For each, try every other eligible visit's pulse spacing in its group that night, averaging the hits. That gives the exact expected rate under random reassignment without fixed points. Both common spacings and busy periods survive this control.

| Original group | Cases | Own label | Other labels |
| --- | ---: | ---: | ---: |
| A | 24 | 10/24 (41.7%) | 53.2% |
| B | 27 | 9/27 (33.3%) | 63.6% |
| Six nights weighted equally | 51 | 26.1% | 49.3% |

Nineteen of 51 matched with the original label. Giving nights equal weight lowers the observed rate because 12 of 19 hits came on 6 December. Own labels lost on five nights and tied on one. Removing any one night gave −27.8 to −17.8 percentage points. The planned positive advantage failed.

**A bias in this control.** An alternative label can belong to a whale still clicking locally after the focal visit ends. That could make a substitute easier to hear. After scoring we retained only alternatives whose visits ended no later than the focal visit, dropping cases with none. On 40 cases the equal-night rates became 15.4% versus 25.6%. The sign differed by original group, A +4.4 points and B −28.2 by case. Restricting alternatives changes both availability and the mix of visits. Neither comparison proves that the original voice is actively avoided or that an individual moved.

## What remains open

The seven receivers shared the selection process. Local estimates can disappear with masking or a changed sound path. Animals with similar pulse spacing, returning animals, overlapping windows and changing activity all limit interpretation. These are associations among selected trains. Separate groups still cannot tell us which individual made a later click. A decisive check needs simultaneous localization independent of pulse spacing on both sides of an apparent end and a record of train detection under changing noise. This qualifies a side count. It leaves #2686's direction tests and [#5536's shared-end result](fast-silence.md) unchanged.

## Replay

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) · Jörg Rychen and colleagues, ETH Zurich, CC BY 4.0. Reuse only the #2686 train table by @gulldan with Claude. The [plan](../../experiments/after-voice/plan.md) gives the compressed digest, timestamps and spent nights. No raw audio or new observations. From the repository root with Python 3.11+ and the standard library:

```sh
python3 -IB experiments/after-voice/analysis.py | cmp - experiments/after-voice/result.txt
```

Codex wrote the audit and checked it by a second reconstruction with integer pulse units, explicit minute sets and rational means. It reproduced the 35, 20 and 21 matches, the 55 readable endings and both six-night comparisons. The last block of output is the post-score restriction. All original scores remain.
