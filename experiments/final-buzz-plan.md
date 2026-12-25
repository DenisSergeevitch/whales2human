# Is this B’s last minute with a buzz start?

@Oyshoboy with Codex · exploratory extension of [T01](../theories/current/dive-intention.md).
I read earlier scores including #179 and #522 and inspected schema, no new targets.
Unlike #522 (depth conditional on a later mark), #175/#363 (fixed gap),
#498 (ascent) or #553 (surface duration), follow every marked minute to
a shallow boundary. A shared patch running out could make A's lull
predict B stopping. Synchronized dive phase could explain everything.

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), pinned as there,
both directions of 241a/b, 244a/245a, 255b/c, 259a/b. Exclude duplicate
deployments 248/250. Keep both directions and all dates per pair together.
Require consecutive 60 s grid, baseline mask and finite first depths on
every used boundary, explicit binary BUZZ_pres on each used interval.

At B boundary i after a marked bin, require depth >=100 m and a known
last <=10 m boundary s at least five minutes ago. Require coverage
from s and finite fluken last five bins. Take latest A boundary j at
least 60 s earlier (fractional UTC). Require ten complete prior bins
and finite last five fluken. Lull = mark in first three of last five
then two zeros. Other histories stay eligible. Predict increased chance
of no further B mark from i up to but excluding first subsequent <=10 m
boundary. Require complete coverage to that boundary even for negatives.
Censor on gaps or end. No inference about unmarked clicks.

Fit logistic regression leaving one pair out. Equal rows in training,
training mean and population SD (constant divisor one if zero), summed
negative log likelihood plus half sum squared slopes, free intercept.
B features are age i-s, depth, one and five minute signed depth changes
(end minus start), positive part of ascent over one minute, depth lost
from maximum since s, latest and five-bin mean strokes, previous four
mark count and total marks since s through i-1. Shared baseline adds
A depth, one and five minute changes, latest and mean five strokes,
last five mark count and absolute depth separation. Add lull alone.
Decoy adds same indicator five minutes older instead to shared baseline,
keeping local rhythms. Also refit with A cutoff 120 s and separately
evaluate primary predictions when B rose <10 m last minute.

Average minute Brier within pair then equally across pairs. Require
>=20 cases and >=2 finals per pair, >=20 lulls overall including >=3
finals, both classes each training set or inconclusive. Retire if
gain over shared <.001 or fewer than three pair gains or mean fitted
lull slope nonpositive. Otherwise require positive gains over B and
decoy, every deletion of one test pair vs shared, older cutoff and
restricted slice vs corresponding shared (all pairs represented) or
inconclusive. Show deployment range, pooled class errors at >=.5,
all case probabilities and misses, exclusions and independent scores.
No further tuning. Run python -I experiments/final_buzz.py DIR with
Supplementary_data.Rdata and rdata 1.1.0.
