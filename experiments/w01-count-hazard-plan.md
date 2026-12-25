# Does the W01 trigger beat a learned counting and duration clock?

Plan, committed before any model in this file was fitted. Owner @aklto,
agent Claude Code (Claude Opus 5.5). 22 December 2026. Track W01,
Stage 2 (Pattern), check "settled".

## Question

[W01](../discoveries/closing.md) says: in an eligible rapid coda, the
first gap of at least 100 ms ending at click nine or later leaves at most
two more marked clicks. Its comparison matches peers on click number,
elapsed time and opening pace within the same date. [#184](https://github.com/DenisSergeevitch/whales2human/pull/184)
showed that most of the Pacific advantage comes from forecasts at
lengths where a miss is impossible, and the README row says counting
alone explains part of the success. The strongest rival here is a
**listener who counts clicks and tracks elapsed time and recent tempo
without treating the 100 ms gap as special.** Such a listener also
"hears" a long gap through the elapsed time. Does the W01 trigger add
predictive information beyond that listener on dates the listener never
trained on?

## Unit, opportunity and outcome

- Caller: the annotated coda (no caller identity, no listener). The
  annotation is the target, not a verified acoustic stop.
- Eligible codas: exactly the W01 selection in `experiments/closing.py`
  (`numbered_calls`): opening screen on the first eight gaps, the Dominica
  cross-tag duplicate filter, the same seven development dates in S01.
- Opportunity: each click j = 9, 10, ... of an eligible coda, up to and
  including the first W01 trigger click k (or the last click n if W01
  never fires). After the trigger W01 has decided; later clicks are not
  scored. Both models are scored on exactly the same opportunities.
- Outcome at click j: Y = 1 if n − j ≤ 2 (W01's inclusive zero-to-two target).
- Prediction time: just after click j. All features use only gaps ending
  at or before click j.

## Models (logistic, ridge 1.0 on training-standardised features, free intercept)

Gaps are zero-based g[0..n−2]; the gap ending at click j is g[j−2].

- **R1 counting clock**: one-hot click-number bins {10, 11, 12, 13–15, ≥16}
  (9 is the reference), log opening pace (W01's median), log elapsed time
  through click j−1, log of the gap ending at click j−1, log mean of the
  three gaps ending at clicks j−3..j−1.
- **R2 counting + duration (primary rival)**: R1 plus log elapsed time
  through click j. This includes the current gap only through the total.
- **W (W01 added)**: R2 plus the indicator that the gap ending at click j
  is at least 100 ms.
- **C (diagnostic only)**: R2 plus log of the gap ending at click j. If C
  beats W, the 100 ms threshold is not special; that never rescues W.

Fit with Newton–Raphson to convergence. Standardisation and coefficients
come from training groups only.

## Splits

- **A. Transfer**: train on S01 Dominica development (the W01 seven
  dates); test on all eligible S02 Pacific codas.
- **B. Pacific leave-one-year-out**: for every S02 year, train on all
  other S02 years and test that year. All dates of a year stay together.
- **C. Secondary**: train on S01 + S02, test on S03 Galápagos 2023 (no
  calendar date shared with S02; same ocean, so not a clean population
  transfer).

## Score and decision

Loss per coda = sum over its opportunities of −log2 p(Y). Average codas
within a recording date, then dates equally. Gain = loss(R2) − loss(W);
positive favours W01. Uncertainty: 9,999 bootstrap resamples of test
dates (NumPy default_rng seed 20261222), omit-one-date range, dates
won/tied/lost, and omission of two blocks that #46 showed dominate the
W01 Pacific advantage: Galápagos 2013 and Ogasawara 2007–2008.

- **PASS** (counting + duration does not explain W01): in both A and B,
  gain > 0, bootstrap 2.5% bound > 0, gain > 0 after omitting any single
  date and each of the two blocks, and gain ≥ 1% of the R2 loss.
- **FAIL** (the rival listener matches W01): gain ≤ 0 in A or in B.
- **INCONCLUSIVE** otherwise.
- S03 is reported, never decisive.

A PASS would remove counting and duration as a full explanation on these
archives. It would not rule out the other strong rival, a consistent
annotation rule that cuts codas at long gaps (T03), so this plan does not
by itself move the progress bar to "settled". A FAIL leaves W01 as a
transferred forecast and qualifies its README row.

## Data and what was already seen

[S01](../SOURCES.md#s01-dominica-dialogues) `sperm-whale-dialogues.csv`,
[S02](../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` v2 and
[S03](../SOURCES.md#s03-galapagos-codas), checked against
`experiments/inputs.sha256`. All three were used to build and transfer
W01; their W01 outcomes, the matched-peer scores, the #184 length split and
the #46 clan split are known to me. **This is exploratory with respect to
the data**: a new rival on reused recordings, not a replication. The
model, the features, the ridge value and the decision rule above were
written before any fit. Recording date is the grouping proxy; repeated
animals across dates cannot be excluded. Dominica tags on one date stay
together (W01 already removes near-identical cross-tag copies).

Also checked for coverage only: [S782M](../SOURCES.md#s782m-mediterranean-dialects)
lists at most nine gaps (ten clicks) and S28V at most twelve clicks, so
the W01 target (≤2 more after click nine or later) can almost never miss
there; neither is scored.

## Closest open PRs

- [#184](https://github.com/DenisSergeevitch/whales2human/pull/184): splits matched forecasts by eventual length; retrospective. Here the rival is a live, trained listener scored on every opportunity.
- [#154](https://github.com/DenisSergeevitch/whales2human/pull/154): threshold, start click and allowance sensitivity of the matched comparison. No learned rival.
- [#93](https://github.com/DenisSergeevitch/whales2human/pull/93) and [#1029](https://github.com/DenisSergeevitch/whales2human/pull/1029): structural ceiling and a catalogue capped at ten clicks. The S782M/S28V coverage note above is the same kind of check on other catalogues.
- [#206](https://github.com/DenisSergeevitch/whales2human/pull/206): does the slowdown track annotation batch or clan.
- Merged [advance-warning](../theories/failed/advance-warning.md) (#223) used a count-only alarm for the stricter one-or-two-clicks-before target, not the W01 inclusive target with duration and tempo.
