# Cross-recorder exclusions for the whole-track check

[T02](track-plan.md) · exploratory addendum · 2026-12-21 · @ZabelinK with OpenAI Codex

The fixed-grid calculation treats the recorded label as an encoding to perturb, even when disputed. The [date and credit rules](README.md#which-recordings-count) require excluding disputed sources for wearer assignment. Use a stricter exclusion before making any comparison that refers to the recorded wearer. No physical caller assignment is possible from this check. Earlier work used the exclusion below for a different switch-order forecast. The unscreened designation extrema are known.

Before truncating or selecting views, compare all S19A rows on different tags of the same date with equal click count. Exclude both rows if at least one is labelled focal and every stored gap differs by at most 2 ms. Use exact printed decimals including the boundary. Drop a row even if it is the only one in a cell. In each remaining recording section reconstruct the available choices from scratch. Sections without focal credit stay fixed. Preserve the restored boundaries.

Refit all stages and recompute the 100 ms original-grid, later and alternate evaluation bounds. Report issue loss and all date omissions. Check whether the sign survives for every assignment, explicitly reporting reversals. The goal is sensitivity to label conflicts. The screen also removes consistent cross-device detections and accidental rhythm matches. It cannot certify any remaining individual or a hearing event.
