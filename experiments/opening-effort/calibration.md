# Extra calibration after the primary simulation

Exploratory, 21 December 2026. The first independent checks at 192 h
put the conditional error near 5.5% for some designs. At four hours per
visit in the conservative model the initial 384 h and 768 h runs failed
the .06 upper limit on that error even though the directional criteria
passed. The 1,536 h first grid pass could mislead a reader. Separately,
a real saving of .005 was wrongly excluded in over 8% of the conservative
four-hour simulations at 192 h.

Keep all primary results. Before running this extension, specify fixed
budgets every 24 h from 96 to 384 and 768 h, and independent streams
for deriving and checking cutoffs, 50,000 studies each. For each design
condition on support. Use the 95.5th percentile of |mean/SE| at the
midpoint null to test zero. For excluding .005 use the larger 97.5th
percentile of (.005−mean)/SE at .005 under the logit tilt and the
midpoint/best-answer mixture. These are two separate model-dependent
tests. Do not describe them as a joint interval. Report the plain Student
decisions again on the verification stream. For comparison, on the
calibrated grid require the original Wilson conditions plus conditional
false exclusion of .005 (upper Wilson bound) ≤.035 under both generators.
Also test the null cutoff under true history probabilities and compare
direction under .001 and the calibrated update. Keep the first passing
point and the next as separate examples. No sequential testing, recycling
calibration results for verification, or replacement of the original screen.

For weak gains project diagnostic sample sizes using group variance from
the largest simulated budget and a normal approximation. Check near
a projected crossing using a separate stream. No empirical validation
of the generator is implied. Report if .001 is detectable but still
below the original useful threshold.
