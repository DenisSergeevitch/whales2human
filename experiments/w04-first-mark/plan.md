# T03 · Can a missing first click create a W04 success?

Exploratory sensitivity analysis, 2026-12-22. Accountable owner: @SeiOkami.
Parent: [T03](../../theories/current/endings.md) and [W04](../../discoveries/fourth-click.md).
The published Pacific launch comparison is already known (5/19 matched sharp
calls reached seven, against 4 expected). The perturbation outcomes are unscored.

## Question and prediction

If exactly the first annotated click went missing, could the shifted opening
explain the positive W04 matched excess entirely through newly discovered
sharp calls that reach seven visible clicks? The direct contribution of any
such call is at most one success above its mild peers. The primary test is a
finite-catalogue bound: count every original row that becomes sharp and reaches
seven after left deletion, even if it has no mild peer. Compare this bound with
the intact matched excess in the same cohort. If the intact excess is positive
and the bound is strictly smaller, this route alone cannot supply an excess
that large from these donor rows. If the bound is zero, the route cannot
supply even one newly sharp hit in this catalogue. If the bound meets or exceeds
a positive excess, the route remains possible by this test. A nonpositive
excess has no positive surplus to explain.

This test concerns detection on annotated intervals. The putative signal is
a sharp acceleration by the caller. Caller identity, recipients, arrival at
another whale and prior behavior are unresolved. The outcome is that the
same visible row reaches click seven, three clicks past the decision at
visible click four. The marked continuation stands in for an annotation
outcome. A missing mark cannot establish silence or a biological ending.

## Cohort and comparisons

Use Hersh et al. and the Pacific teams' [S02 v2](../../SOURCES.md#s02-pacific-codas),
`pacific_coda_data.csv` SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Apply the documented date checks (exclude partial dates and date/year
disagreement). Use rows with at least five annotated clicks and a complete
ordered vector of finite positive gaps. Keep the source row index, counting
the header as line one. Do not fit, reserve or discover encounters. All S02 dates
are exploratory, including earlier W04 launch, #1323 and #1342 analyses.
Group comparisons by calendar date. Keep views and rows from a date together.
Unknown overlapping dates, repeated whales and annotation practices limit
any generalization.

Replay each donor row in three conditions: intact, first click deleted (drop
its first gap), last click deleted (drop its last gap). Both deletions shorten the
row by one. The right deletion preserves the opening and therefore controls
the shorter count without shifting the acoustic window. The right and left
outcomes agree for every donor (original length at least eight). No inter-row
gaps are imputed and no releases of raw rows or intervals are planned.

Use the original W04 gate: the first two visible gaps are at least 220 ms and
the third lies in [15,160) ms. Sharp means the third gap divided by the mean
of the first two is strictly less than one third; otherwise a gated row is
mild. Every ungated row abstains. A gated intact row cannot enter the left gate:
the original third gap would need to be both below 160 and at least 220 ms.
Within each condition, match each sharp observation to up to three same-date
mild rows with each of the first two gap ratios (larger to smaller) at most
1.15. Rank by summed squared log-gap distance and break ties with original row
order. Allow peer reuse; report sharp cases with no peer separately. Fit
nothing and use no future gap in the gate, rank or peer assignment.

## Readout and checks

For each condition give eligible, sharp, mild, abstention, matched, unmatched,
hits and expected peer hits by date. Give original-to-left/right opening
transitions and IDs for all tagged sharp cases, with outcome and matched
peer identifiers. Compare intact against right using identical pairs, which
isolates the seven-click cutoff. Compare left against right with fixed
per-row outcomes to show the effect of the shifted opening. Score shifted
sharp cases both with shifted mild peers and with intact mild identities and
opening gaps (scoring these peers at their shortened length and excluding
self matches). Report changed peer sets or matchability separately and
label this hybrid comparison as a diagnostic. The bound counts even
unmatched newcomers and so does not depend on re-pairing.

Report the pooled excess and equal-date excess per matched sharp case when
defined, the full date breakdown, and leave-one-date ranges for the bound
minus intact excess and the matched effect. This is a finite-catalogue
contrast without random sampling of omission locations or independent
encounters. Interpret even a negative bound comparison only on these
donor rows. Selective changes to the mild pool, multiple lost clicks,
other datasets and unknown true omission rates remain open.

Run `python -IB experiments/w04-first-mark/score.py PATH_TO_S02_CSV` and
`python -IB experiments/w04-first-mark/check.py PATH_TO_S02_CSV`. The separate
check will rebuild the paired eligibility transitions and key numerator from
the primary source, with exact decimal or rational threshold comparisons.
Retain all rows relevant to case decisions as source locators and flags.
