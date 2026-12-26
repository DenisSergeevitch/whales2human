# Information available for a vocal-choice test

[Result](study.md) · [Local plan and later challenges](plan.md) ·
[Odds proof](bounds.md) · [Blind audit](followup.md) ·
[Expected integer results](expected.json)

Exploratory design work on reused annotations. The central outputs are
necessary **counts for particular experiments**. A count check can
exclude a proposed design for a specified alternative. A high count
does not validate that design. No held-out answers are required.

## Start with a blinded count

If the steward permits release of a fixed upper count on distinct
informative binary targets, try the standard-library-only filter.

```sh
python3 -ISB experiments/choice-information/gate.py 433
```

Replace 433 only with an approved cap. Count each physical response once.
A cap on all eligible opportunities is safe if there is at most one
response per opportunity. An expected sample size or the observed total
on an adaptively selected path does not supply a hard cap. Use the
relevant row only. The model of uncertain visibility assumes independent
responses with **known** starts. A fixed run of silence is not a known
response. The cap concerns the analytic benchmark only. Apply the
[family rule](../../tools/listener-family.md) separately.

## Repeat the calculation

Tested locally with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, xlrd 2.0.2,
Apple Clang 17 with C++17 and unsigned 128-bit integers, and the
[Lean 4.33.1 release](https://github.com/leanprover/lean4/releases/tag/v4.33.1)
at `819816b2e0a3`, using `Std`. The Python drivers run without writing
into the source tree. Choose a new output directory. The only compiled
programs are the three short C++ files here, compiled into a temporary
directory, and the four Lean modules in another temporary directory.
There are no network calls. Run from the repository root.

```sh
study=experiments/choice-information
sdk=/path/to/lean-4.33.1/bin
python3 -IB "$study/test_controls.py" "$sdk"
python3 -IB "$study/replay.py" run --data /path/to/data --lean-bin "$sdk" --fresh
(cd run && shasum -a 256 -c SHA256SUMS)
```

For the synthetic tests and mathematical certificates alone no source
tables or xlrd are needed. Omit `--data`. Omit `--fresh` to skip only
the extra kernel replay of the standard library. Omit both Lean options
to run just the numerical checks. Do not use Python optimization flags
that suppress assertions. The reference [tests](test_controls.py)
include endpoint equality, duplicate targets, a later donor, a busy
interval, randomized thresholds, deliberate corruption of a Lean
inequality and a numerical witness.

## Inputs and scope

Repository snapshot `a2aac97bdf342700b94b5f4587fc325d2dbad2a6`.
Only the public annotations previously used here are needed. No raw
data are included and source terms stay with their respective holders.

* [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica
  Sperm Whale Project, retagged by
  [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665).
  Place the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  at `S19A/dswp-2014-2016-retagged-maor-2025.csv` under the data
  directory. [windows.py](windows.py) verifies the hash before parsing.
* [S04](../../SOURCES.md#s04-may-recordings) from
  [Gubnitsky, Mevorach, Gero, Gruber and Diamant](https://doi.org/10.1038/s41598-025-97009-z).
  DSWP field recordings and annotation work by the contributing
  DSWP and Project CETI teams. Put the 30
  [annotation workbooks](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
  named in [join-opening-match.sha256](../join-opening-match.sha256)
  under `S04/`. The 27-name May subset in [inputs.sha256](../inputs.sha256)
  excludes three overlapping views. No other worksheets are expected
  there. Dataset-specific redistribution rights were not established.
  The normal reader is the repository's [BIFF reader](../s04_biff.py),
  also pinned. The independent reconstruction uses xlrd.
* Dates with the same day and year remain together in the inventory.
  An additional paired block holds 31 March and 1 April 2015 together.
  A tag, file or recording ID cannot establish a distinct individual.
  All recordings are spent. S01 reuses the earlier recordings and is
  not added to the count.

## Reading the outputs

* `schedules.csv` contains per-day totals and a stress case removing the
  group with the largest hindsight count. `fixed_positive_time` counts
  time windows with a listed B start, irrespective of coda form.
  `alternate.csv` separately compares an active-target exclusion and
  rearming policies. Each column in its last row per policy removes
  that method's own largest group. See `block_counts` for the common
  group comparison. `report.json` additionally gives timing perturbations,
  all-horizon maxima and mathematical certificates.
* The [second reader](recount.py) verifies 896 counts including dynamic
  programming for interval selection. [verify_schedule.py](verify_schedule.py)
  checks the horizon sweep in reverse and the rearming count by jumping
  to the next eligible trigger. [timing.py](timing.py) checks a continuum
  of shifts from both ends. [horizon.py](horizon.py) and [renew.py](renew.py)
  implement the post-count challenges.
* [power.py](power.py) computes exact binomial tails. [adaptive.py](adaptive.py)
  and [tight.py](tight.py) use different bounds with the same [integer
  loop](chord.cpp). [upper.py](upper.py) independently certifies the
  critical upper bound. [attain.py](attain.py) and [attain.cpp](attain.cpp)
  give an additional constructive example.
* [blind.py](blind.py) checks the sample lower bounds for the two audit
  rates and a sufficient half-audit rule. [quarter.cpp](quarter.cpp)
  checks the sufficient quarter-audit rule. [check_audit.py](check_audit.py)
  recomputes probabilities using independent numerical identities.
* `summary.json` must match [expected.json](expected.json) exactly.
  Schedule columns are windows, listed starts under fixed reservation,
  maximum disjoint with a start, the latter without the largest block,
  best common horizon count and distinct first starts with no horizon
  limit. Clock columns use 0, 20, 100, 250, 500 and 1,000 milliseconds.
  Release columns follow `alternate.csv` first in full and then without
  the largest block. Quarter-audit rows give 40 times the match
  probability, number of endpoint configurations, upper probability,
  high endpoint count attaining it, lower probability, corresponding
  high endpoint count and lost-mass bound. Probabilities in fields
  named `1e10` use units of one ten-billionth.
* [formal.py](formal.py) verifies 24 named statements using
  [independent signatures](CheckChoice.lean). [Choice.lean](Choice.lean)
  proves rational facts about the weighted testing problem on finite
  trees, odds conversion, mixtures, interpolation and rounding.
  [Visibility.lean](Visibility.lean) proves selection and vertex facts.
  [Witness.lean](Witness.lean) checks integer sums and the final
  substitution for the grid. Lean does not reconstruct the source
  files, compute the whole grid or prove the large convolution programs
  correct. See `verification.json` for the precise local checks.

## What is inherited

* [#2411](https://github.com/DenisSergeevitch/whales2human/issues/2411#issuecomment-8038424574)
  specifies the endpoint and the common probability of a start.
  [#2693](https://github.com/DenisSergeevitch/whales2human/pull/2693)
  and [#2806](../../theories/current/planted-answer.md) motivate a
  sensitivity check before scoring.
* @ZabelinK's [#944](../tempo-rounding.md) bounded a change in the
  association of two binary observations under fixed margins.
  [#1040](../recurrence-power.md) optimized ten-second recurrence
  windows. [#1676](../rhythm-evidence-power.md) bounded changes in
  start hazards inside episodes. We apply the testing idea to the
  **form of an already occurring response**, changing both the
  observation channel and the way a schedule spends a target.
* For the adaptive recurrence see
  [Dong, Durfee and Rogers (2020), Theorem 3](https://proceedings.mlr.press/v119/dong20a/dong20a.pdf#page=5).
  For missing data and follow-up see
  [Manski (2005)](https://doi.org/10.1016/j.ijar.2004.10.006) and
  [Coppock et al. (2017)](https://doi.org/10.1017/pan.2016.6).
  We make no priority claim for these general methods.
* [#1533](../../theories/failed/content-test.md) measured a sequence
  contrast. [#2015](../../theories/failed/early-arrival.md) checked
  missing calls for a two-day start forecast.
  [#3263](https://github.com/DenisSergeevitch/whales2human/pull/3263)
  refit models on completed labels of 45 initiation cases. All overlap
  the material here. This study uses no new biological outcomes.

The contributor requested an independent search for a consequential
listener test. OpenAI Codex selected the design audit, wrote the
protocol, numerical programs, proofs and text. An OpenResearch
mathematical check on synthetic laws contributed the half-audit test,
the neighboring-intercept calculation and the simple 614 witness.
The independent computational routes are checks by software and agents
on shared material. External scientific review is outstanding.
