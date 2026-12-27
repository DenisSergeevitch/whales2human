# Independent order-statistic check for missing partners

The original 15° totals (25 correct, 60 substitutions) are known.
Verify the [pooled bounds](id-landmatch-plan.md) without the primary
implementation. Use [the frozen UTC folds](id-landnull-plan.md) and
the #3512 table at the pinned digest. Repeat with all rows from
5 November 2019 onward removed **before** fitting or scoring.

For each panel rank by rotated bearing error or absolute natural log
of the range ratio. Exclude ties within 1e-10 from unique winners.
Record intact correct winners' distances and all issued substitute
winners' distances before rejection. Under an inclusive threshold,
the first forbidden substitute at rank floor(N/10)+1 requires a
strictly smaller accepted distance. Count correct distances below it.
For ceil(N/2) correct, count substitutes no farther than the required
correct order statistic. Report infeasibility if unavailable.
Independently count errors and holds at 15° on both panels.
These are descriptive limits with test labels and selected matched
events, with no identity claim or proposed deployment threshold.
