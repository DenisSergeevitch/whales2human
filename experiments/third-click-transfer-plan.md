# T-88 · Will a late third click travel to four other dates?

@GusevV1987 · [PR #88](https://github.com/DenisSergeevitch/whales2human/pull/88)

The [quarter-step rule](third-click-plan.md) failed on seven Dominica dates. A single day looked good even with misplaced cues. Could that failure be specific to the seven dates or to mixing up the voices? Keep the original decision. Try the same rule on recordings outside the training archive. A slow passage affecting both voices remains the strongest rival.

**Seen before this lock.** All development results, published papers and related PRs (including #3, #19, #22, #38, #42, #62, #69 and #86), file metadata, headers, tag/role counts, recording ranges and file hashes. Neither the new forecasts nor their errors nor the waveform contrasts have been inspected. These are public, previously studied encounters. The transfer is new for this endpoint here.

## Freeze training and target

Use the 509 scorable triples from [S01](../SOURCES.md#s01-dominica-dialogues) at revision `aee9e8f` as the **only** neighbors. Never train on test rows. Use no later S01 dates. Apply [the same eligibility, history, scales, 15-neighbor lookup and tie order](third-click-plan.md) within each test recording. P is B's previous local role, A the other role immediately before B. At B2 forecast B2→B3, conditional on a marked gap of 15–600 ms. Require A3 at least 100 ms before B1 at the recorder. Expect a late A3 to push B3 later, by one quarter of A's deviation from its neighbors. Use absolute error, no clipping, round times and intervals to the nearest microsecond with ties to even.

- **12 April 2016** · [Assayag, Gero, Paradise & Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), [archive](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/tree/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93). Use only `sw103a` in `dswp-2014-2016-retagged-maor-2025.csv` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`). All other tag IDs overlap S01. Use REC, Whale, TsTo and ICIs through nClicks, no inferred names.
- **20 and 23 May 2018** · [S04](../SOURCES.md#s04-may-recordings), [27 launch sheets](README.md#other-recordings). As in #42, omit sw140b/27 and sw143a/8 for uncertain assignments and omit entire sheets lacking complete binary Focal labels. Keep sw140b and sw143a (one tag per day, most rows across the launch sheets). Use sw140a instead of sw140b only in a separate sensitivity calculation. One worksheet per recording. Use all nonempty click times from column five on, difference before rounding. Role 0 can pool multiple callers. Also show May with B restricted to role 1.
- **8 July 2023** · [S05](../SOURCES.md#s05-birth-encounter), Haifa CSV. Recording, SegmentWhale, TfS and 39 ICIs. Strip trailing zero/blank padding only. All 17 recordings form one date. Roles are local to each file.

Keep every start in each retained file. An internal missing or nonpositive gap breaks the usable prefix at that point. Never use a subsequent mark to fill the gap. Abstain if the clock, role or required prefix cannot be resolved. No joining across recordings. No biological identity, perception or causal claims.

## Decision before scoring

1. Score all four dates together, each with equal weight. Under 50 cases total or fewer than four scored dates is inconclusive. Otherwise the quarter rule fails transfer if its saving against history is below 2 ms or if it does not beat repeating B's first gap.
2. A candidate requires positive savings against history after omitting each date in turn and on the [collision-screened subset](third-click-plan.md). It must beat the same one-step rotation on the same rows (at least 20 rotatable rows, grouping by recording and ordered roles). An unsupported or failed guard alone means inconclusive. Show every miss, exclusions, counts by date, and performance without the birth. No refitting for omissions because training is fixed.
3. Diagnostics only. Score the published S01 optimum (4263/145105) with no fitting. Bound the saving over every shared weight in [0,1] on transfer data, both unclipped and clipped to 15–600 ms, using the original knot calculation. These are upper bounds on these examples. Neither can replace the primary test.

## Do the sounds support the labels?

Check May independently of the score. Use the first **two** clicks each of P, A and B, never B3, from the original mono 60 kHz FLACs. Cut 1 ms before to 8 ms after each mark, subtract the mean and normalize to unit length. Compare by peak absolute cross-correlation over ±0.5 ms (zero padding, whole-window norms). Missing, truncated or flat windows abstain. For each pair of calls take the median of the four cross-call similarities. Require each call's own two clicks to correlate at least 0.5 and P–B to exceed both P–A and A–B by at least 0.10. Count passes, report their timing comparison even if it reverses, and show failures. This is a retrospective sensitivity check, including samples just after B2, never a forecast feature. Geometry, tag position and echoes can shape the waveform. A pass cannot identify an animal.

Replay target with the original files outside the clone: `python3 -I experiments/third_click_transfer.py "$D" --audio --cases`. Independently reconstruct the tagged cases and the date-equal score from the frozen rules. Preserve failures and distinguish a recalculation from an independent encounter.
