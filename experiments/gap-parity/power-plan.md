# How weak is the first detectable difference?

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [plan](plan.md) after the two-level hard pair
was found. We already know that six parities suffice in population
and a particular seven-mark event separates the example by less
than 10⁻¹⁵. That tiny difference alone gives no testing lower
bound. Use the same symmetric ±z construction with q=−1/2,
η=1/(20n), revealed retained states, d=1/2+η²/(2(1+3/7)).
Do not pick new parameters to maximize difficulty.

Check the stronger oracle experiment where a tester may see
an arbitrarily long retained state word and ask for 2n different
parities adaptively in each independently drawn window. The
conditional answer probabilities are affine in z with slopes
of magnitude 1/2. I predict total variation for the whole
transcript equals half the magnitude of the 2n-th moment
difference in z, regardless of the choice of gaps if the full
budget is used. Use a uniform positive lower bound on both
answer probabilities to bound squared Hellinger distance and
the number of windows for both errors ≤5%. Test the exact
single-window formula on full binary trees for r=2,3 with fixed
and adaptive choices. Try to prove a necessary number above
10¹⁵ independent windows for r=2. A better rule under the same
budget or a broken probability bound defeats this argument.
This numerical scale describes a synthetic pair near neutrality,
not the number of records required in field work. No observations
will be used.
