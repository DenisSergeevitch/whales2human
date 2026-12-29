# How many windows even at the sharp answer budget?

T-4281 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [plan](plan.md). The symbolic argument is in hand.
A separate Codex worker has already verified a three-rate example
with other nodes and found a six-answer probability difference
near 2.54 × 10⁻⁸. That motivated this check. No score for the panel
below has been computed. The reviewer model and original decision
are unchanged.

Use r=2, K=3, e=1/5. In the total-answer construction use rates
1/20, 1/5 and 19/20 and levels λ_i=(2i−1)/200 for i=0,1,2,3.
Use equal low weights at p₀=2/3 and the specified affine direction.
Verify positivity first. At six answers, including any adaptive
scheme, I expect a total variation distance at most 32 times the
absolute difference of the all-yes event using three pairs of
answers. Check if a fixed policy attains this.

Can either population be identified with both testing errors ≤5%
using one million independent windows? I expect the answer to be
no. Bound the number necessary by total variation and separately by
a squared likelihood or affinity argument. Try to make the second
bound sharp for a single window by a backward search over adaptive
allocations. Include the option of using fewer answers, use a
per-gap cap of five, and check if relaxing the cap matters. Repeat
with a grid spacing two times smaller. These comparisons concern
specified synthetic populations. They cannot forecast a field
study's required sample size.
