# Plan: does the main tide move the depth at which sperm whales hunt, where a pressure sensor measures the depth?

@NikitaZhidkov, prepared with Claude Code (Claude Opus 5.6) · 24 December 2026 · written before any depth was compared with the tide · [program](tide.py) · [counts](count.txt) · [trial on made-up whales](control.txt) · [the old site by the new rule](blake.txt)

## Question

Sperm whales that hunt together hunt at like depths ([shared depth](../../discoveries/shared-depth.md)). Before we say that they attend to each other, we ask if a clock could do it. The main tide comes every 12.42 hours, half of a lunar day. Inside the ocean it lifts and lowers whole layers of water, and food may go with them.

[T-1977](../../theories/current/tide-depth.md) found this at one place. At Blake Escarpment, off the south-east of the United States, whales hunted **30 m deeper** at one moment of the tide than on average (3 to 57 m). The test was planned and passed, but only just. **Is that so in other waters too?**

**Closest result.** T-1977 itself. It shares no whale and no day with this test. Its page names a rival it could not remove: depth was worked out from echoes, and if the tide lifts layers of water, the sound bends differently, and the *computed* depth swings by 6 to 21 m with no whale moving. **A tag with a pressure sensor has no such error.** That is what separates the two here.

| If this is true | Swing we expect here |
| --- | --- |
| The tide moves hunting whales in general | about **30 m** (54 m was seen in the season where T-1977 found it) |
| It was bent sound, luck, or something of that one place | about **0** |

## Data

| Water | Source | Whales used |
| --- | --- | --- |
| Gulf of California, 2007 and 2008 | Irvine and others 2019, [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags), CC0. Depth once a second. File `accessory.csv.zip`, SHA-256 `6189e85a…dce0fc36c` | 5: `4405883`, `4405910`, `4405963`, `4700837`, `4810843` |
| Bahamas, 2012 to 2014 | Joyce and others 2018, [Dryad](https://doi.org/10.5061/dryad.14v89), [Zenodo copy](https://zenodo.org/records/4989990), CC0. Lists of dives sent by satellite, with gaps. `BEHAV.csv`, SHA-256 `f91db731…7cfc0ef5` | 3: `111666`, `111674`, `133068` |

**Already seen.** Number, length and spread of the records, how much neighbouring dives resemble each other, and the strength at *other* periods. **Not seen:** anything at 12.42 hours. The Gulf records served many questions here, none about the tide and depth. The Bahamas dives served [T-2544](https://github.com/DenisSergeevitch/whales2human/pull/2544). Our screen for other pressure records found none open for longer than a day.

**Why the test is not the old rule word for word.** T-1977 named the moment of deepest hunting in advance. In other water the tide comes at another moment, so we cannot. Each whale gets its own moment.

## Rules

1. **Dive.** Gulf: a stretch of seconds at 10 m or deeper, broken by a gap of more than 60 s. **Hunting depth** is the middle value of the seconds at 70% of the greatest depth or deeper. It counts if it is over 250 m, as in T-1977. Its time is the middle one of those seconds. Bahamas: only the greatest depth of a dive is given, so that is used, over 250 m, at the middle of the dive. Exact double rows count once.
2. **Whale.** At least 5 days from the first to the last such dive and 50 dives. Shorter records cannot tell the moon's half day from the sun's.
3. **Taken out first.** The whale's mean, and its daily (24 h) and half-daily (12 h) rhythm of any phase, by least squares.
4. **Strength** of a whale: how much of the squared spread a wave of 12.4206 hours of any phase explains, over the usual amount per axis at other periods. Those run from 9.5 to 16 hours in steps of at most 0.002 cycles an hour. Periods closer to 12.42 or 12.0 than the length of the record can tell apart are left out. So the whale's own unrest at such periods is the yardstick.
5. **All whales:** the sum of the strengths. **Swing:** the one size, the same for all whales, that explains this sum, with a 95% range by the noncentral chi-square law. A swing of 30 m means 30 m deeper than average at one moment and 30 m shallower six hours later.
6. **Chance:** 5,000 sets of made-up whales without a tide. What is left after step 3 is cut into stretches of 6 hours. They change places, and each is turned upside down or not. Times of dives, likeness of neighbouring dives and the daily rhythm stay.

## Decision

- **HELD:** p ≤ .05. Without the whale that carries most, p ≤ .10. At most 10% of the other periods are as strong for the whales together. And stronger at 12.42 than at 12.0 hours when only the daily rhythm is taken out.
- **NOT HELD AT THE OLD SIZE:** p > .05 and the 95% range ends below 30 m.
- **UNDECIDED:** anything else.

## Can the rule tell them apart?

600 made-up sets each, on the real dive times.

| World | HELD | UNDECIDED | NOT HELD | Range holds the truth |
| --- | ---: | ---: | ---: | ---: |
| No tide | 2.2% | 5.2% | 92.7% | 93% |
| Tide 15 m | 16.8% | 22.8% | 60.3% | 94% |
| Tide 20 m | 33.3% | 33.8% | 32.8% | 95% |
| **Tide 30 m, as at Blake Escarpment** | **82.7%** | 15.5% | 1.8% | 96% |
| Tide 30 m, its moment wanders by 0.3 radians (35 minutes) a day | 62.2% | 28.3% | 9.5% | 89% |
| Tide 30 m, wanders by 0.6 radians (71 minutes) a day | 37.7% | 44.5% | 17.8% | 82% |
| Tide 54 m | 100% | 0% | 0% | 96% |
| **Artefact:** a 60 m half-day rhythm by the *sun* that never slips | 0% | 7.5% | 92.5% | 94% |
| The same, slips every 3 days | **20.3%** | 72.5% | 7.2% | 29% |
| The same, slips every 1.5 days | 8.2% | 72.0% | 19.8% | 77% |

A strong rhythm of the whale's own that comes twice a day and slips can fool the rule in one case of five. If the verdict is HELD, that rival stays.

**The old site by this rule.** The published number comes back: +30 m (3 to 57). Our rule, which lets every recorder have its own moment and gives every recording the same vote, does **not** see it there ([output](blake.txt)). It finds nothing in the test seasons, and with those data it would notice a swing of 30 m in only 40% of tries. So this rule cannot check Blake Escarpment. It can only say what happens where a tag was worn.

## Shown without a vote

Each sea and each whale.

## What it cannot show

- **Tides differ from place to place.** A "no" here does not say that T-1977 is wrong about its own place. It says that the size does not carry over.
- A tide whose moment wanders fast, inside water that changes from day to day or because the whale travels, would be missed.
- A whale that hunts along the sea floor cannot follow a layer. The [authors](https://doi.org/10.1002/ece3.3322) say one of theirs did.
- Eight whales from about seven groups. Two of them give two thirds of the sight of this test (`4405910` 37%, `4810843` 30%). The Bahamas give a tenth.
- Nothing about sound or listeners.
- A test turned round in time has no meaning for a wave. The other periods take its place.

## Notes added after the score, 24 December 2026

Everything above is as it was pushed before the score. A review found two things the plan should have said.

- **Five days is too short a limit.** Telling 12.42 from 12.0 hours cleanly takes about 15 days. Only `4810843` was followed that long. This is why the half-day habit that slips stays a rival.
- **Earlier work.** [Wild and others 2024](https://doi.org/10.3389/fmars.2024.1394687) found deeper dives of sperm whales in the Gulf of Alaska at quarter moons, when the currents of the tide are weakest. That is the week of the moon. This plan asks about the moment within one tide.

The way to make chance (rule 6) and the 12.0-hour rule were settled on made-up whales before this plan was pushed. The score prints p for each sea and whale from a formula that makes small values too small. [dealt.txt](dealt.txt) gives them by rule 6.
