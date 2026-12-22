# Does one tagged whale's coda vowel predict the other tagged whale's next vowel?

Plan · owner unassigned · agent Claude Opus 5.5 · 2026-12-20 · frozen before any vowel outcome was computed

## Question and direction

Beguš et al. ([S58B](../SOURCES.md#s58b-spectral-labels)) labelled the coda
spectrum of each tag wearer as *a* or *i*. Their labels cover only
the **wearer's own** codas (every row in `codamd.csv` has `focal=True`).
On four dates two whales wore tags at the same time. Each whale's
vowel then comes from its own tag, so the caller and the recipient are
assigned independently of any timing or vowel comparison.

**Hypothesis (vowel matching).** At the end of caller A's coda, its
vowel predicts the vowel of recipient B's next coda **beyond B's own
last vowel**. Expected direction: B's next coda is more often *i* after
an *i* from A than after an *a* from A, holding B's previous vowel fixed.

**Strongest rival (shared state).** Both whales drift between
vowels together over minutes because of their shared situation:
depth, behaviour, social context or recording conditions on the
two tags. Matching would then be just as strong when A's coda
comes **after** B's coda (a mirror control), and when A's coda comes from
the same date but minutes away (a decoy control). A second rival is
coda type: the vowel is associated with rhythm type, and B may copy
A's type ([t04 and #135 report no copying on S01 roles](#prior-work-checked)).

## Prior work checked

- #58 (T-58, merged): wearer vowel as a cue for **who** starts next.
  It did not test the recipient's vowel. Here the outcome is B's
  vowel.
- #56 (T-56): predicted the wearer's vowel from the **other voice's
  first gap** (timing). Its other voice had no vowel label. Here
  the cue is the other whale's **vowel**, taken from its own tag.
- #135 and our local `auto-20261220-1544` and `t04-turn-matching`
  results test copying of the **rhythm type** on S01 local roles. Vowel labels
  were not used. #34 and #65 test copying of tempo. #15 and #38 test click count.
- #21, #66, #126 and #19 found codas credited to wearers on two
  tags. That method only serves here to synchronise clocks and to
  exclude disputed credits.
- The S58B coarticulation file covers consecutive codas from **one** focal whale.
  I found no PR or local result that tests vowel-to-vowel prediction
  between two whales.

## Data and units

- [S19A](../SOURCES.md#s19a-retagged-deployment) Assayag et al.
  retagged table: `Tag`, `TagOnTime`, `TsTo`, `Focal`, `nClicks`,
  `ICI*`, `codaNUM2018`. Pairing and history columns are discarded.
- [S58B](../SOURCES.md#s58b-spectral-labels) `codamd.csv` `handv`
  (human label, primary) and `codasp.csv` `autovbycoda` (automatic label,
  sensitivity; `?` = unlabelled). Join on `codanum` = `codaNUM2018`, and
  require S19A `Focal = 1.0`.
- Already seen before freezing: label counts per tag, tag-on
  times, and the cross-tag matched-coda clock offsets below
  (computed from click intervals only). No vowel was paired with
  any other coda.

**Clock.** Absolute time = `TagOnTime` + `TsTo`. For each same-date tag pair,
take every pair of codas with equal `nClicks` ≥ 3 whose gaps all agree
within 2 ms (one coda from each tag). Find the 1 s bin of the time difference that
holds the most matches. The pair's offset is the median difference
within ±1 s of that bin. Require ≥ 5 matches, otherwise exclude the
pair with the reason "no clock". The feasibility scan gave the
following offsets (tag Y minus tag X): 119a/119b −0.16 s, 091a/091b
+9.76 s, 078a/078c +3599.1 s, 090a/090b −3599.7 s. The 106a/b,
100a/b and the 078b pairs had < 5 matches. The median mixes clock offset and
sound travel time in both directions. Travel time is under ~1 s and
is not otherwise modelled.

**Disputed credits.** A focal coda is disputed if a focal coda on
the other tag matches it (same `nClicks` ≥ 3, all gaps within 2 ms) within ±1 s
after offset correction. Disputed codas cannot serve as p, a or b.

**Unit = one B coda b** (focal on tag Y, labelled) on an aligned pair,
with both directions (X→Y and Y→X) scored. Let `end = start + sum(ICI)`.
For each candidate b:

1. a = A's latest focal coda with `a.end < b.start` and `b.start − a.end ≤ 10 s`.
   Otherwise exclude: "no A coda within 10 s".
2. No focal B coda may start in [a.start, b.start) other than b.
   B's codas overlapping a are excluded: "B active during A".
3. p = B's latest focal coda with `p.end ≤ a.start`, `a.start − p.end ≤ 60 s`.
   Otherwise exclude: "no recent B history".
4. p, a and b must each have a label and must not be disputed.
   Otherwise exclude with that reason.
5. Every unit is listed as either kept or excluded for one first-failing reason.
   The counts are reconciled to the number of candidates.

**Prediction time** = a.end on the common clock. p and a have both
finished by then. Coverage: labels and annotation are partial.
A missing next coda or label is **unknown**, never a negative
outcome. The outcome is b's vowel, conditional on b being
annotated and labelled. Nothing is inferred from an absence.

## Score and decision

- **Primary.** Mantel–Haenszel odds ratio for b = *i* versus a = *i*, stratified by
  (date, direction, p's vowel). The 95% CI uses the Robins–Breslow–Greenland variance.
- **Forecast.** Leave one date out. Logistic baseline `b_i ~ 1 + p_i`, update
  `+ a_i`, fit on the other dates (no penalty; add 0.5 pseudo-counts
  via a weak L2 of 0.1 on slopes if separation occurs). Score: Brier
  score on the held-out date, averaging dates with equal weight. Report per date.
- **Controls** (same units, same p, same strata):
  - Mirror: replace a with A's first labelled, undisputed focal coda
    starting after b.end within 10 s. Units without one drop out of this control only.
  - Decoy: replace a with each labelled A coda from the same date
    whose start is 120–600 s away from a.start, averaging the match
    rate. The comparison is the forward match rate versus the decoy match rate.
- **Sensitivity** (reported, not decisive): automatic labels; a gap ≥ 1 s
  between a.end and b.start; drop each date from training **and**
  test, then refit; same-type versus different-type A/B pairs (`codatype`).
- **Support** requires all of the following:
  - at least 30 scored units, with ≥ 5 units on at least 3 dates;
  - MH OR > 1 with a 95% CI above 1;
  - MH OR > 1 on ≥ 3 of the dates that have both a vowels in A;
  - date-averaged LODO Brier saving > 0 and positive on ≥ 3 dates;
  - forward match rate above both the mirror and the decoy rate;
  - the sign kept after dropping any one date and refitting.

  **Fail** if there is enough support but the MH OR is ≤ 1 or the LODO saving is
  ≤ 0. Below the support floor, report an **evidence gap**, with
  the bound the CI allows. If forward matching passes but the mirror
  or decoy is as strong, the result is "consistent with shared state",
  not following.
- Dates: 2014-04-29, 2015-03-19 and 2015-03-31 are S01 development
  dates. 2015-04-01 is one of the six F04 dates, which were spent
  on a different (dive-state) question. All four are scored once
  with this frozen rule. Results are reported both with and without
  2015-04-01.
- Claim limit: the same recordings as other S01-derived work. This is not
  biological replication. Timing association is not causation and not meaning.
