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

* `rule_out` excludes 80% power at 5% size for the named ideal
  benchmark. In the adaptive case all other conditional observation
  laws must agree at every identical past.
* `no_uniform_guarantee` excludes a single test meeting both targets
  under every permitted selection mechanism. This assumes 90% readability
  in each equally likely cue direction, correct independent random
  rechecks and retained flags. A [specific known pair](followup.md#keep-the-flag)
  can be easier.
* `inconclusive` means only that the count reaches the threshold.

## Repeat the calculation

Tested locally with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, xlrd 2.0.2,
Apple Clang 17 with C++17 and unsigned 128-bit integers, and the
[Lean 4.33.1 release](https://github.com/leanprover/lean4/releases/tag/v4.33.1)
at `819816b2e0a3`, using `Std`. The three short C++ files and the four
Lean modules compile in temporary directories. There are no network calls.

Run from the repository root. Set `DATA` to the external data root
and `LEAN_BIN` to the directory containing Lean 4.33.1 and leanchecker.
The example creates a fresh directory beside the checkout and uses its
`results` subdirectory for both the replay and checksum verification.
If the checkout's parent is read-only, replace the `parent` assignment
with an absolute path to a writable directory outside the checkout.
Leave `results` for the replay to create. The last line prints its path.

```sh
(
  set -eu
  study=experiments/choice-information
  parent=$(dirname "$(pwd -P)")
  work=$(mktemp -d "$parent/choice-information.XXXXXXXX")
  export TMPDIR="$work"
  out="$work/results"
  python3 -ISB "$study/gate.py" 366
  python3 -IB -m unittest discover -s "$study" -p 'test_controls.py'
  python3 -IB "$study/test_controls.py" "$LEAN_BIN"
  python3 -IB "$study/replay.py" "$out" --data "$DATA" --lean-bin "$LEAN_BIN" --fresh
  cd "$out"
  shasum -a 256 -c SHA256SUMS
  printf 'Verified results in %s\n' "$out"
)
```

For the synthetic tests and mathematical certificates alone no source
tables or xlrd are needed. Omit `--data "$DATA"` to skip the inventory.
Omit `--fresh` to skip only the extra kernel replay of the standard
library. To run without Lean, skip the line that passes `"$LEAN_BIN"`
to `test_controls.py` and omit `--lean-bin "$LEAN_BIN" --fresh` from
the replay. Avoid Python optimization flags that suppress assertions.
The reference [tests](test_controls.py)
include endpoint equality, duplicate targets, a later donor, a busy
interval, randomized thresholds, deliberate corruption of a Lean
inequality and a numerical witness. Review cases distinguish a uniform
guarantee from a known pair, separate the two B exclusions, keep
unknown and tied ends, and change one receipt field at a time. The
source-credit and table-width tests read the ledger and guide when
present. Discovery skips the kernel test when no SDK is set. The
direct invocation with the SDK runs the kernel test as well.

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
  excludes three overlapping views. The replay pins the sorted S04
  workbook hashes and paths in that shared list before collapsing any
  duplicate keys. Entries for unrelated datasets can change. The separate
  30-workbook manifest and each workbook still have full-file checks.
  Dataset-specific redistribution rights were not established.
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
  `alternate.csv` compares rearming rules with four screens. `none`
  accepts all cues, `active` excludes a B active at issue, `onset_only`
  excludes a B start from A onset through issue, and `quiet` excludes
  either. Both intervals are closed. Each column in `without_largest`
  omits its own largest block, breaking ties by earliest ID. Use
  the chosen variant’s `block_counts` in `report.json` → `empirical`
  → `renewal` for a common omission before dividing counts. The report also gives timing
  perturbations, all-horizon maxima and mathematical certificates.
* The [second reader](recount.py) verifies 896 counts including dynamic
  programming for interval selection. [verify_schedule.py](verify_schedule.py)
  checks the horizon sweep in reverse and the rearming count by jumping
  to the next eligible trigger (40 variants × 15 blocks). A known onset
  with an unknown end counts for every rule. End-dependent rules then
  stop that stream, including when just one of several ties lacks an end.
  [timing.py](timing.py) checks a continuum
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
  `schedule_details` gives the omitted block ID (`largest`), full and
  reduced cue counts, and cues by date. `clock_omissions` pairs the
  removed ID with the remaining count at each millisecond setting.
  `earlier_end` follows the seven count columns of `alternate.csv`,
  first in full and then without each column's largest block.
  `renewal_details` records `largest_by_method` for every counter
  and, under `total` and `without_largest`, the screened `cues`, all
  `*_issues` forecast counts and any `*_stops`. For example, use
  `primary/donor/active` → `total` → `end_issues` for the 974 forecasts
  behind 642 starts. Quarter-audit rows give 40 times the match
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
The computational routes use shared material. [@abarsegov with OpenAI Codex](https://github.com/abarsegov/whales2human/blob/725b55fa717f5d00482a6f39001d9fe6c77d3e85/experiments/release-budget.md)
independently checked the schedule counts and extended the recognition
analysis. That linked work supplies the two-wait comparison in
[the study](study.md#which-ends-start-the-wait). Its separate replays
are outside `replay.py`. No new field observations were used.
