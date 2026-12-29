# Does one device account for the alignment advantage?

Displacing either device reduced equal-date accuracy across 541 paired windows on four dates. The original alignment scored **59.60%** (318/541 pooled). Both single-device comparisons met the [diagnostic criterion](shift-plan.md). Neither needed the other device to be displaced as well.

| Test sampling displaced by 17 s | Equal-date accuracy | Drop in percentage points | Drop omitting one date |
|---|---:|---:|---:|
| A only | 52.72% | 6.88 | 5.48–7.52 |
| B only | 54.40% | 5.20 | 2.73–7.91 |
| Both, same sign | 49.13% | 10.47 | 9.05–12.58 |
| Both, opposite signs | 48.48% | 11.11 | 9.14–13.55 |

Each row averages the two signs. On 31 March alone shifting B improved accuracy from 51.76% to 54.71%. Across all windows, displacing A by −17 or +17 s lost 107 or 98 correct choices and recovered 65 or 66. Displacing B lost 100 or 98 and recovered 74 or 75. There were no ties. The [paired counts](shift.csv) reconcile with the date totals.

A and B refer to the order in [#3598](../tag-motion-clicks/check.py) and vary by date. Motion sampled 17 seconds away may contain other activity, and shifting a term can add noise to a sum. The two effects need not be independent. This diagnostic cannot establish emitter identity or override the [primary accuracy requirement](plan.md).

[Code](shift.py) · [Inputs and credits](../tag-motion-clicks/README.md). Run `python3 -IB experiments/id-tagjoint/shift.py "$CLICKS" "$DATA"` from the repository root.
