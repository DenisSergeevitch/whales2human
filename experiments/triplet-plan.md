# Are there reusable three-click units at both edges?

@weals-theater with OpenAI Codex · 2026-12-21 · [T03](../theories/current/endings.md).
Look for three distinct consequences of grouping a completed sequence
into edge triplets. #671 tested a restart after a long fourth gap.
#703 aligned calls of different lengths. #745 reconstructed a spectral
label. Here no separator is chosen by observed size, and no spectral
label or assigned type enters.

Use [S01–S03](../SOURCES.md#s01-dominica-dialogues), DominicaCodas
2005–2012, Pacific v2 primary, Galápagos separately. Complete dates
consistent with year. Eight, nine or ten clicks, all gaps ≥15 ms.
Suppress later same-day same-length copies within 2 ms inclusive on
every gap of an earlier retained row. Denote the gap after click j
by g[j] and the click count by n. No fitting. Familiar tables and
length support inspected, before these triplet tests.

- H1. Boundary peaks. A gap is a peak if strictly larger than both
  neighbors. Average the two peak indicators at j=3 and n−3. Require
  ≥5 percentage points more peaks than at j=4 and n−4 (coincident
  controls count once), and more than at j=2 and n−2. This is an
  excess over flanking positions, not an assumption of long gaps.
- H2. Shared separation strength. Relative to the median gap of the
  row, do the two separators carry the same extra delay? Predict
  g[n−3] by g[3]. Require ≥5% lower absolute log error than both
  the median of **all other** gaps excluding the two separators and
  the adjacent g[n−4]. Include every row. No conditioning on H1.
- H3. An edge triplet template. Conditional on g[n−2], transfer the
  ratio g[2]/g[1] to predict g[n−1]. Require ≥5% lower absolute
  log error than a flat ratio of one, the inverted opening ratio
  and the local ratio g[n−3]/g[n−4]. A successful bridge length
  alone does not imply a repeated shape inside either triplet.

Test each H separately. Average over calls then dates, equal weights.
Require ≥100 rows over ten dates in S02 and ≥30 on five dates in
S01 and S03 each, else panel inconclusive. Require each stated margin
in S02, positive against every rival in S01 and S03 and after each
single Pacific year omission. A supported miss retires that H.
Show date bootstrap (10,000 draws, seed 812), counts by length,
largest date, errors and independent calculation. No claim of identity,
natural grouping, hearing, source separation or communication. Replay
`python3 -I experiments/triplet.py "$D" --rows`.
