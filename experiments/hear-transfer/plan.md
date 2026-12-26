# Plan: do Pacific coda types hold on encounters the rule never saw? (re-check of Hear · transferred)

Owner @aklto, with Claude Code (Opus 5.5). Written 2026-12-23 before any score
of the split below was run. Branch `recheck-hear-transfer`.

## Which check this re-tests, and what would break it

The [progress table](../../README.md) counts **Hear** at 3 of 4. The
**transferred** step rests on "published catalogues sort codas by rhythm and
tempo in Caribbean and Pacific recordings": the rhythm-and-tempo typing that
held on later Dominica recordings also works in an independent population, the
Pacific [S02](../../SOURCES.md#s02-pacific-codas) archive. No independent
re-check of **transferred** is on record. LOG.md, DISCOVERY_REVIEWS.md and the
open PRs were searched for catalogue, transferred, coda type, classif, tempo,
held-out encounters and S02 types. The merged
[Hear · held re-check](../hear-catalogue/README.md) (#1948) re-tested **held** on Dominica
tags. Its exploratory Pacific line (train ≤ 1999, test ≥ 2000) scored 0.7376
and was named there as "a lead for a planned re-check of Hear · transferred,
not a result about it". This is that planned re-check.

The question: if the same rhythm-and-tempo rule is trained on some Pacific
encounters, does it sort codas from **other encounters** into the published
S02 types at the bar the Caribbean held check used?

- **Breaks it (BROKEN):** pooled accuracy over all held-out labelled codas
  < 0.80, or the gain over click count has a bootstrap 2.5th percentile ≤ 0.
  That would mean the Pacific types are not recovered from rhythm and tempo on
  unseen encounters at the Caribbean bar. The re-check would then affect the
  **Hear** row: transferred would drop and Hear would go from 3 to 2 of 4,
  subject to the maintainer.
- **Confirms it (CONFIRMED):** P1–P4 below all pass. Hear stays at 3 of 4.
  A re-check cannot pass a new check. **settled** is not tested here.
- **QUALIFIED** otherwise. If only P3 fails, the rhythm part transferred and
  the tempo part did not, and the Hear status text should drop "and tempo" for
  the Pacific.

## Closest open PRs and how this differs

- #1959 (T-1709): whether the year-only 1992 block affects Pacific "accent"
  (clan-marking) transfer. Clan identification, not type recovery.
- #1719 (T-1298): whether Pacific coda tempo follows clan or area. Tempo
  regression; it uses the type labels as given.
- #1682 (T-1682): whether marking errors explain rare Pacific types. It checks
  click counts of rare types, not template agreement on unseen encounters.
- #1932 (T-1754), #1944 (T-1944): catalogue errors and rare Dominica labels
  against truncation. Dominica, not Pacific type transfer.
- #1982 (T-1982): catalogue metadata against coda acoustics for Dominica unit
  labels. Units, not types.
- Merged T-852 ([gap-covariance](../../theories/failed/gap-covariance.md)):
  about 62% agreement for five-click Pacific types outside the training area
  and years. Five-click types only, covariance models, not framed as Hear.
- Merged #1948: the Caribbean held re-check. Same rule, used here unchanged
  (copied below), so results are comparable. Its year split mixed clan shift
  with type recovery, because S02 clans are confounded with years (#1594).
  The primary split here keeps every clan in training.

Closest result and shared encounters: #1948's Pacific line uses the same S02
rows. Every S02 encounter is shared with it, with T-852 and with the W01 Pacific
sample. Types have never been the outcome of a planned test on S02. What would
separate the explanations: if types are real rhythm-and-tempo categories,
agreement on interleaved unseen encounters should be high and similar across
clans. If the earlier 0.74 came from new years bringing new clans or drift,
the interleaved split should recover much more. If the labels only partition
a continuum, the margin share (below) should be large.

## Data

- [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv`, SHA-256
  `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
  (matches `experiments/inputs.sha256`). 24,237 rows, 23,429 with
  `coda_type`. Only labelled rows are used.
- Already seen before this plan: row, type, area, clan, date and `grpvar`
  counts (256 labelled dates, 251 `grpvar`, 36 rows with a year-only date
  `1992`). Also #1948's year-split result: 0.7376 on 10,544 library-label
  codas, with its by-year and by-clan figures. No score of the split below has
  been computed. The year split (S2) is therefore a **reproduction**, not a
  test.

## Unit and split (frozen here)

Unit of independence: an **encounter block**.

1. Rows with a full date (`YYYY-MM-DD`): within each `loc`, sort the unique
   dates. Start a new block when a date is more than 3 days after the previous
   date of that `loc`. Dates ≤ 3 days apart are chained into one block. This
   keeps likely re-sightings of one group together.
2. Rows with a year-only date: one block per (`loc`, year).
3. Any `grpvar` whose rows fall in two blocks joins those blocks (union).
4. Sort blocks by (earliest date, `loc`), with a year-only block placed at
   January 1 of its year. Fold = block index mod 5 (folds 0–4). Interleaving
   puts every period, and so every clan, into training.

For each fold, train on the other four folds and score the held-out fold.
Every labelled coda is scored exactly once.

## Rule (copied unchanged from the [#1948 plan](../hear-catalogue/plan.md#rule-frozen-here))

- Library: training `coda_type` values with ≥ 20 training codas. Each type has
  one click count, the mode of `nclicks` among its training codas.
- Features for a coda with n clicks: rhythm = ICI_i / duration for
  i = 1..n−1, tempo = log(duration). `duration` is the S02 column. It equals
  the sum of the ICIs.
- Candidates: library types with the same n. If none, the coda is
  **abstained** and scored wrong.
- Template = training mean of each feature per type. Scale = pooled
  within-type SD per feature per click count (training only):
  sqrt(Σ over types and codas of (x − type mean)² / (N − K)), floored at 1e-9.
  Assign the candidate with the smallest sum of standardized squared
  distances (equal priors).
- **Count-only baseline:** the library type with the most training codas for
  that n.
- **Rhythm-only** (drops log duration) and **tempo-only** (log duration only).

## Scores and verdict

Primary accuracy = correct / **all** held-out labelled codas. Codas whose label
is not in that fold's library count as misses. This avoids the denominator
issue the #1948 review found. Library-label accuracy is also reported.
Interval: 9,999 bootstrap resamples of blocks (seed 1). Each resample redraws
blocks with replacement and recomputes the pooled ratio.

1. **P1** accuracy ≥ 0.90, 2.5th percentile ≥ 0.85.
2. **P2** accuracy − count-only ≥ 0.10, 2.5th percentile > 0.
3. **P3 (tempo)** full rule − rhythm-only ≥ 0.02, 2.5th percentile > 0.
4. **P4** every clan group (REG, SH, FP, PALI, PO, RI, SI, and rows with no
   clan as one group) with ≥ 500 held-out codas reaches ≥ 0.80.

Also reported: counts at coda, block, date and area level. Abstentions and
out-of-library misses per fold. The 10 largest confusions. Per-fold
accuracy. Accuracy without the largest block. The **margin share**: the
fraction of codas whose nearest/second-nearest distance ratio is > 0.8, as a
look at the continuum rival. It is descriptive only.

## Secondary (do not decide the verdict)

- **S1 leave-one-area-out:** for each `loc`, train on every other `loc` and
  score that area's codas. Report pooled and per-area accuracy. This is
  stricter, because an area may hold a clan found nowhere else.
- **S2 year split (reproduction):** train ≤ 1999, test ≥ 2000. Report
  library-label accuracy, which should reproduce 0.7376, and all-codas
  accuracy.

## Strongest rival and what this cannot exclude

S02 `coda_type` labels come from one clustering of the whole archive
(Hersh et al.). Training and test labels are therefore made by one procedure
on the same feature space. Agreement measures whether that partition is
reproducible from unseen encounters. It cannot show that the categories exist
in the sound rather than being cuts of a continuum. Labels made blind to the
clustering would be needed for that, and that is a **settled** question. The
margin share is reported to describe the continuum rival, not to settle it.
Because the block rule is a proxy, encounters with the same group on dates
more than 3 days apart can still land in different folds. S1 is the
sensitivity check for that.

## Commands (planned)

```sh
python3 -I experiments/hear_transfer.py $D/pacific_coda_data.csv
python3 -I experiments/hear_transfer_recount.py $D/pacific_coda_data.csv
```

The second is a separately written recount of the blocks, folds, P1–P4 and the
verdict, including the bootstrap.
