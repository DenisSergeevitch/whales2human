# Reconstructing and checking T-5041

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

[Results](README.md) · [Proof](proof.md) · [Pinned files](pins.sha256)
· [First plan at 609bc70](https://github.com/weals-theater/whales2human/blob/609bc707157d72d9b66b88aba185b670ecda060b/experiments/race-update/plan.md)
· [Follow-up at c7ce689](https://github.com/weals-theater/whales2human/blob/c7ce689759a9621cef94a6f734dc6705bf8d2225/experiments/race-update/repeat-plan.md)

## Files

Save unchanged bytes outside Git. The Dominica Sperm Whale Project
collected the observations. See [S19A](../../SOURCES.md#s19a-retagged-deployment)
and [S01](../../SOURCES.md#s01-dominica-dialogues) for annotations and
terms. No source rows are distributed.

* [Retagged CSV](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  from Assayag, Gero, Paradise and Diamant. Save as `retagged.csv`.
* [Dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
  from Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas with
  Project CETI. Save as `sperm-whale-dialogues.csv`.
* Use an LF checkout of [this experiments snapshot](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments).
  It contains [the row repair](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows)
  by @sergey-nechaev, [after-overlap](../after-overlap/score.py)
  by @venglov, and [race-ranks](../race-ranks/README.md). If the
  repair is in a separate directory, pass `--mender` with the path to
  the directory holding `mend.py` and `rows.csv`.

From the repository root on Python 3.12.14, NumPy 2.3.5 and SciPy
1.16.2 as tested, with D and E pointing to the source directory and
snapshot's experiments directory, run

```sh
export OPENBLAS_NUM_THREADS=1
for test in actual repeats bounds mix
do
  python3 -IB "experiments/race-update/$test.py" "$D/retagged.csv" \
    "$D/sperm-whale-dialogues.csv" --experiments "$E"
done
```

Standard output corresponds to [actual](actual.txt), [repeats](repeats.txt),
[bounds](bounds.txt) and [mix](mix.txt) respectively. Only temporary
files are written. Run with assertions enabled. No downloads, random
draws or manual case exclusions.

## Selection and fits

[panel.py](panel.py) checks every input digest. It reads the unchanged
table, both repairs with accumulated intervals (`both`) and the same
repairs with S01 times (`s01-time`). The repair removes repeated clicks
and separates 24 merged rows into their constituent starts, adding
27 rows. No by-time insertion. Each reconstruction gets its own temporary
manifest. In a disposable copy of the independent reader only the
expected CSV digest changes.

Use the exact [13 tags, calendar dates, copy and dispute screens,
decision times, active roles, censoring and training rules](../race-ranks/plan.md#fixed-inputs-and-clock-construction)
from T-3462. Keep one view per date and train on the other dates.
These dates [overlap other annotation sets](../../SOURCES.md#which-recordings-overlap).
The decimal reader uses the parent code with the censoring correction.
The integer reader rebuilds from click times in units of 10⁻¹⁸ s and
fits its own hazard curves. Check all anchor identities, cue flags,
winners and resolved waits. Codex used two implementations on the same
observations. This supplies a computational check only.

* [actual.py](actual.py) and [probes.py](probes.py) search both readers
  for an eligible W followed by another valid W within the opening
  second. The synthetic cases check two independent ways to integrate
  rank cells, independent and correlated laws and a rate change.
  With no observed candidate, the strip lower bound from actual requests
  consists only of the C-only mass conditional on a return.
* [repeats.py](repeats.py) reads the next valid start and the second
  decision. A separate scan tests the whole REC again. Line numbers
  refer to CSV lines in the corresponding table counting the header
  as 1. In [repeats.txt](repeats.txt) the first six columns after
  `anchors` partition the first decisions. They count no start by 9 s,
  C first, C after W or tied with W by the second decision, ineligible
  W, no later mark and supported triggers. Ties sort by line.
  `positive` counts L>0 among all first decisions, `forbidden` counts
  L>0 among supported pairs and `by_bin` uses the specific columns.
  `resolved` requires both winners. `finite` means C also returned
  by the first deadline. The two compatibility indicators are evaluated
  only then. The ±10 ms check intersects closed rank-bin intervals
  with the ranks attainable within each perturbed wait, clipped to
  [0,15]. Eligibility and the clock inputs stay fixed.
* For each supported pair compare both cumulative hazards at every
  edge of either partition through the common horizon. The maximum
  absolute C difference must be below 10⁻⁹. Compute the actual
  conditional forbidden probability by subtracting allowed columns
  and, separately, summing absent columns. Check both readers within
  10⁻⁹. `min_forbidden` gives L and `bin_lower` its counterpart from
  the observed W column set, both rounded down to eight decimals.
  The last columns mark the post-score positive-rate check over
  the open 20 ms intervals around the recorded waits.
* During reconstruction the independent scan initially compared the
  long-support cutoff to 15 ticks instead of 15 seconds. The reader
  agreement assertion failed. The corrected conversion agrees for
  every anchor before reporting results. This affected a descriptive
  flag only.

## Probability bounds

[bounds.py](bounds.py) treats each reader's supplied binary64 rates
and edges as exact. Each is checked as a nonnegative multiple of 2⁻¹⁹².
Integer products integrate the piecewise constant rates exactly up to
each quarter second. At cumulative hazards h from 0 to 10,000 evaluate
1−exp(−h) using Decimal at 60 significant digits, with correctly rounded
exponential. The error from rounding h is below 10⁻⁵⁴, the exponential
on this range changes by at most that amount, and rounding near one
adds less than 10⁻⁵⁸. Use the integer part after scaling by 10¹⁴ and
pad by one unit below and two above, clipped to [0,1]. At zero use
zero exactly.

Apply the [interval formulas](proof.md) with every numerator rounded
outward and the return denominator taken at the opposite endpoints.
Round out to 10⁻⁹ per anchor, check against floating integration and
keep the weaker endpoint across readers. In [bounds.txt](bounds.txt)
divide `solo` and the grid totals by 10⁹. Flags require a lower excess
above 10⁻⁶ in arm fraction. Omission of 061 here refits training.

For observed ranks integrate to the exact decimal wait and enclose
the result on neighboring hazard units before applying the same CDF
bounds. Verify the cell index on both sides of its interval, using
the first bin at rank zero. Bound allowed C mass in each column by
its largest possible overlap with the tail above G(10). This secondary
check was added after seeing the inconclusive L cases on the repairs.

For the mixture limits in [repeats.txt](repeats.txt) use the weaker
L and larger upper coefficients across readers. Sum upward-rounded
probability caps. Bisect in units of 10⁻¹⁴ and report the last
insufficient weight. Omission of 061 here keeps training fixed.
[mix.py](mix.py) reuses [the independent integrator](../race-ranks/witness.py)
at quadrature orders 10 and 6 on the original table, requiring
agreement within 10⁻⁹. For target p and tolerance τ, independent
fraction at least q>p+τ and starting fraction at least p−τ imply
ε≤2τ/(q−p+τ). Here q is the quarter-second lower bound. This
last comparison uses integer ratios.

## Post-score check on overlapping windows

Run [spacing.py](spacing.py) after the four checks above. It reads
[repeats.txt](repeats.txt) from its own directory. Supply the original
and the two full repaired tables with appended parts in that order.
Use the same files as the two readers. For example, with the checked
snapshot in E and a writable directory OUT,

```sh
python3 -IB "$E/s19a-rows/mend.py" "$D/retagged.csv" "$OUT/split.csv"
python3 -IB "$E/s19a-rows/mend.py" "$D/retagged.csv" "$OUT/s01.csv" --s01 "$D/sperm-whale-dialogues.csv"
python3 -IB experiments/race-update/spacing.py "$D/retagged.csv" "$OUT/split.csv" "$OUT/s01.csv"
```

The third reader verifies the identities, roles, timing, support
and C return flags of the published pairs directly with decimal
seconds, independently of the two readers. It takes the W hazard
and L screens from the earlier calculation. It does not reproduce
the training fit or first eligibility filter. An initial check
on all tags encountered missing roles on the unused sw133b.
The replay checks role consistency only on the dates represented
in the pair lists. Compare [output](spacing.txt).
