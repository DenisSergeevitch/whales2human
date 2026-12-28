# Can one false arrival trigger a second-source call?

@alitsvin with Codex. Apply the [parent plan](plan.md) only to the
known repeat seeds 102000–102127, all four omission/speed cells, original
passes before thinning. On each passing exclusive minute reset
random.Random(20000000+seed), choose randrange(2) as A group, append
randrange(60000000) as one additional integer microsecond arrival
(keep ties). Reuse the draw across conditions. No rerun of detection.
Count original and contaminated calls, conditional on passes and per
128 minutes. Retain the parent ≤5% false-call target for each cell.

Also let the one-train explanation discard any one A arrival before
the same closed ±2 s shift search with 250 ms cross-group spacing.
Retain the two-source call only if even this fails. Check the cost on
unaltered two-source passes (≥90% of all 128 minutes per cell). Include
worst single-seed omissions. A uniform false mark may conflict with the
only feasible shift. This tests algorithmic fragility on known simulated
paths, without estimating a field error rate or whale identity.

**Clarification before new seeds, 27 December 2026.** The requested
repeat means 102128–102255 (primary). The above range was the previous
reproduction batch and remains secondary. Its run started before this
clarification. Apply every rule unchanged to each batch separately.
