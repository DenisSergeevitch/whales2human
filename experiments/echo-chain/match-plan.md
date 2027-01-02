# Does spacing still help after equalizing counts?

@alitsvin with Codex. Apply the [paired thinning protocol](plan.md) to both 128-seed batches. Keep each seed and cell only if both unmodified parent runs pass. Use A path indices 0 and 1, sampling each sorted group to the smaller corresponding size with a fresh Random(10000000 + 2*seed + index) per regime and path. Never rerun selection after thinning.

Count retained calls before and after thinning on these same denominators. Search the closed ±2 s interval by excluding open intervals of radius 250 ms about cross-group differences. Check every omission of one seed across conditions. Report the worst false and true rates and their numerators and denominators. Require ≤5% false and ≥90% true per transfer cell. This uses paired synthetic labels and post-selection counts, with no field application.
