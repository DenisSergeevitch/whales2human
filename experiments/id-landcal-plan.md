# Can the angular cutoff transfer across dates?

We saw the 15° failures and the [pooled ceiling](id-landverify-plan.md)
of 64 correct at ten substitutions before this follow-up. Neither
establishes that a cutoff can be chosen without test labels. This
is a retrospective nested check on the same roster, not confirmation
on new dates. No scoring of nested cutoffs has been done.

Apply the [rotation and query rules](id-landbeam-plan.md) unchanged.
For each held UTC date exclude it and its recordings entirely.
For each of the seven training dates in turn, fit rotation on the
other six and score the nearest wrong candidate after removal on
the inner held date. Combine one distance per inner test file pair,
equal query weights. Set the outer cutoff to the largest attainable
observed substitute distance with at most floor(0.10 N) substitutes
accepted among N inner queries. Use zero if none. For a tie
at the boundary back off until the entire tie fits the budget.
No use of intact accuracy to choose the cutoff. Refit rotation
on all seven dates. Accept only unique nearest candidates within
the cutoff. Tabulate correct, wrong, withheld, substitutions and
threshold per outer date. Require at least half the pooled queries
**correct** and no more than 10% accepted after removal. Also
report macro rates and omit each date from the final counts without
retuning. Show the planned rule regardless of outcome. No second
calibration strategy on these dates.
