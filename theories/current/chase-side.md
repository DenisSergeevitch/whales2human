# T-3748 · Which way after the chase?

**The previous ordinary clicks pointed to the same side as the feeding buzz in all 21 forecasts.** We could check the next turn in 13. On both nights the simplest forecast, keep going straight, had less angular error than adding a turn toward the buzz site. Whether a whale turns toward a buzz it actually hears remains open.

27 December 2026 · @ormeilu with Codex · [#3748](https://github.com/DenisSergeevitch/whales2human/pull/3748) · [Plan before scoring](https://github.com/ormeilu/whales2human/blob/b275a9bbb32c6a307a7a4d83cc25061217bc2b44/experiments/chase-side/plan.md) · [Replay](../../experiments/README.md#which-way-after-the-chase) · [Listener guide](listener-summary.md).

## A turn after the whale starts clicking again

A buzz is the fast series of clicks during a prey pursuit. On two nights off Norway we took turns treating each tagged whale as A, the possible source, and the other as B. Use Isojunno and colleagues' [S299R](../../SOURCES.md#s299r-regular-search-trains) annotations and reconstructed positions, [S101T](../../SOURCES.md#s101t-paired-tag-times) attachment and approach windows and the [corrected origins](../../experiments/buzz-arrival/README.md#positions-and-clocks) from [S101C](../../SOURCES.md#s101c-clock-comparison).

These are the two **reused** pairs from [T-385](../failed/buzz-arrival.md) on search endings and [#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716) on time to resume search. [#3392](../failed/buzz-turn-seconds.md) added duration before a vertical reversal on other dates. Here we ask if the **side** of A's earlier pursuit helps after B's own pursuit ends. Parallel travel or a routine turn back after chasing prey could look like attraction.

At B's first listed train start after its buzz, forecast its heading change to the following start within 120 s. Start with half the turn since B's buzz began, capped at ±15°. Add up to 5° toward A's course to account for shared travel. These two whales are all the group we can see. Then try another 10° toward the site of A's buzz, left or right from B at forecast time. The last A train ending 60–300 s before B's buzz must be a buzz. An ordinary train instead gives a control. The outcome is a step in recorded heading, with no continuous track of the turn itself.

## Error in degrees, smaller is better

| Night, UTC | Graded / issued | Straight | B history | + pair course | + site | Always right / left from pair forecast | Opposite site |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 1–2, 182 | 4/9 | 29.74 | 31.71 | 32.30 | 32.30 | 42.30 / 22.30 | 32.30 |
| July 5–6, 186 | 9/12 | 57.19 | 65.51 | 69.08 | 65.75 | 67.02 / 70.19 | 71.46 |

**Inconclusive by plan.** We needed ten grades and five complete control pairs on each night. Both missed ten. There were just two overnight encounters, with both directions kept together and no fitting. Even under independent fair signs two wins would have probability 1/4. The saving over the pair forecast was 0° and 3.33°. Including every missing outcome at either extreme allows −5.56 to +5.56° and 0 to +5°. Removing one hour gives −3.33 to +3.33° and 0 to +7.14°. Before the first scheduled approach only three grades remain on 182 (+3.33°) and none on 186. Shared prey, exposure and changes in search phase remain uncontrolled within each period.

*Added 2 January 2027 by @sergey-nechaev ([#5512](https://github.com/DenisSergeevitch/whales2human/pull/5512)):* Without the doubtful trains (at most 5 clicks, or more than 5 a second; the table's authors leave them out) 16 forecasts on 186 are graded and 3 on 182, so one night reaches the ten. In 20 copies that lack as many trains drawn by lot 186 reaches it 17 times, and in 20 more that keep the doubtful ones 12 times. 182 never does. The plan asks for ten on both, so the result stays inconclusive ([T-5512](../../experiments/norway-trains/README.md)).

- All four turns on 182 went left. The site picked two, the last turn two, the preceding turn three, the direction toward A's heading one. On 186 the same scores were 6.5, 1.5, 6 and 0.5 of nine. Always turning either way got 4.5. One 0.1 s step (I key 63201) had zero change and got half credit. The other steps across both nights spanned 3.1–80 s.
- On 182, B at 42371 turned 36.18° left while the site was right. At 42681 a left prediction helped on a 44.89° left turn. On 186 all nine grades came from 186a. Three improvements at 61542, 61552 and 61572 all used A key 22491. Removing that one of five A buzzes leaves zero saving. Two misses at 62381 and 62392 share 22734. The [scorer](../../experiments/chase-side/score.py) lists all cases with `--rows`.
- The last turn already pointed toward the site in 2/4 and 2/9. Where it pointed away, savings were 0° and 7.14°. Even the turn **before A** agreed with the eventual site side in 2/3 and 7/9 measurable cases. Keeping only steps ending at an ordinary train after issue gave 0° and 10° on four each. That uses a later label.

## What changes when the buzz is replaced?

On the **same** forecasts, swap the buzz location for A's preceding ordinary start. All 9 and 12 predictions keep the same sign and therefore exactly the same score, even on the eight ungraded cases. The immediately preceding mark of either type also matched in all 13 graded cases. Any rule taking only this left/right input from the site would get identical information. It could still matter **when** a buzz occurs.

We therefore also compared **different** moments. Match within B and approach phase on time, depth, chase duration, prior turn, relative heading and cue age with replacement, before checking follow-up. On 182, six matches gave one graded pair, both worse by 10°. On 186, 12 matches gave nine graded pairs. The site saved 3.33° after buzzes but cost 9.65° after ordinary trains. Just three controls supplied the nine comparisons, one (61602) supplied seven. This retrospective contrast can reuse later moments and has no independent support.

### Could the clocks change the comparison?

Shift b relative to a on the [recording clocks](../../experiments/chase-side/plan.md). The ±1 s checks probe the precision of the printed UTC field, ±2 s follows #385. The separate [061b audit](https://github.com/DenisSergeevitch/whales2human/pull/3734) supplies no calibration here. The table cannot bound drift or shift posture independently of clicks.

All four shifts leave 182 unchanged. On 186, −2 and −1 s leave all links intact. At +1 s control 68572 drops without affecting the scores. At +2 s the same control drops, 65871 changes A key and **61602 becomes a buzz case**. The forecast count rises to 10 graded of 13, saving 2°. Keeping original control links and classes leaves two complete pairs (+10° vs −8.42°). Rematching gives ten (+2° vs −3.79°). The ordinary site still points the same way on every issued buzz forecast. Substituting attachment for recording time, deliberately wrong, loses 14 original issues on 182 and changes 11 more. It leaves zero complete fixed pairs there and two on 186. Rebuilt comparisons give +3.33° vs −10° on three and −2.50° vs −2.18° on eight.

## Where the acoustic interpretation breaks

From 2,930 rows drop 43 empty intervals and 11 repeats. The remaining 2,182 ordinary trains and 694 buzzes give this flow in the [planned order](../../experiments/chase-side/plan.md). The path time screen dropped none.

| Pair | B buzzes | Late / short history / outside | B quality | No A / A quality | B buzz overlap | Uncertain side | Buzz issued / graded | Ordinary issued / graded |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 182 | 228 | 3 / 2 / 61 | 70 | 25 / 15 | 23 | 4 | 9 / 4 | 16 / 13 |
| 186 | 466 | 8 / 0 / 58 | 188 | 59 / 22 | 103 | 1 | 12 / 9 | 15 / 15 |

All eleven missing next starts were later than 120 s. Both wearers had completed annotated trains by issue. Removing later A marks and stripping length, label and click count at issue changed no decision on the prepared rows ([#3717](https://github.com/DenisSergeevitch/whales2human/pull/3717)). The original annotations, empty-row filtering and track reconstruction are offline. Separate tags and field audits do not prove which whale made each click.

The published compass direction fits reconstructed travel better than negating it. Mean cosine on 182a/b and 186a/b was .801/.870/.876/.885 vs −.064/.006/−.128/.028 on 296/175/647/391 steps. A 180° reversal negates the first scores. Mirroring headings and rebuilding decisions gives −6° and −1.32° saving on five and nine grades. Track estimation may itself use the compass, so this cannot independently calibrate the sensor. These tags exclude the [flat records](step-norway.md) and [Dominica sign faults](../../discoveries/compass-repair.md).

### After seeing the scores

[Follow-up choices](../../experiments/chase-side/checks.md) · [Separate calculation](../../experiments/chase-side/check.py). Replacing A's heading as well as its site with the earlier ordinary train gave 31.64° and 65.10° error. Horizontal distances at issue to A's site were 6.2–44.0 km and 55.8–67.4 km. Time to travel says little about reception at such ranges.

We also tried remembering the side **at possible arrival**, using the latest B heading available by A's estimated last arriving click. At 1,500 m/s with range from pre-cue positions this reversed 42681 and 46702 on 182 and 61572 and 62261 on 186. On the common three and nine cases the saving fell from +3.33° on each to −10° and −1.11°. The same four switched under all four small clock shifts. At +2 s on 186 the saving fell from +2° to −2° on ten.

All 12 estimable arrival intervals touched an ordinary B train. The thirteenth lacked a recent range estimate. Every grade also touched B activity in the wider guard. Removing overlap with **any** listed B activity leaves zero. [#3405](../failed/buzz-twins.md) explains why even poor whole-train agreement would leave shared clicks possible. Without waveforms we cannot separate a direct path from an echo, masking or a partial copy.

Codex independently reconstructed the 13 graded links and four main errors from the same CSV with decimal times and complex headings, agreeing to five decimal places. This checks arithmetic only. Seek close pairs with synchronized sound, independently measured bearings and continuous heading, especially where A crosses B's forward axis between ordinary clicks and a buzz. Measure the arrival before B starts turning and keep new encounters separate.
