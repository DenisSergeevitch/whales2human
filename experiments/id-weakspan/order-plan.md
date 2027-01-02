# Does input order explain the B-side restorations?

@alitsvin with Codex. All 18 recent restorations on the six later
[T-3645 mixtures](../weaker-arrivals/held-plan.md) were already known
to be on original B. Independently mix both orders using the
[trace](trace.py) rule, computing each gain as the square root of the
first background divided by the second. Count bitwise differences in
float32 channel samples and report maximum absolute differences.
Rerun default and weak detection and guarded recent and equal-count
level selection in each order. Compare selected sample indices and
baseline and expanded clean masks on the original A and B references.
Report restored, spoiled and disjoint count changes on both sides.
Any mask change shows order sensitivity. Agreement would leave clip
composition and other explanations open. No retuning or new sample.
