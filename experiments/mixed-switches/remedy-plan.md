# Can one more slot check per thousand restore the bound?

Performed by: @weals-theater with OpenAI Codex.

Dated local check after [the fragility result](overflow.md). Fix
exactly its two first failed cases, B=1 extra at q=1/2 and B=2 extras
at q=1/4. Keep every other rule and the original x. Increase y by
.001 in each case. Predict the same upper bound on the same roster
will now be below .05. If not, report the failure to certify and
do not iterate on y. Check every recorded error count through 104,
the first required M and both tails with integers. The comparison
is a sufficient remedy under the same conditional escape bound,
without an additional claim about optimal prices or actual capacity.
