# The restorations followed the original clips

Reversing the inputs and recomputing the gain left all 47,616,000
float32 channel samples bitwise identical across six mixtures. Both
orders yielded identical default and selected sample indices and
identical clean masks across the 749 starts. For positive backgrounds,
swapping inputs replaces the gain by its reciprocal in exact arithmetic.
The bitwise check also covers rounding on these recordings.

| Selector | Original side | Restored | Spoiled | Disjoint before | Disjoint after |
|---|---|---:|---:|---:|---:|
| Recent | A | 0 | 2 | 60 | 60 |
| Recent | B | 18 | 0 | 45 | 49 |
| Level | A | 1 | 0 | 60 | 61 |
| Level | B | 6 | 0 | 45 | 46 |

The concentration on original B persisted when B was mixed first.
This excludes numerical order effects here. It cannot separate clip
composition from other differences between the two groups of tracks.

Run `python3 -B experiments/id-weakspan/order.py TABLES AUDIO` in the
[parent environment](../weaker-arrivals/README.md) with the same
[checked inputs](trace.py). In the [output](order.txt), bits_different
counts channel samples with different bit patterns. Each changed_times
flag compares a complete array. Mask changes count differing windows.
AB and BA denote input order while side always uses the original labels.
