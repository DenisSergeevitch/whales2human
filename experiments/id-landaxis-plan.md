# Which early timing candidate will keep its delay?

Exploratory #3536 follow-up by @alitsvin with Codex. The known
[rotation result](id-landbeam.md) ranks reciprocal unique links and
[late checks](id-landlag-plan.md) test one selected link. This uses
the same BLE recordings, now asking whether direction beats the number
of early matches when multiple early timing links exist. A strong
early count could simply indicate a longer train. Late assignment to
fixed axes could favor geometrically stable detections. No new scores
viewed. This tests continuation of timing evidence only.

Use the [ambiguous roster](id-landfork-plan.md) without reselection.
On corrected UTC dates October 28 through November 4, 2019, subtract
51 s on AMAR384 and use complete minutes contained in one AMAR705
recording. At 30 s take every eligible B group from the first
(minute start, A index) per file pair with at least two distinct
[early links](id-landroster-plan.md) on [0,30). Each link keeps its
own early median A minus B lag. Count ordered one-to-one matches
within ±15 ms inclusive of that lag. The early count is n.
Continuation requires at least six such matches in [30,60), assigning
to the nearest early axis within 3° on each recorder, dropping ties
within 1e-10 degree and thinning by >120 ms since the preceding
assigned mark. No change of lag or candidate list.

For each query date, train the [proper rotation](id-landbeam-plan.md)
on all early reciprocal links from other dates. Purge any recording
on either side used by the held date in either list. Fit on unit
vectors without centering with equal total weight per recording pair.
If the second singular value is ≤1e−12 withhold and score zero.
Otherwise choose minimum angle to rotated A (ties within 1e−10 degree).
Compare highest n (exact ties) and uniform over all alternatives.
Share one vote equally among the tied winners of each rule. Score
each query by the fraction of winner weight on continuing links.

Primary denominator includes all queries, even if follow-up is short.
Give queries equal weight per UTC date, then average dates equally.
Require at least 20 queries on five supported dates and a strictly
positive rotation minus count difference overall and after omitting
each test date from the fixed predictions. Otherwise report inadequate
support or failure. Also report pooled scores, per-date counts and
descriptive splits by all alternatives having ≥6 late marks on both
sides, and by zero, one or multiple continuations. Never use these
outcomes to rank or remove rivals. No tuning. A withheld receiver
would help check shared detection effects and echoes.
