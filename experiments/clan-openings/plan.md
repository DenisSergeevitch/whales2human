# Can opening rhythm recover masked Pacific catalogue clan labels?

@SeiOkami with OpenAI Codex · 22 December 2026 · exploratory follow-up to T-1125

[S02 v2](../../SOURCES.md#s02-pacific-codas) · [T-1125](../../theories/current/coda-1125.md) · [T-690](../../theories/current/donorpairs.md)

## Question

Given two named candidate clans from the same survey area and year, predict the listed clan of one date-repertoire group.
Count alone may describe the repertoire already. Test whether relative opening intervals add information.
Score after seeing ten complete annotated codas with five to ten clicks each. Select the ten by SHA-256 order
of their decimal CSV line numbers. This fixed evidence budget has no observed encounter clock or forecast horizon.
The sources are recorded sperm whale codas. Individual callers, addressees, hearing and recipient actions are unobserved.
The labels themselves may use these calls. This measures conditional archive label recovery.

## Input and split

Use Hersh et al. and the Pacific field teams' S02 CSV v2, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
Keep complete ISO dates agreeing with year, named areas, and unique (date, grpvar, coda_number) keys.
Fail on repeated keys. For rhythm use five to ten clicks with positive finite declared intervals.
Exclude later codas on a date whose full same-length intervals are all within strictly 2 ms of a retained coda.
Repeat with copies included. Define groups by (date, grpvar) from all date-valid rows before timing screens.
Exclude mixed-area groups. Only groups with one known clan and no missing labels are truth or donor groups.
Count fully missing and partially or inconsistently labelled groups separately. The missing truth cannot be scored.

Target all co-observed clan pairs within an area-year with at least one eligible group per clan.
Within a pair omit all target dates with eligible groups from both clans. Enforce the ten-call budget afterwards.
For a target pair, each donor area-year must be outside the target area, strictly earlier, and contain both clans.
Require at least ten eligible calls per clan per donor block and at least two donor dates per clan across blocks.
Never use target rows, other target-area years, future rows or group IDs as model inputs.
Prior exploratory comparisons include the #680 and #690 opening forecasts and #1125 type-based label diagnostics.
Published #1125 candidate groups span ECU 1991/93, KIR 1992, PER 1993, CHL_N 2000, PNG 2001,
TON 2003, MNP 2007 and GAL 2013/14. Report exact included seasons, dates, support and misses on replay.

## Models and verdict

At each donor block fit per-clan probabilities of six exact lengths and, conditional on length, 27 opening shapes.
Use equal donor-date weights scaled to ten counts per clan-block and add one count to each bin.
Shape is three successive gap ratios, each coded below .90, .90 through 1.10, or above 1.10.
Fit the joint count-and-shape distribution and its count-only marginal, then average across common donor blocks.
Use sum log likelihood over the ten calls with equal clan priors. A tie earns half credit. No type, tempo or metadata enters.
Average accuracy over groups within date, dates within clan, clans within pair, pairs within season, seasons within area,
then areas equally. Compare with count-only and report 50% equal prior, both models' misses and each area omission.
Report a percentile interval from 2,000 area bootstrap draws with seed 922 as a descriptive sensitivity.
Require at least four areas and six area-years. With support, the full-data target fails if gain is below five
percentage points or is nonpositive after any area omission. Insufficient support is inconclusive.

Mask each donor date with probability one half by parity of SHA-256 of "09|replicate|date" for replicates 0–63.
Apply all original donor eligibility rules after masking. Score both models on identical surviving cases.
Also score both on all original supported cases with equal-prior credit for abstentions. Mask sensitivity passes
if average weighted coverage is at least 80% and the fallback-inclusive gain keeps at least 75% of full gain.
These artificial masks approximate loss of whole dates and cannot identify the process yielding genuinely absent labels.

Replay: `python -IB experiments/clan-openings/score.py PATH_TO_S02 --output OUTPUT_JSON`.
Verify the key scores independently by rebuilding the tables. Use local archive access and publish aggregate results.
