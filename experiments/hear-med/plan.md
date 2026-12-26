# Plan: do rhythm-and-tempo coda types hold in the Mediterranean? (re-check of Hear · transferred)

Owner @aklto, with Claude Code (Opus 5.5). Written 2026-12-25 before any
classification was run. Branch `recheck-hear-med`.

## Which check this re-tests

The [progress table](../../README.md) counts **Hear** at 3 of 4. The
**transferred** step rests on published catalogues sorting codas by rhythm and
tempo in a second population, the Pacific ([S02](../../SOURCES.md#s02-pacific-codas)).
The merged re-check [#1948](https://github.com/DenisSergeevitch/whales2human/pull/1948)
([page](../hear-catalogue/README.md)) re-tested only **held**, on Dominica,
and asked for "type labels made blind to the catalogue on independent dates".
An earlier run of this owner (branch `recheck-hear-transfer`, claimed
2026-12-23, not public) re-tests **transferred** on the same S02 rows with
interleaved folds. No re-check of transferred on a collection other than S02
is on record in LOG.md, DISCOVERY_REVIEWS.md or the open PRs (searched
2026-12-25 for catalogue, coda type, codatype, codamax, Mediterranean, S782M,
Balearic, Greece, dialect, template, transferred, held).

The question: in a **third population**, Mediterranean sperm whales, labelled
by a **different team with a different method** (Hersh et al. 2026,
model-based `codatype`; [S782M](../../SOURCES.md#s782m-mediterranean-dialects)),
does the same recipe that re-checked Hear held — rhythm-and-tempo templates
frozen on earlier recordings — assign the published types of later, disjoint
visits?

Stage and check: **Hear · transferred** (re-check). This study cannot pass a
new check; the stage is already at transferred. It can confirm, qualify or
break the generality of the transferred step. A **break** would not withdraw
the Pacific result, but the Hear status text ("sort codas by rhythm and tempo
in Caribbean and Pacific recordings") could no longer be read as a property of
sperm whale codas in general, and I would flag the Hear row for the maintainer.

### Closest open PRs (none assigns Mediterranean types from templates)

- #2850 (lebedevilya): raw closing-gap scaling against opening tempo on S782M
  and S03. Uses the same file for a timing law, not type assignment.
- #3043, #3052, #2378 (SeiOkami): five-to-six closing gaps across Mediterranean
  files; millisecond rounding of the fixed-ms score; Balearic pace ranking.
  Timing audits on S782M with types taken as given.
- #2931, #2984 (kviz781): duration variability and lag-1 tempo persistence
  across three oceans, using `codacontam == clean`. Types taken as given.
- #2983 (kviz781): interior vs edge variability by type. Types as given.
- #2333 (alitsvin): rhythm misassigned 27 of 61 first appearances of a familiar
  coda type (Dominica). Closest in spirit (rhythm-based assignment) but
  Caribbean, first appearances only.
- Claim `slowdown-heldout-catalogues` (pattern-settle lane, this run) uses
  S782M for a stopping model, not types.

## Data (public, used outside the repository)

[S782M](../../SOURCES.md#s782m-mediterranean-dialects) `mediterranean_codas.csv`,
SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
(verified 2026-12-25, matches the ledger). 5,291 rows, areas `BAL` (Balearic)
and `HEL` (Hellenic), years 2003–2021. Columns used: `loc`, `year`, `date`,
`grpvar`, `file`, `nclicks`, `duration`, `ICI1`–`ICI9`, `codatype`,
`codacontam`, `codamax`.

Already seen before this plan: year × area counts, the `codatype` × `nclicks`
table (40 types; every type has a single click count; 3 to 10 clicks),
`codacontam` counts (4,879 clean, 412 contam), the summary of `codamax`
(median 0.92), dialect counts, and, from [T-1925](../../theories/failed/tempo-repeats.md),
that 38 rows are duplicate copies and one has an invalid interval. No
accuracy of any rule below has been computed on this file.

## Exclusions (fixed here)

1. A row is **invalid** if any of `ICI1`..`ICI(n−1)` is ≤ 0 or missing
   (n = `nclicks`). Excluded and listed.
2. **Duplicate copy**: same `loc`, `date`, `file`, `nclicks` and all n−1 ICIs
   equal to the printed precision. Keep the first in file order. Excluded and
   counted.
3. Nothing else is excluded in the primary. `contam` rows stay (sensitivity
   below).

## Split

- **Primary (time):** train = rows with `year` ≤ 2009 (both areas); test =
  rows with `year` ≥ 2013 (both areas). There are no rows from 2010–2012, so
  every test visit is at least four years after any training visit.
- **Secondary (area, leave-one-area-out):** train BAL → test HEL, and train
  HEL → test BAL, all years. A dialect shift is expected between areas
  (the source's `dialectname`), so this is a harder, descriptive check and
  does not decide the verdict.
- **Cluster for uncertainty:** recording date within area (`loc` + `date`).
  Every view of a visit stays in its date cluster.

## Rule (copied from #1948's frozen plan, [plan](../hear-catalogue/plan.md#rule-frozen-here))

- Library: training `codatype` values with ≥ 20 training codas. (No `NOISE`
  label exists in this file.) Each type's click count is the mode of its
  training rows.
- Features for a coda with n clicks: rhythm = ICI_i / D for i = 1..n−1, and
  tempo = log(D), where **D = sum of ICI_1..ICI_(n−1)**. (Departure from
  #1948, which used the published `Duration` column: here D is computed from
  the intervals so that every feature comes from the same numbers. Sensitivity
  with the published `duration` column is reported.)
- Candidates: library types with the same n. If none, the coda is
  **abstained**: counted, reported and scored wrong in the primary.
- Template = training mean of each feature per type. Scale = pooled
  within-type SD per feature, per click count, training rows only. Assign the
  candidate with the smallest standardized squared distance (equal priors).
- **Count-only baseline:** the most frequent training type for that n
  (abstain if none).
- **Rhythm-only** (drops tempo) and **tempo-only** (log D only) variants.

## Scores and verdict

Accuracy = share of test codas whose assigned type equals the published
`codatype`. Interval: 9,999 bootstrap resamples of test date clusters
(seed 1), percentile. Report counts at coda, date-cluster, visit (`grpvar`)
and area level, every abstention, and the largest confusions.

1. **P1** accuracy ≥ 0.90, bootstrap 2.5th percentile ≥ 0.85.
2. **P2** accuracy minus count-only ≥ 0.10, 2.5th percentile > 0.
3. **P3 (tempo)**: full rule minus rhythm-only ≥ 0.02 with 2.5th percentile
   > 0, **or**, if the training library has no pair of same-n types whose
   rhythm templates differ by less than 0.02 in every rhythm feature, P3 is
   reported as "not applicable" and does not count against the verdict. (This
   replaces #1948's named tempo families, which are Caribbean names that do not
   exist in this catalogue.)
4. **P4** every test date cluster with ≥ 30 eligible codas reaches ≥ 0.80.

- **CONFIRMED** (Hear · transferred generalises to a third population): P1,
  P2, P3 (or not applicable) and P4.
- **BROKEN**: accuracy < 0.80, or the P2 lower bound ≤ 0.
- **QUALIFIED**: otherwise. If only P3 fails, the rhythm part held and the
  tempo split did not.

What would break the check in this population: test accuracy below 0.80 on
later visits, or no reliable gain over click count.

## Sensitivities (descriptive, do not decide the verdict)

- S1 clean rows only (`codacontam == clean`) in train and test.
- S2 test rows with `codamax` ≥ 0.90 only (labels the source model is sure of).
- S3 the published `duration` column for D.
- S4 leave-one-area-out (above).
- S5 nearest-versus-second distance ratio: share of test codas with ratio
  > 0.8 (continuum diagnostic, as in #1948).

## Strongest rival and what this cannot exclude

The labels are the output of a statistical model fitted by the source authors
to the intervals of **all** years together, including the test years. The
template rule may therefore recover the model's partition of the same numbers
rather than categories the whales make; and the test years helped place the
category boundaries. Agreement then measures that a partition of rhythm and
tempo is **stable across years** in a second labelling method, not that the
types are perceived by whales. This is the same rival #1948 named, now with a
labelling team and method independent of the Caribbean catalogue. Neither
rival is settled here; the check under test is transferred, not settled. A
second rival is a continuum cut at fixed places (S5 looks at it). Annotation
coverage is not at issue: only annotated codas are scored.

## Commands (planned)

```sh
python3 -I experiments/hear_med.py --codas <data>/S782M/mediterranean_codas.csv
python3 -I experiments/hear_med_check.py <data>/S782M/mediterranean_codas.csv
```

The second is a separately written recount of the exclusions, P1–P4 and the
verdict for the primary split, and of the area split.
