# Plan: is the reply gap timed from the end of the heard coda or from its start?

Frozen before any cross-role timing was computed by this analysis. Owner @Linklow. Agent: Claude Opus 5.5 (Claude Code), following the bundled autoresearch skill.

## Why this question

Two open results disagree about what a coda tells the next voice. [#124](https://github.com/DenisSergeevitch/whales2human/pull/124) reports a shortage of other-voice starts 0.25–2 s after a coda ends (O/E about 0.5). [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) reports that the other voice's start timing does not track the end of the coda. Both cannot describe the same mechanism. If the next voice holds back for a while **after hearing the last click**, the coda's end predicts when the other whale will not start. If the shortage is fixed to the **first click**, the end carries no information beyond the start, and the "gap after the end" is a by-product of ordinary coda length.

Coda durations in S01 span roughly 0.3 to 1.4 s (tag deciles, single-voice property, inspected before this plan). That spread is large enough to move an end-locked window by a sizeable fraction of its 1.75 s width.

## Hypotheses and prediction time

- **H_end.** B avoids starting in `(e_A + 0.25, e_A + 2.0]` s, where `e_A` is A's last click. Forecast available at A's last click.
- **H_start.** B avoids starting in `(s_A + m + 0.25, s_A + m + 2.0]`, where `s_A` is A's first click and `m` is the median coda duration of the sample. Forecast available at A's first click. It does not use A's actual length.
- **H_none.** No shortage relative to A.

The 0.25 and 2.0 s bounds come from #124, not from this analysis. The 0–0.25 s band is excluded because #124 found it at chance.

## Unit, callers and recipients

- A is any coda of one local role in a recording (REC). B is any other local role in the same REC. Roles are local labels; they do not identify whales across RECs. A recorder hearing A does not show that B heard A.
- The unit of comparison is an (A coda, B role) pair. B's starts are the first clicks of B's codas. A B start can be counted for several A codas; uncertainty is computed by whole date.
- Only times after A's last click count. Both windows are intersected with `(e_A + 0.25, ∞)`, so the documented chorus excess during A (#104) cannot enter either window. A window that is empty after this cut is skipped.
- `D = O/E_start − O/E_end`, pooled over pairs. H_end predicts `D > 0`, H_start predicts `D < 0`. Reason: under H_end the start-referenced window partly leaves the shortage (short A) or is a subset of it (long A) while the end window is all shortage; under H_start the reverse.

## Comparison (null)

Expected counts come from rotating all of B's codas in the REC by a fixed offset, circularly over the REC span `[first click − 1 s, last click + 1 s]`. This preserves each voice's own rhythm and breaks its timing relation to A. 200 deterministic offsets `5 + k (L − 10) / 200` s for `k = 0..199`, where `L` is the span. RECs with `L < 30` s or a single role are excluded and counted.

## Samples and split

1. **Development (primary).** S01 dialogue CSV, the seven development dates, one tag per date as fixed in `experiments/overlap.py` (106a, 114b, 119b, 061b, 078a, 085a, 090b). These dates are heavily reused; this result is **exploratory with respect to encounters**.
2. **Later dates (secondary).** The six already scored S01 dates, one tag per date with the most rows (091b, 097a, 100b, 115b, 133b, 134a). Spent dates for F04, never used to set anything here.
3. **Different annotation (transfer).** S05 Haifa birth encounter, 8 July 2023, `SegmentWhale` as local role within each recording. One encounter, different team and year. Not biological replication across encounters.

`m` is the median duration of the sample being scored (single-voice property).

## Decision rule (development)

- **Supports H_end** if `O/E_end ≤ 0.8`, `D > 0`, the date-bootstrap 95% interval for D (2,000 resamples of whole dates, seed 20261220) lies above 0, and D > 0 in all seven leave-one-date-out fits.
- **Supports H_start** under the mirror conditions with `D < 0` and `O/E_start ≤ 0.8`.
- **No shortage to locate** if both O/E exceed 0.8.
- **Inconclusive** otherwise.
- Later dates and S05 are reported as point estimates with their interval, and count as consistent if D has the development sign. They cannot rescue a failed development rule.

## Sensitivity and power, before scoring real cross-role timing

Synthetic recipients built from real B sequences after one random rotation (link broken): (a) null, (b) remove B starts in the H_end window with probability 0.5, (c) remove them in the H_start window with probability 0.5. 100 synthetic sets each on the development sample. Report how often the full decision rule returns each verdict. If (b) is detected less than 80% of the time, a negative development verdict is reported as underpowered, not as evidence against H_end.

## Secondary splits (reported, not decisive)

Wearer as recipient (B = role 1, no travel time on B's side), wearer as caller (A = role 1), duration terciles of A, all tags on development dates (duplicate views included, sensitivity only).

## Competing explanations the test cannot exclude

Regular alternation of two voices can create a shortage that is locked to A without any listening. Annotation that misses a B start right after A ends would mimic H_end. Travel time to a non-wearer blurs both windows equally. The rotation null does not preserve slow shared changes in activity within a REC.

## Verification

A second, loop-based implementation recounts O and E for the development sample on the same deterministic offsets and must match exactly. Misses: the script lists the pairs with B starts inside the end window (counterexamples to a full shortage).

## Already examined

Per-tag row counts and duration deciles in S01; the summaries of #104 and #124. No cross-role timing.

## Revision v2, committed before scoring any real cross-role timing

The frozen power check failed. On the development sample, synthetic H_end recipients met the v1 rule in **44/100** sets and H_start in **79/100** (null: 100/100 "no shortage"). The later sample gave 43/100 and 65/100. By the v1 rule, a negative development verdict would have been uninformative. Only rotated, link-broken sequences were used to diagnose this. No observed B start was compared with an A coda.

Diagnosis: the two windows overlap heavily, so most counts are shared, and the 95% interval across seven dates (one of which, 2015-03-02, holds most codas) is the binding criterion. The sign of D was right in 30 of 30 inspected synthetic sets.

Changes, all decided on synthetic data:

1. **Statistic.** Count only where the hypotheses differ: the end window minus its overlap with the start window, against the start window minus that overlap. `D = O/E(start only) − O/E(end only)`. Same direction rules.
2. **Primary sample.** All 13 S01 dates, one tag per date (the seven development tags plus 091b, 097a, 100b, 115b, 133b, 134a). Every one of these dates has been used before for other questions, so the result stays **exploratory with respect to encounters**. Development and later dates are reported separately as a split check.
3. **Leave-one-date-out.** D must share the sign in at least 12 of 13 fits (all but one), with the other criteria unchanged (O/E ≤ 0.8 in the hypothesised window, date-bootstrap 95% interval excluding 0).

Power of v2 on the 13-date sample, 100 synthetic sets each: null 94 "no shortage", 2 inconclusive, 1 false H_end, 3 false H_start; H_end detected **86/100**; H_start detected **89/100**. On the seven development dates alone v2 detects 63/100 and 66/100, so that split is reported but cannot decide.

The v1 rule is kept in the script (`--v1`) and will be scored and reported once alongside v2. S05 remains the different-annotation transfer, scored with the frozen v2 rule and a recording-block interval.

## History note

On 2026-12-20, after scoring, the branch history was rewritten only to replace the commit author email. File trees are byte-identical: the plan commit is now 81a83d8 (tree dc45cc7, formerly 7ee16e9) and the v2 revision is a5f81ac (tree 5b5a2b5, formerly 454255a).
