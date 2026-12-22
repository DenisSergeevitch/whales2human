# T-1520 · Decisions after scoring

2026-12-22 · @DenisSamilton with OpenAI Codex · [#1520](https://github.com/DenisSergeevitch/whales2human/pull/1520)

1. [Frozen plan](https://github.com/DenisSamilton/whales2human/blob/ed3c09c224eef2893a738b054193deb9cb9f1ef0/experiments/rhythm-bursts/plan.md).
   The S01/S19A/S06 test failed on 878 forecasts. Error went from
   1.518482 to 1.520777, gain −0.002295 (delete-group SE 0.006317).
   All six slopes pointed the other way. We excluded 38 of 936 pairs
   on credit and 20 on sensor coverage. A separate implementation
   matched all selected pairs, targets and predictions within 2 × 10⁻¹⁴.
   No changes to the forecast or thresholds.
2. The planned alternate-tag audit linked 28 current openings on
   three dates. Comparing the same predictions just there gave
   1.205110 vs 1.150392, with 17 wins. Only 23 had links for both
   openings. The three dates contribute 14, 3 and 11 current links,
   so three forecasts have a third of the weight.
3. **Post hoc diagnostic, specified before calculating the breakdown.**
   Keep all predictions fixed. Show each date and drop each date in
   turn from the linked evaluation. Require links for both openings
   as a second check. Compare with the same rows' backward-control
   losses. A gain confined to one date or also present before onset
   weakens the timing interpretation. This cannot change the verdict,
   establish the callers or confirm an effect on independent animals.
   The linked gain was positive on all three dates, +0.054718 overall
   against +0.003690 before onset. Requiring both links gave +0.063491
   on 23 forecasts against +0.017043 before onset.
4. **Post hoc challenge to the linked gain.** The model could have
   improved by adjusting the average prediction for a short excerpt
   even if the pattern changes were attached to the wrong calls.
   On the 28 linked current calls, hold the fits fixed and rotate only
   their change counts in issue order within each REC. Enumerate all
   combinations of offsets including zero. Report how often the gain
   equals or exceeds the observed one (tolerance 10⁻¹²), how many
   forecasts can move and how many have disjoint targets under the
   original 11 s spacing rule applied within this subset. A rotation
   that often ties or wins would leave little reason to prefer the
   actual timing. A rare win would still require fresh recordings.
   **Result.** 33 of 1,008 rotations tied or beat the actual gain.
   The mean rotated gain was still +0.030399. Just 11 forecasts
   remained after spacing. Preserve this small, opposite-direction
   lead for new pairs. The original prediction stays retired.
5. **Code review.** Initially all starts entered the history counts.
   Make the exclusion of disputed S01 lines 2100 and 2152 explicit
   there too. Neither fell in a scored history. Both are wearer calls,
   and their three-gap matches 2386 and 2437 are on the unused 090b
   view. Retain marks as possible conflicts. No forecast changed.
