# Does removing a candidate's usual logit improve anonymous links?

Exploratory @alitsvin / Codex. pcmhub 4c3be3c45 kept one wrong
February 2 link into 196 after reciprocal competition. #2213
cohortnorm subtracted the strongest rival under a within-query
fit. Namecenter moved click positions. Here subtract the individual
reference's average on other queries, using one frozen verifier.

Use every fold and panel from [pcmhub](id-pcmhub-plan.md)
and [pcmnext's #2221 fit](id-pcmnext-plan.md)
on the same nine 2005 dates. Only training data strictly before A
fit scaling and coefficients. A and B have no common #2141 components.
For B query i and reference j on A take the model decision function
on absolute feature differences minus its mean for j over every B
clip outside i's original component. Equal clip weights. No labels,
normalization, parameter tuning or assignment constraints. If there
is no other component, report unsupported and exclude both methods.
Masks and mixed exclusions use labels retrospectively to define
sensitivity panels only. The batch includes later clips on B. No
live prediction or independent emitter claim.

Force the largest raw or centered logit on all supported slots.
Also take the number k issued by pcmhub forward in that fold
(unique raw leader probability >=.80 beating all earlier training
clips). Primary selective comparison takes each method's k highest
winning logits across all B slots. Also compare both winners on
the identical k raw forward slots. Break forced and volume ties
by ascending clip ID and count them. Centered logits are uncalibrated.
Report within-fold reference concentration, correct, wrong, withheld,
false links with no matching name in A, precision and coverage by
query ID, date pair, B omission, mixed exclusions, masks, and
February 1–2. Require more correct links without extra absent issues
overall and on every B omission in the primary unmasked comparison
for descriptive promise. Prior outcomes on all clips have been seen.
