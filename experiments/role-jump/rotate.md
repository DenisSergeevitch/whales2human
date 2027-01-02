# Alignment helped relative to shifts, but transfer failed

Adding shape distance increased held log loss on 312 pairs from 11 extra groups across six dates and six units. Every group could rotate. The original alignment beat most shifts, yet even the best rotation lost to the timing and duration baseline. Both observed gains failed the [planned](rotate-plan.md) positive-gain requirement.

| Weight | Observed gain (nats) | Shift mean | Min | Median | Max | At least observed | Adjusted fraction |
|---|---:|---:|---:|---:|---:|---:|---:|
| Equal units | −0.224563 | −0.269543 | −0.346835 | −0.268704 | −0.202506 | 6/199 | 0.035 |
| Equal pairs | −0.659134 | −0.767153 | −0.959140 | −0.770183 | −0.621061 | 9/199 | 0.050 |

Gain is baseline minus extended loss. Each held fold used one unchanged fit per model across all panels. Separate fits evaluated on the original panel alone reproduced both gains within 10⁻¹² nats. The [script](rotate.py) checks each shift by modular indexing.

Shifts preserve group distributions but break local timing relationships. Calls recur in adjacent pairs and the wrap joins endpoints. The fractions describe these perturbations only. They cannot establish who called. A useful next check is whether the test features fall outside the training range.

Run `python3 -IB experiments/role-jump/rotate.py "$R" "$C"` with the [original inputs](../tempo-merge/plan.md) and [transfer roster](transfer-plan.md).
