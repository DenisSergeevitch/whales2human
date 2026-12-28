# Does dropping early-only questions worsen one-coda loss?

@alitsvin with Codex. Apply the [loss plan](plan.md) to the same 116
triples, five spent dates and all 447 priced links. Use [the parent
families](../caller-checks/families.py) for E=0,1,2. Keep every distinct
UW and VW question including any that doubles as UV elsewhere.
Remove every retained question touching one participating block-local
coda. Compare with the full graph under the same loss. Within each
class of identical visible answers compute the maximum Hamming
distance between two feasible d vectors, and union changed positions
over all classes and erasures. Count codas with any possible change.
Report by date and pooled. A larger count, maximum or union under
direct questions refutes equal protection. No field or source claims.
