# Pre-registered plan: Contamination, confidence, weighting, and dialect-LOO audit of T-1882 (Mediterranean file-tempo rank agreement)

@lebedevilya · 25 December 2026 · pre-registered audit (exploratory reuse of S782M)

## 1. Research question and motivation

[T-1882](../../theories/current/file-tempo.md) reported that within a Mediterranean sperm whale visit (`S782M`), two audio files sharing at least two coda types ranked faster vs slower in the same direction **64.35%** of the time when dates were weighted equally (`57` dates, `308` file pairs, `1,153` type-pair comparisons), **59.17%** when restricted to type pairs of different click counts (`47` dates, `174` file pairs, `690` comparisons), and **53.51%** when pooling all primary comparisons without date weighting.

However, `T-1882` did not filter `S782M` for acoustic contamination (`codacontam`), coda-type classification confidence (`codamax`), or dialect homogeneity (`BAL` vs `HEL`), nor did it test the equal-date and pooled agreement metrics against an exact within-`(visit, codatype)` file-label permutation null that preserves each visit's file-pair graph and per-type median distribution. Subsequent Mediterranean audits (notably [T-2168](../../theories/current/med-asymmetry.md)) showed that unscreened `S782M` rows include contaminated codas and low-confidence type assignments (`codamax < 0.80`) that can drive apparent cross-file patterns.

This pre-registered audit tests whether `T-1882`'s within-visit file-tempo rank agreement survives strict contamination, confidence (`T-2168` gate), dialect leave-one-out (`BAL` vs `HEL`), click-count guard, and exact permutation-null controls.

## 2. Frozen dataset and integrity check

- Source: [S782M](../../SOURCES.md#s782m-mediterranean-dialects) — Hersh, Alexiadou, Brotons, Cerdà, Pirotta, Frantzis and Rendell (2026), Balearic and Hellenic survey teams, OSF W39RM analysed codas, CC BY-SA 4.0.
- External file: `$D/S782M/data_MedSpermWhales_AnalysedCodas.csv` (also referenced as `$D/S782M/med.csv`).
- Frozen SHA-256: `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- Both `score.py` and `check.py` MUST verify this exact SHA-256 byte-for-byte before parsing. No source rows are redistributed in Git.

## 3. Baseline pipeline (exact reproduction of T-1882)

Before applying any audit gate, rows pass the exact `T-1882` eligibility and deduplication pipeline:

1. Parse `nclicks` as integer; retain `3 <= nclicks <= 10`.
2. Parse `(year, month, day)` as a valid calendar `date`.
3. Require non-empty `loc`, `grpvar`, `file`, and `codatype`.
4. Parse `ICI1 .. ICI_{nclicks-1}` in exact arithmetic (`Decimal` in `score.py`; exact integer nanoseconds via `Fraction` in `check.py`); require all intervals finite and strictly positive (`> 0`).
5. Group valid rows by `(date, loc, ici_tuple)`. Drop **all** copies of any exact ICI vector appearing more than once on the same date and area (`len(group) == 1` retained).
6. For each retained call, define `visit = (date, loc, grpvar)`, `label = (codatype, nclicks)`, and `span = sum(ici_tuple)`.

For any subset/gate defined in Section 4:
- Compute per-`(visit, file, label)` median span (exact average of the two middle values when even; single call suffices).
- For each unordered pair of distinct files `(f1, f2)` within each `visit`, identify all shared labels `L = sorted(keys(f1) & keys(f2))`.
- For each unordered pair of distinct shared labels `(u, v)` in `L` (and requiring `u.nclicks != v.nclicks` for different-click-count rows):
  - `d(u) = sign(median(f1, u) - median(f2, u))` in `{-1, 0, +1}`
  - `d(v) = sign(median(f1, v) - median(f2, v))` in `{-1, 0, +1}`
  - `score(u, v) = (1 + d(u) * d(v)) / 2` (`1.0` agree, `0.0` opposite, `0.5` tie).
- **Equal-date mean agreement**: average `score(u, v)` over eligible `(u, v)` pairs per file pair, average file-pair means per calendar `date`, then average date means equally across all contributing dates.
- **Pooled agreement**: `sum(score(u, v)) / count(u, v)` across all eligible `(visit, f1, f2, u, v)` comparisons.
- **Leave-one-date-out (LODO) range**: minimum and maximum equal-date mean when omitting each single contributing date (when `dates >= 2`).
- **Date bootstrap 95% CI**: `10,000` resamples of contributing dates with replacement using `random.Random(1882)` (`randrange`), reporting the 250th and 9,750th sorted means (exact `T-1882` method).

Baseline reproduction check (`BASELINE_UNFILTERED`):
- Main (all shared types): `57` dates, `308` file pairs, `1,153` type pairs (`616` agree / `535` opposite / `2` tie), equal-date `64.35%` (`0.64349871`), pooled `53.51%` (`617 / 1153`).
- Guard (different click counts): `47` dates, `174` file pairs, `690` type pairs (`378` agree / `312` opposite / `0` tie), equal-date `59.17%` (`0.59165757`), pooled `54.78%` (`378 / 690`).

## 4. Pre-registered gates and subsets

All gates are applied to the valid, deduplicated `T-1882` call table (step 5 above) before forming file medians and pairs:

1. `BASELINE_UNFILTERED` — no additional filter (all shared types; exact `T-1882` main).
2. `BASELINE_UNFILTERED_DIFF_CLICKS` — no additional filter, restricted to `u.nclicks != v.nclicks` (exact `T-1882` guard).
3. `CLEAN_ONLY` — `codacontam.strip().lower() == "clean"` (all shared types).
4. `CONF80_ONLY` — finite numeric `codamax >= 0.80` (all shared types).
5. `CLEAN_AND_CONF80` (**PRIMARY GATE**, exact `T-2168` gate) — `codacontam.strip().lower() == "clean"` AND `codamax >= 0.80` (all shared types).
6. `CLEAN_AND_CONF80_DIFF_CLICKS` — `CLEAN_AND_CONF80` restricted to `u.nclicks != v.nclicks`.
7. `BAL_CLEAN_CONF80` — `CLEAN_AND_CONF80` restricted to `loc == "BAL"` (Balearic only; Hellenic left out).
8. `HEL_CLEAN_CONF80` — `CLEAN_AND_CONF80` restricted to `loc == "HEL"` (Hellenic only; Balearic left out).

## 5. Exact within-`(visit, codatype)` file-label permutation null

To test whether observed agreement exceeds what arises from the visit/file-pair topology and arbitrary within-type file differences without cross-type tempo alignment:

- For each subset above, construct the map `(visit, label) -> sorted list of (file, median_span)` where `label = (codatype, nclicks)`.
- Perform `B = 1000` independent permutations using Python stdlib `random.Random(20261225)` (reset per subset in the exact order listed in Section 4).
- In each draw, iterate over `(visit, label)` in sorted order; copy the list of `median_span` values for the files present in that `(visit, label)` cell (sorted by `file`), apply `rng.shuffle(medians)` in place, and reassign the shuffled medians to those files.
- This preserves the exact set of visits, dates, files, file pairs, shared labels, and within-`(visit, label)` median distributions (including exact ties), while breaking any cross-type alignment across files within a visit.
- Recompute both the **equal-date mean agreement** and the **pooled agreement** on every draw.
- Report the null mean, null standard deviation, null 95th percentile, and exact one-sided permutation p-value `p = (1 + count(null >= obs)) / (B + 1)` for both equal-date and pooled agreement.

## 6. Pre-registered verdict rule

Evaluated strictly on the primary gate `CLEAN_AND_CONF80` and its companion dialect/click-count rows:

- **`SURVIVES_STRICT_GATES`** if and only if ALL four conditions hold:
  1. `CLEAN_AND_CONF80` has `dates >= 10`, equal-date agreement `>= 0.55`, equal-date permutation `p < 0.05`, and leave-one-date-out minimum `> 0.50`.
  2. `CLEAN_AND_CONF80` has pooled agreement `> 0.50` and pooled permutation `p < 0.05`.
  3. `CLEAN_AND_CONF80_DIFF_CLICKS` has `dates >= 5`, equal-date agreement `> 0.50`, and equal-date permutation `p < 0.05`.
  4. Dialect leave-one-out replication: BOTH `BAL_CLEAN_CONF80` and `HEL_CLEAN_CONF80` have `dates >= 5` and equal-date agreement `> 0.50`.

- **`COLLAPSES_UNDER_GATES`** if ANY of the following holds:
  1. `CLEAN_AND_CONF80` has `dates < 10` (insufficient support under strict gates); OR
  2. `CLEAN_AND_CONF80` has equal-date agreement `<= 0.50`; OR
  3. `CLEAN_AND_CONF80` has equal-date agreement `< 0.55` AND equal-date permutation `p >= 0.05` AND pooled permutation `p >= 0.05`.

- **`PARTIAL_DIALECT_OR_WEIGHT`** otherwise (the effect does not collapse completely under `CLEAN_AND_CONF80`, but fails one or more of the four strict survival criteria—e.g. depends on equal-date weighting, fails the different-click-count guard, or holds in only one dialect).

Report placement:
- `COLLAPSES_UNDER_GATES` -> `theories/failed/file-tempo-contamination-audit.md`
- `SURVIVES_STRICT_GATES` or `PARTIAL_DIALECT_OR_WEIGHT` -> `theories/current/file-tempo-contamination-audit.md`

## 7. Planned verification and replay

- `experiments/file-tempo-contamination-audit/score.py`: Python 3.11+ stdlib-only scorer reading the pinned CSV, verifying SHA-256, computing all 8 subsets + 1,000-draw permutation nulls + verdict, and writing `results.json`.
- `experiments/file-tempo-contamination-audit/check.py`: Independent Python 3.11+ stdlib-only verifier with **zero imports from `score.py`**, using integer nanosecond (`Fraction`) arithmetic and reversed traversal (label pairs first, then shared files), asserting exact match against `results.json` and printing `CHECK PASS`.
- Report generated programmatically from `results.json`.

```sh
python3 -I experiments/file-tempo-contamination-audit/score.py "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --json-out experiments/file-tempo-contamination-audit/results.json
python3 -I experiments/file-tempo-contamination-audit/check.py "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --results experiments/file-tempo-contamination-audit/results.json
```
