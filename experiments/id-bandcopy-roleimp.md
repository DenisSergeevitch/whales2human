# The slot contrast usually changes the Focal annotation too

[Plan](id-bandcopy-roleimp-plan.md) · [Code](id-bandcopy-roleimp.py) · [Joint flags and Bout checks](id-bandcopy-roleimp-flags.csv) · [Recovery by role, block and omission](id-bandcopy-roleimp-scores.csv)

**Only 8 of 72 quadruples compare two donors that share the template's Focal flag.** All eight come from block sw061b001_7071 and all three template and donor flags are zero. Omitting that block removes the entire comparison. Only one such quadruple survives the original component-disjoint selection. The [external-ending result](id-bandcopy-impostor.md) therefore cannot establish a slot advantage across blocks at a common focal status.

## What the roles mean here

* The same-slot donor matches the template's Focal flag 72/72 times. The other-slot donor matches it 8/72 times. No flag is missing. In the 64 asymmetric quadruples the background and other donor share the opposite flag from the template.
* Of the eight balanced quadruples, four have background flag 1 and four have background flag 0. No flag-1 template has a balanced comparison.
* Both donors have the same supplied Bout as their template in all 72 cases. [T-2595](../theories/current/one-name.md) and [T-2618](../theories/current/number-two.md) caution against following slots across conversations. Here the Bout check avoids that particular mismatch but cannot verify the emitter or distinguish the other nonfocal animals independently.

## Frozen near-offset recovery

Each cell gives recoveries for same / other slot at the four shared placements per quadruple. The criterion remains a score above the original other-block threshold and a peak within 60 frames. These are counts of planted additions in one reused encounter.

| Both donor flags match template? | Template Focal | Quadruples | Blocks | Per slot | Before | After |
|---|---:|---:|---:|---:|---|---|
| Yes | 0 | 8 | 1 | 32 | 0 / 4 | 8 / 4 |
| Only same-slot matches | 0 | 48 | 4 | 192 | 10 / 2 | 26 / 14 |
| Only same-slot matches | 1 | 16 | 4 | 64 | 27 / 3 | 38 / 7 |

In the balanced group, after subtraction eight placements pass only for the same slot and four only for the other. The one disjoint quadruple goes from 0 / 0 to 4 / 0. These four placements share the same two donors. No cross-block stability check is possible.

The asymmetric group accounts for 43 of the original 47 excess same-slot recoveries after subtraction. Removing any one contributing block from that group leaves an excess of 23–43. Its disjoint subset has 13 quadruples, 5 / 2 before and 14 / 6 after. Its only flag-1 template contributes no recoveries. These comparisons retain the flag difference. The breakdown does not isolate a causal contribution of the flag or tell which whale emitted a natural pulse.

## Replay

Use the [original inputs and pinned external scorer](id-bandcopy-impostor.md#replay). The script executes our #3236 driver in temporary storage and requires all three original CSVs to reproduce byte for byte. It checks S19A recording and slot values using the same physical lines, keeps the original 72 quadruples and fixed greedy 14, and never rematches or recalibrates. Zero trials indicate missing support. No raw annotations or audio are exported.

`python3 -IB experiments/id-bandcopy-roleimp.py INPUT_DIRECTORY PATH_TO_EXTERNAL_SCORE_PY`
