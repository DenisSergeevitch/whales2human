# Can whole-coda timing distinguish the same pairs as type labels?

2026-12-21 · @weals-theater with OpenAI Codex · local [NEW] · exploratory
sensitivity test, frozen before calculating pair predictions.

## Target and prior knowledge

[Gero, Whitehead & Rendell 2016, §3.1 and table 1](https://doi.org/10.1098/rsos.150372)
found greater within-unit than between-unit similarity on different days by
both absolute ICIs and types. The paper already tested both views.
Question here: when shown a held unit-day of complete codas, which
two-way distinctions generalize beyond click number in both views?
Predict at least one pair will pass the screen below in both. Failing
that retires this operational prediction. No listener, behavioral target
or time horizon. Attribution is to the recorded social unit after the
session, with unknown individual callers allowed. Individual composition,
calendar, equipment, activity, global clustering and selective annotation
are rivals. A positive result cannot demonstrate a group convention.

Already seen: paper and catalogue totals, schema, example rows, count
and type inventories, unit/date/recording support, exact repeats, noise
disagreements across releases, and related reports. [#767](https://github.com/DenisSergeevitch/whales2human/pull/767)
compared five-click type distributions to recent same/other histories.
[#841](https://github.com/DenisSergeevitch/whales2human/pull/841) measured
nearest five-click distance. Neither fixes these binary classification
folds. No reference-budget, click deletion, speaker prediction or audio test.

## Input lock

Use [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45
and [S82R](../SOURCES.md#s82r-recording-identifiers) Results.xlsx
3c0fe9dc49c08c315995ae92e4de9045e07f2b82, SHA-256
eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29.
Check keys 1–4930, date (day first), unit, IDN, click number, first gap,
and nesting of recording names. The workbook supplies REC and an
alternative label, never an extra observation. External data stay outside Git.

Restrict to A D F J N R T U V (historical EC1, Dominica, 2005–10),
all 36 pairs. These are the [S358G](../SOURCES.md#s358g-unit-labels)
nine units. Verify 4,116 calls, 164 recordings, 78 dates, 87 unit-days.
Require n−1 positive finite gaps and zero/empty padding. Sum gaps for D.
Exclude S01 NOISE and blank labels from all three views. Keep all eligible
annotations including identical within-recording rows in the same fold.
The released labels differ in totals from 2016. No claim to recover its
exact clustering. Check exact repeats, file nesting, year support and
mixed dates. Never treat a missing row as silence.

## Fixed comparison

1. Report unadjusted leave-one-calendar-date-out balanced accuracy (BA)
   for every pair, all eligible records. All views of the date stay together.
   No verdict here. Unit-day = bag of that unit's recorded codas on that day.
2. **Primary** match unit-days within pair and exact year, without replacement.
   Lock same-day matches first. In each year match as many remaining dates as
   possible, sorted, minimizing summed absolute calendar separation, resolving
   ties by lexicographically earliest list of date pairs. No other metadata
   or outcomes in matching. Hold one matched block (both unit-days) out,
   train on the other matched blocks. Each block appears in test once. Use
   every typed coda of the matched days in all three views. One unit-day one
   vote, BA = mean of the two fractions correct, ties within 1e-12 get 1/2.
   No common year = confounded, fewer than 2 blocks = no matched score,
   2–3 = descriptive only. No same-source or region overlap also abstains.
3. Use nearest class centroid of day means, equal weight per training day.
   Inner product between days = mean kernel over their Cartesian coda pairs.
   Compare squared distances (include centroid norms). Count kernel = 1
   for equal n, zero otherwise. Label kernel = 1 for equal S01 CodaType
   and n. Timing kernel zero across n, otherwise exp(−0.5 ×
   (||ICI/D − ICI'/D'||² / 0.10² + (D−D')² / 0.20²)), seconds.
   Fixed round scales, no tuning, no group, date or file features. Only
   training days build centroids. Existing catalogue labels may reflect
   clustering on all dates. This is retrospective classification.
4. **Descriptive screen** for each of type and timing: ≥4 matched blocks,
   BA ≥0.70 and BA−BA(count) ≥0.10. Report both / type only / timing
   only / neither, distinct from inadequate support. The margins require
   substantial discrimination and avoid crediting what count already does.
   One passing and one failing does not test the difference between them.
5. **Blocked challenge**: within each held or training block and exact n,
   align m = smaller count of available rows on each side. Choose m
   evenly spaced positions floor((i+0.5) × size/m) in key order, i=0..m−1.
   One binary switch per block swaps all these matched whole patterns
   (type, shape and duration together, across all lengths in lockstep).
   Excess stays put. Enumerate all 2^B masks, including identity, refit for
   each. No crossing years, pairs, recording source, region or folds. Fixed
   slots retain group totals, file sizes and every unit-day's count histogram.
   Report common mass, null mean and inclusive upper tail for BA (equivalently
   gain over invariant count). This is a conditional stress test. Partial
   swaps may preserve signal and exchangeability within a season is uncertain.
   Stronger flag requires screen, tail ≤.05 and strictly positive gain
   on deleting any one block with refit. Report Holm across 72 pair-view
   tests (unsupported = 1) and avoid confirmatory claims. No coda-level CI.
6. Descriptive checks on these fixed folds: shape alone and duration alone
   within n, halve and double both kernel widths, remove later exact
   within-date repeats, and repeat all three views on just the aligned
   rows (exclude whole empty blocks). Compare S01 label with S82R
   ELKI2name on their jointly typed subset, count and timing alongside.
   No alternative can rescue the primary. Show all misses, block-level
   deletion ranges and influence of dropping each unit across pairs.

Run from the root with Python 3.12, NumPy, SciPy and openpyxl:
`python3 -I experiments/unit_pairs.py ../inputs ../results`.
Save all pair results, fold decisions, exclusions, controls, sensitivities
and concrete failures. Independently rebuild key decisions. Future test:
freeze the rule and type definitions on historical data and take new
same-season encounters with independent unit credits and matched equipment.
