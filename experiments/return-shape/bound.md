# Eight pairs at most, even with unlimited controls

The [independent diagnostic](bound-plan.md) found [nine eligible exposed triples](bound.txt). At most eight are disjoint, two on 2 March, two on 26 March and four on 31 March 2015. The other eight dates supply none. The planned 30 pairs on four dates are impossible in either direction before considering controls. No effect was estimated.

Each exposed triple occupies three consecutive focal row positions in one recording. Replacing the first triple in any maximum packing by the earliest finishing one leaves every later triple available. Repeating this argument gives the maximum, and recordings share no rows. Matching can only reduce the count. The bound concerns annotated roles under the planned screens, not verified callers.

Run from the repository root with the original S19A input outside the checkout.

```sh
python3 -IB experiments/return-shape/bound.py "$C" | diff -u experiments/return-shape/bound.txt -
```
