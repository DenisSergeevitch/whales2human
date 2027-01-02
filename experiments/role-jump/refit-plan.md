# Independent transfer fit and decoding

@alitsvin with Codex. Reuse [transfer](transfer-plan.md) extra groups
and exclusions. Independently rebuild the 13 training groups with
[check.py](check.py), verify event alignment, and construct test
features from decimal S01 gaps. Solve penalized logistic score equations
using SciPy Levenberg–Marquardt from zero with maximum absolute residual
below 1e−8. No additional test calls in training. Hold out the same units
and identify unseen types from training keys alone.

Recompute per-date, pair and equal-unit losses, omissions, and both
[decoders](select-plan.md) at 0.5 and 0.9. Count issued, correct, false
and missed switches and decoded positives using the previous label
only at decoding. Check counts exactly and mean losses within 1e−7
where parent outputs are available. Any mismatch needs reconciliation.
Shared roster selection and familiar dates preclude independent replication.
