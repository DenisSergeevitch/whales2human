# Can an anonymous first-day clip be retrieved on a return?

Exploratory @alitsvin / Codex. Firstreturn used labelled one-day
enrollment including February 1 in the February 2 fit. #1754
preselected named candidate pairs, #2221 ranked name averages,
and sequence combined nearby clips. Here train **before** the
anonymous reference day. Only the event link is predicted at query
clip end. No call sequence, verified caller, listener or behavior.

Use all 231 S07 crops with #1754 x0–39 and S01 catalogue labels,
original #2141 components, dates January 23, 26, February 1, 2, 3,
7, 17, 18, March 2 2005. Enumerate successive observed dates A,B
within each label (first two dates natural, later adjacent appearances
masked). Score every clip on B, including all other labels.
Only 5130 starts after two earlier dates, February 1 to 2. Report
calendar gap. Exclude every component containing the designated
label from dates before A to simulate no history in masked checks.
Never filter A or B by label. Use only remaining dates strictly
before A for the #2221 verifier, no pair reranker. Require both
cross-date classes and at least two labels. Preserve failures.

Fit all cross-day absolute differences, inverse endpoint
label-component multiplicity product, unit mass per unordered
name pair, then half training clip count per same/different class.
Weighted population standardization with constant scale 1, L2 logit
lbfgs intercept C=1, tol=1e-9, max_iter=2000. Score raw same-label
probability of each B clip against **every** individual A clip.
No A labels for ranking or grouping. Compare (i) forced highest
A, (ii) unique A maximum >=.80, (iii) primary, additionally
beating every individual retained pre-A clip, including all
competing names. Tied maximum abstains. Compare forced first by
lowest clip ID and nearest duration (absolute difference of last
minus first #2144 local sample, prefer matching supplied type before
distance, then lower ID), plus the latter on primary issued slots.
Type is an annotated diagnostic. Check maximum retrieval again with
all target A components removed retrospectively as an absence test.

Count selected links, same-label links, wrong and withheld for
target and other queries. Count all wrong links into target and
all issues on other queries lacking any A match. Report distinct
query and selected reference components, per-date results and mixed
components. Positive descriptive screen requires >0 primary target
hits, more than duration on the same issued target slots, no false
links into target and no issues on target in the absence test.
One natural transition cannot establish generalization. Masked
replays are dependent diagnostics. Calendar gaps are not coverage.

## Exploratory follow-up after the primary result

All eleven February 2 queries selected 196 from mixed component 181.
Keep the fit and pre-A competitors fixed and rerun the primary rule
with only 196 removed, all of component 181 removed, or all mixed
original components on A removed. The last condition is retrospective
and uses labels. No change to the original screen.
