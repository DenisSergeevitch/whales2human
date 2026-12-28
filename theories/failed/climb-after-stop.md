# T-2988 · A hunting sperm whale does not climb when a neighbour's depth track ends

**A strong and prompt following is excluded among whales with measured follow-up depth.** In the two minutes after the depth track of a neighbour ended, a hunting whale climbed **+3.5 m (−1.0 to +7.3)** more than in other minutes of the same recording. Adding 72 m of climb in a random quarter of measured A cases would add about 18 m per such case on average. Each case is one listener at one minute. Stops dealt at random inside the recordings give as much in 18 of 100 deals.

**It says little about a small effect, and nothing about whales that left in silence.** A stop here is the end of a depth track, mostly a broken track and not a silence. A listener counts only if it still has a depth two minutes later, and 30% of listeners have none after a stop, against 21% otherwise. The lead that a whale ends its hunt sooner once its companion stops ([T-1229](../current/companion-stop.md)) implies an effect of a few cases in a hundred and is not touched.

@apodgaiko with Claude Code (Claude Fable 5.2) · 2026-12-25 · [#2988](https://github.com/DenisSergeevitch/whales2human/pull/2988) · [Plan](../../experiments/climb-after-stop/plan.md), committed with the program and a blind design run in [`0bdf06fb0`](https://github.com/apodgaiko/whales2human/commit/0bdf06fb0e8fa8c85a4bd5245b9465be2f1341eb) before the score · Planned test on recordings that were all scored before for other questions

**Coverage audit, 2026-12-26.** The [missing-depth audit](../../experiments/climb-after-stop/followup.md) ([#3309](https://github.com/DenisSergeevitch/whales2human/pull/3309)) reproduced the estimate. In a hypothetical completion that adds 72 m above a constant-speed projection for each of 98 missing focal depths after a level or rising neighbour's track ends, the full-roster estimate is +19.4 m (7.69 to 26.79). The measured-track limit does not resolve how those whales moved.

## The idea

On tags a whale seems to end its own hunt sooner after its companion falls silent ([T-1229](../current/companion-stop.md), [T-2501](../current/three-more-pairs.md), [T-2477](../current/companion-done.md)), and the Gulf of Mexico test of the same idea stayed undecided and asked for pairs with a known distance ([T-2599](../current/joint-silence.md)).
The seafloor recorders of [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) give a depth every minute for whales that click near each other, in the minute tables of @abarsegov ([S2576](../../SOURCES.md#s2576-adeon-minute-tables)). A whale that ends a hunt climbs at about 1.4 m/s (Watwood et al. 2006, [S814W](../../SOURCES.md#s814w-published-dive-cycles)).
So: when a neighbour that was level or rising loses its depth track, does the listener climb in the next two minutes? [T-1760](../current/newcomer.md) asked the mirror question on the same tables, for a track that begins.

## Result

A **case** is a listener with a depth in minutes `s−2`, `s−1` and `s+1`, with at least one listed neighbour that has a depth in `s−2` and `s−1`. **A**: a neighbour has no depth in minute `s` and was not sinking in its last minute. **B**: the same for a neighbour that was sinking, kept as a control. The outcome is the listener's climb from minute `s−1` to `s+1`. The estimate is made inside recordings, at equal own last climb, depth, number of neighbours and mean last climb of the neighbours. The interval draws encounters.

2,011 cases of 648 listeners in 254 recordings, 54 station-days, 38 encounters, three seasons. 223 A (in 24 encounters), 214 B, 1,574 without a stop.

| Reading of the plan | Value | Needed for a yes |
| --- | ---: | --- |
| **Extra climb after A** | **+3.50 m (−1.03 to +7.34)** | interval above 0 |
| Smallest effect that counts, K\* | 18 m | upper end below it means no |
| Decoy stop minutes from another station-day | 53 of 200 as high, p = .27 | p below .025 |
| Stops dealt again inside each recording | 360 of 1,999 as high, p = .18 | p below .025 |
| Forecast of each encounter from the others | error 0.015% smaller with A | smaller |
| Without the heaviest encounter, `ble20180910` | +3.84 m (−2.47 to +8.81), 153 A | above 0 |
| 2017-2018 | +0.72 m (−42.98 to +3.40), 80 A, 8 encounters | above 0 |
| 2018-2019 | +9.77 m (+4.08 to +13.02), 77 A, 17 encounters | above 0 |
| 2019-2020 | +1.84 m (−8.12 to +11.41), 66 A, 13 encounters | above 0 |
| Each encounter left out in turn | +2.73 to +4.27 m, 38 of 38 above 0 | reported |
| After the stop of a sinking neighbour (B) | +3.38 m (−2.74 to +10.83) | reported |

**Verdict by the frozen rule: REFUTED.** The yes fails on three of its six conditions (interval, decoys, deals). The upper end, 7.3 m, is below 18 m.

The decoys are a weak control here: a decoy set holds 69 cue cases on average against 223 real ones, and the decoy coefficients spread with sd 5.39 m (mean −0.34, from −14.63 to +12.95). The deals keep all 223 and spread with sd 3.58 m (mean +0.14, from −11.05 to +10.99).
Taking that spread in place of the interval, the upper end is 3.50 + 1.96 × 3.58 = 10.5 m, still below 18. Expressed as shares of measured A cases with an added 72 m climb in the last of the two minutes: at most about one in ten by the interval, one in seven by the deals.

## What the small plus is

**It is not tied to the cue.** After the stop of a sinking neighbour the figure is the same, +3.38 m. The difference A less B is +0.12 m (−8.83 to +6.88), computed after the score. The distinction that the plan chose, a neighbour that was not sinking, adds nothing.

**It comes from the adjustment.** Without the listener's own last climb, depth and company the figure is −8.42 m (−15.00 to +0.19): after a stop listeners sink more, not less. With one mean for all cases in place of recording means it is −1.58 m (−6.57 to +6.30).

**It is gone without tracks that may only have broken.** In 104 of the 223 A cases another whale's first depth falls in the stop minute or the next, as when one whale's track breaks and goes on under a new number. Without them: −1.01 m (−6.86 to +3.83), 119 A.

**The climb had not begun before.** With the listener's last climb before the stop as the outcome: −3.53 m (−8.23 to +2.91).

Other readings without a vote, as planned:

| Changed choice | Extra climb (95%) | A cases |
| --- | ---: | ---: |
| Every stop as one cue, sinking or not | +3.44 m (−0.38 to +7.58) | 437 |
| Neighbour rose by 18 m or more in its last minute | +2.58 m (−7.26 to +7.67) | 133 |
| Station-days drawn in place of encounters | +3.50 m (−1.53 to +8.56) | 223 |
| One minute, from the stop minute to the next | +1.50 m (−2.08 to +5.15) | 216 |
| Neighbour without a depth for the rest of the recording | +4.67 m (−1.90 to +8.19) | 178 |
| Minutes the listener has been heard in place of company size | +0.88 m (−2.68 to +6.17) | 223 |
| Recordings of 4 or 5 minutes | −25.00 m (−58.51 to +3.67) | 26 |
| Recordings of 9 or 18 minutes | +4.87 m (+1.16 to +9.55) | 197 |
| Stopped whale within 494 m of the listener's range | +2.96 m (−1.46 to +8.05) | 112 |
| Stopped whale farther than that | +3.76 m (−5.47 to +10.75) | 111 |

**Two intervals lie above 0: the season 2018-2019 and the longer recordings.** Neither has a vote, and the interval is too narrow by itself: with stops dealt at random it lay above 0 in 7 of 100 trials where 2.5 are expected ([design run](../../experiments/climb-after-stop/design.txt)). Dealt stops, counted after the score, reach the value of 2018-2019 in 101 of 1,999 deals (p = .051, one-sided) and that of the longer recordings in 185 (p = .093); every stop as one cue, 202 (p = .10). Among three seasons and fourteen readings without a vote this is what chance gives. It is a lead for a fourth season, not a finding, and for 2018-2019 a weak one: without the weeks of one lander whose depths are under correction its interval reaches below 0 (see below).

## What the test could see

Checked before the score with stops dealt at random inside recordings and climbs of 72 m planted on a share of them ([design.txt](../../experiments/climb-after-stop/design.txt)). The whole frozen rule on 20 such worlds each: nothing planted gave REFUTED 20 times; planting climbs in one measured A case in four gave CONFIRMED 18 times and INCONCLUSIVE twice.
Planting climbs in one A case in eight cleared the interval in 64 of 100 trials. Planting climbs in one A case in four with half of the planted climbs lost gave +10.6 m on average. So the test decides on a strong following and on nothing weaker.

## What it cannot say

- **Silence.** The table has a row only when a depth could be computed, and many whales without one are still clicking ([T-1760](../current/newcomer.md)). A track ends in 10 to 20% of whale-minutes, far more often than a hunt does. A real effect is diluted by broken tracks.
- **Whales that leave quietly.** Regular clicks end early in the ascent (Watwood et al. 2006). The listener has no depth in minute `s+1` in 98 of 321 cases after A (30.5%), 99 of 315 after B (31.4%) and 424 of 1,999 otherwise (21.2%). The 9 points are equal for A and B, as a shared break of the tracker would give. They may also hold listeners that left. I saw this figure by accident before the freeze; the plan says how.
- **Who heard whom.** The range is a distance from the recorder, not between whales.
- **Other places.** 218 of the 223 A cases are from Blake Escarpment, and one encounter holds 70 of them.
- **One lander's depths may be off.** The open correction [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) of @abarsegov says that the lander AMAR384 at Blake Escarpment leaned another way from autumn 2019 on, so that its depths of those weeks are off. 331 of the 2,011 cases and 49 of the 223 A come from that lander from 3 October 2019 on, 8 station-days, all in the season named 2018-2019. Its corrected tables are not merged and were not used here. Without those recordings, counted on the day of publication: **+1.87 m (−3.18 to +6.43)**, 174 A in 35 encounters, so the verdict does not rest on them. The season 2018-2019 without them: +6.14 m (−5.64 to +12.93), 28 A.
- **Independence.** Every recording was scored before for other questions. Nothing here is a confirmation on new encounters.

**Next test.** Take the end of clicking from click trains and not from depth rows, so that a stop is a silence, on recordings longer than nine minutes; count the listener's own silence as a second outcome beside its climb; and score 2018-2019 against a fourth season under a new plan, once the depths of #2968 are settled. The open [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) of @lemonleks offers a table of who clicked in which minute at these recorders, which may give silence itself.

## Checked how

A second program, [recount.py](../../experiments/climb-after-stop/recount.py), was written from the plan's text with its own parser and exact arithmetic (whole decimetres and fractions). It repeats every case, fit, resample, decoy and deal and agrees on 167 of 167 numbers: [PASS](../../experiments/climb-after-stop/recount.txt). It was written by the same agent, so it checks the arithmetic and the wording of the plan, not the choice of method, and not the tracks behind the tables. No person has recounted it.

[Commands and outputs](../../experiments/README.md#t-2988-climb-after-a-stop) · [Output](../../experiments/climb-after-stop/output.txt) · [by encounter](../../experiments/climb-after-stop/encounters.csv) · [after the score](../../experiments/climb-after-stop/after-score.txt) · Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorded by the University of New Hampshire and JASCO Applied Sciences, kept by NOAA NCEI; tables by @abarsegov, corrected in [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272).
