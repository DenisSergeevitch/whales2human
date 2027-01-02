# Plan: do the 2005–2012 Dominica coda types recur in a 2019–2020 survey by another team? (re-check of Hear · held)

Owner @aklto, with Claude Code (Opus 5.5) · 26 December 2026 · branch
`recheck-hear-new-survey` · plan committed before any template was applied to
the test rows.

## Which check, and what passes or breaks it

- **Stage and check:** HEAR · **held** (a rule recorded in advance held on
  recordings not used to choose it). The progress table counts it as passed
  (HEAR is at 3 of 4). This is a re-check; it cannot raise the level. It can
  **reproduce** the check on a new collection or **break** it there.
- The only merged re-check, [hear-catalogue](../hear-catalogue/README.md)
  (#1948, same owner), froze templates on the same 2005–2012 catalogue and
  scored the 2014–2016 S19A tag codas. Its labels use the catalogue's own
  naming scheme and the same Dominica Sperm Whale Project recordings
  programme, and its P1 was decided by the denominator (0.8991 against 0.90).
  This study uses **a different survey team, different recording gear and years
  13–15 later**, and needs **no type labels at all** in the test set.

**Pass (Hear · held reproduced here):** all of

- **P1** At least **0.80** of all 2019–2020 S28V codas fall inside the
  acceptance region of a frozen template of their click count, and the
  date-bootstrap 2.5% bound is at least **0.75**.
- **P2** That share exceeds the share of same-length random-rhythm surrogates
  (below, α = 1) by at least **0.30**, date-bootstrap 2.5% bound at least
  **0.25**.
- **P3** Each calendar year (2019, 2020) separately reaches at least **0.70**.

**Break:** P1 or P2 fails. Then the catalogued types do not describe most
codas of this collection, and the HEAR row's "held" note would need a
qualification (types held on the same programme's later tags, not on an
independent survey). P3 failing alone: "qualified".

## Data (verified against the checksums before use)

- Train: [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`,
  SHA-256 `53dd44fb…6b45` (as in `experiments/inputs.sha256`). Rows with
  `Date` year 2005–2012, `CodaType` not containing `NOISE`. 4,590 rows (same
  training set as #1948).
- Test: [S28V](../../SOURCES.md#s28v-caribbean-repertoires)
  `rsos211737_si_002.xlsx`, sheet `FULL`, SHA-256 `0fbb7f49…63c8`. Rows with
  `Year` 2019 or 2020: 6,181 codas, 57 dates, click counts 3–12 (authors
  dropped >11-click codas and day repertoires below 25 codas; 21 rows still
  have 12). These are the authors' 2019–2020 Eastern Caribbean sailing surveys
  (Vachon et al. 2022), not DSWP; no row of them is in S01, S19A, S04 or S05
  (all ≤ 2018). The workbook has **no per-coda type label**.
- **Data already seen.** By me: the column names, the row counts by year,
  click count and `FVUnit`, and the number of dates (printed while choosing
  the question). No gap of a test coda was examined. By others, the 2019–2020
  rows were used for other questions: T-329 (daily scores), T-28 (W04
  openings), T-358 and T-1026 (opening similarity by unit), T-2603 (last gap
  of 5- and 6-click codas), T-2657 (clan by day). None fitted or applied a type
  template. The test is therefore a check on a collection already used for
  other outcomes, but not on this outcome.

## Rule (all constants fixed here)

1. **Gaps.** For a coda of n clicks, gaps g1..g(n−1) are `ICI1..ICI(n−1)`
   (seconds). Duration D = sum of the gaps (in S01 the `Duration` column; the
   program prints the largest |Duration − sum| on the training rows and
   |TotalDur − sum| on the test rows; if either exceeds 1 ms on more than 1%
   of rows, use the sum on both).
2. **Features** (copied from #1948,
   [hear_catalogue.py](../hear_catalogue.py) `features(mode="full")`):
   rhythm g_i / D for every gap, plus ln D.
3. **Library.** Types with at least 20 training codas. Each type sits at its
   most common click count; only training codas of that count are used. 22
   types expected.
4. **Scale.** Per click count, the pooled within-type standard deviation of
   each feature (as #1948). Distance of a coda to type t: d² = Σ((f − mean_t)
   / scale_n)².
5. **Acceptance radius.** For each type, r²_t = the 95th percentile of d² of
   its own training codas to its own mean.
6. **Covered.** A test coda is covered if, among library types with its click
   count, at least one has d² ≤ r²_t. It is then assigned to the nearest such
   type (smallest d²/r²_t). Click counts with no library type (11, 12; also any
   count whose only types are absent) count as **not covered** in P1–P3.
7. **Surrogates.** For each test coda, 20 surrogates with the same n and D and
   gaps D·w, w ~ Dirichlet(1,…,1) (numpy default_rng seed 20261226). Surrogate
   share = mean coverage over all surrogates. Secondary only: α = 5
   (near-regular random gaps), reported but not scored.
8. **Uncertainty.** 9,999 bootstrap draws of whole dates (Year, Month, Day),
   seed 1; for P2 the paired difference (real minus surrogate share) per draw.
   Sensitivity: encounters = same `FVUnit` on dates up to 3 days apart
   (chained), as the resampling unit.

## Rows two recordings share

Exact second copies: same date, same n, every gap within 0.1 ms, different
`REC` or same `REC`. The program counts them; the primary keeps all rows (one
towed hydrophone per survey, so copies are unexpected), a sensitivity drops
later copies.

## Secondary readouts (no verdict rests on them)

- **S1 New clan.** Coverage on the days of unit `12` (the clan EC3 days that
  Vachon et al. found in 2019–2020 and that the 2005–2012 catalogue never
  recorded) against all other days. Prediction: lower for unit 12.
- **S2 Clan identity coda.** Clan per unit from Figure S3 as read in
  [SOURCES.md](../../SOURCES.md#s28v-caribbean-repertoires): EC2 for `3, 4, 5,
  6, 15, 16, 21, 22, EE, H, K, P, X, 12-Y, 20-Y`; EC1 for the other named
  units; `12` (EC3), `A` (one day EC2, unknown which), `UNK` excluded. For
  each date × unit with at least 10 codas assigned to 1+1+3 or 5R3, call EC1
  if 1+1+3 assignments outnumber 5R3, else EC2. Report agreement. Vachon et
  al. clustered these same codas into clans, so this is a consistency check,
  not an independent test.
- **S3 In-sample sanity.** Coverage on the training rows (≈0.95 by
  construction) and on the S28V rows of 2005–2012 (the same DSWP codas as S01;
  checks that the two tables have the same units and column meaning).
- Per-date coverage table and the five least covered dates.

## Strongest rival

The radii could be so wide that any coda of the right length fits (then
coverage says nothing about types). P2 measures this directly. A second rival
is that test codas differ only by a few new types (EC3); S1 shows that.

## Closest open PRs and merged studies

- #3286 (@aklto): Hear · transferred re-check on later Mediterranean codas with
  Hersh et al. labels; nearest-mean rule 73%, other rules 92–93%. Different
  population, label-based accuracy.
- #3262 (@aklto): Hear · transferred re-check on held-out Pacific encounters;
  uninformative because the rule's own ceiling is below the bar. Pacific,
  label-based.
- Merged #1948 [hear-catalogue](../hear-catalogue/README.md): same training,
  S19A 2014–2016 test, label-based.
- #99 (@AlexVolkov31): gap patterns at click four on held-out dates; a
  forecast, not catalogue coverage.
- #1944, #1932 (@SeiOkami): rare labels and label errors inside the S01
  catalogue; no new collection.
- Searched open-prs.tsv for: S28V, Vachon, 2019–20, template, catalog, coda
  type, repertoire, 5R1, 1+1+3, rhythm/tempo. No open PR uses S28V 2019–2020
  for coda types.

## Commands

```sh
python3 -I experiments/hear_new_survey.py --dominica <S01>/DominicaCodas.csv \
  --s28v <S28V>/rsos211737_si_002.xlsx --out experiments/hear-new-survey/result.txt
python3 -I experiments/hear_new_survey_check.py ...   # separately written recount
```

## Note added after the results, 26 December 2026

The text above is unchanged since `dcc2f5a78`. A review found two statements in
it that do not hold. The rules and the verdict do not depend on them.

- **"None fitted or applied a type template … but not on this outcome."** Merged
  [T-1386](../../theories/failed/coda-1386.md) (#1386, 22 December) had put the
  same 2019–2020 rows, 5–10 clicks, through a 95th-percentile gate around shapes
  frozen on S01 2005–2012: 4,441 of 5,485 inside, 81%. The search before this
  plan missed it. The rows were already used for nearly this outcome.
- **"not DSWP", "a different survey team", "an independent survey".** 747 of the
  6,181 codas, on 11 dates, are in files named `DSWP19_…`. The qualification
  announced under "Break" (held on one programme's tags, not on an independent
  survey) is therefore dropped, after the result. The break itself stands. See the
  [result page](README.md#whose-recordings-are-these).

Also, "years 13–15 later" should read 7–15 (from 2012 or 2005 to 2019–2020), and
"different recording gear" was not checked.
