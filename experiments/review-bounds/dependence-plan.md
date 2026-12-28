# Why do disagreements help? What if reviewers share the answer?

28 December 2026 · T-4306 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [plan](plan.md) after seeing the primary widths.
On e=1/5 and B=120,000 the planned optimum over k≤9 was enclosed
by 0.02930248 to 0.02930349. Scaled majority gave about 0.04160969.
Both used k=9. The optimized score changes nonmonotonically near
unanimity. The comparison and success criterion stand.

First try to show that **every monotone count score** has width at
least that of the best scaled majority at the same k in this
particular family of bounds. The endpoint and worst-rate arguments
are known. Check how a restriction to scores in [0,1] on the
fraction scale changes the result. Add a reusable upper-limit
calculator and check its orientation with unanimous and split votes.

Then keep marginal error rates but allow the following dependence
on independent draws. For each draw with probability ρ all reviewers
repeat one Bernoulli answer of the stated rate. Otherwise answers
are independent given the rate. The actual probability can vary
arbitrarily by location in [0,ρmax]. This differs from sharing an
unknown rate. Fix the primary e and budget. For ρmax of 0, 0.01,
0.05, 0.10, 0.25, 0.5 and 1, check the width of the frozen primary
score and the new optimized width over k≤9. Compare with optimized
scaled majority under this same model. Keep the 0.01 base prevalence,
28 bad entries and one miss per slot application. I predict that
ρmax=0.05 prevents this sufficient guarantee even after redesign.
Leave decisions unresolved at numerically overlapping thresholds.
Seek rational upper and lower certificates within 0.00001.
No new records, no fitting ρ to reviewers. Unknown dependence
outside this family remains a separate problem.
