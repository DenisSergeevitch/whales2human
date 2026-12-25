# Reproduce T-346 · Could better pairing rescue the forecast?

[Result](../../theories/failed/forecast-limits.md) · [Plan](plan.md) ·
[Derivation and control results](method.md) · [Sources](../../SOURCES.md#s346m-forecast-limits)

Run from the repository root. Python 3.12 suffices for the first two
sections. Use a new folder `D` outside the checkout for data. No
downloads, notebooks, fitted models or private files are in these scripts.

## Before collecting another date

```sh
python3 -IB experiments/forecast-limits/design.py
python3 -IB experiments/forecast-limits/design.py 00 000 0
python3 -IB experiments/forecast-limits/design.py 100 100 100
python3 -IB experiments/forecast-limits/design.py --shared 100 100 100
python3 -IB experiments/forecast-limits/test_limits.py
```

One argument per date, in time order. A 1 means a fast opening. The
default probability is 1/22. Set e.g. `--p 1/10` for another fixed
baseline. The second command gives minimum tail 1 for #2's six rows.
The next gives 1/27 and maximum gain 0.025836. If all windows on a
date share one outcome, the last design gives 1. This compares the
best possible outcomes for the exact test, without numerical tolerance.
It is a feasibility check, not a sample-size recommendation.
Without arguments the command also tests the W03 rotation floors.
One optional numerical test skips without NumPy and SciPy.

## Seven dates from one CSV

Follow [Start with one file](../README.md#start-with-one-file) for
[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Use the original bytes in `$D/S01/sperm-whale-dialogues.csv`.
No manual matching or downloaded PR code is needed.

```sh
P=experiments/forecast-limits
python3 -IB "$P/audit.py" "$D" --details
```

- The script uses [#88's code](../third_click.py) directly. From 3,840
  rows it selects 2,491 codas (13,973 clicks) on seven recorders. Check the
  printed first exclusions. All 509 eligible triples have training support.
  The [original plan](../third-click-plan.md) fixes P/A/B order, 20 and 5 s
  history limits, valid gaps, a 100 ms lead, a possible-copy exclusion and
  the 15-neighbour rule. No new forecast is made for a missing third mark.
- Check the #88 baseline 22.951477 ms, actual quarter adjustment 25.502110 ms
  and best signed one-to-one gain +0.953809 ms. For #308 expect 25.935538 ms
  in order and 21.002127 ms with the best bijection. Check 86 unavailable
  choices and 19 groups with a reuse penalty. Dates have equal weight.
  Omission keeps forecasts fixed and reoptimizes only the stated bound.
- `--details` includes all development triples. P, A and B count the CSV
  header as 1. Gaps, target, context, selected gap and row errors in those
  lines are in microseconds. `assigned_A` is a donor row number. The four
  final columns use best shift, bijection, donor reuse and free gap choice.
  Several assignments can attain the same sum. Inspect 936/938/939 and
  990/993/994 in the [worked example](../../theories/failed/forecast-limits.md#where-the-apparent-room-for-improvement-goes).
- To compare an independently reviewed [#308 replay](https://github.com/Shalimov04/whales2human/blob/621739b6390587723e0ebe64d7460ecf4ddf9c81/experiments/pace_choice.py),
  take its 509 CSV lines and select columns
  `day,p,a,b,opening,previous,cue,actual,choice,context_err,clear` in that
  order. Sort the comma-joined ASCII lines lexicographically, terminate
  each with LF, omit the header and hash with SHA-256. Both programs give
  `c0943206bfbcf4e3efeb888a87868dcd28f99f1a5e9a69d2618100f7e00c9e23`.
  The `shifted` comparison averages nonzero shifts, falling back to the
  original for singletons. The new best shift includes zero.
- As an independent check we reconstructed triples with SQL windows and
  exact rational neighbourhood distances, recomputed choices using the
  sign of (prior − opening) × (2 cue − prior − opening) and solved each
  block with SciPy's linear assignment routine. The selected triples,
  errors and aggregate optima matched. The small tests compare integer
  assignments with complete enumeration and check the endpoint stress.

## Original transfer and the S05 objection

Also follow [Third click on four other dates](../README.md#third-click-on-four-other-dates)
for the S88A copy of [S19A](../../SOURCES.md#s19a-retagged-deployment),
the 27 [S04 sheets](../../SOURCES.md#s04-may-recordings) and
[S05 CSV](../../SOURCES.md#s05-birth-encounter). Use the main May tag only
as in #88. No FLAC or audio option is required.

```sh
python3.12 -m venv "$D/limits-env"
PY="$D/limits-env/bin/python"
"$PY" -m pip install xlrd==2.0.2
"$PY" -IB experiments/forecast-limits/audit.py "$D" --transfer
```

Expect 22, 51, 33 and 644 rows. The first three dates give +5.408835 ms
at best with arbitrary pairing. Including the birth table gives +9.266310 ms.
The numbers next to S05 should be **5731 5731 5729 644 13**. Following
[#159](https://github.com/DenisSergeevitch/whales2human/pull/159), sort
within each recording by start then row. Round each gap and start to
nanoseconds. An earlier interval contributes its level when it extends
to the next start. Compute the longest chain of such overlaps. A link
is visible only when the first confirming click has arrived. Compare the
full and B2-limited levels on the original targets. This checks the table,
without assuming how the annotations were produced.

## Optional numerical certificates

The same inputs generate Lean sources locally. Use Lean 4.33.1 on PATH,
Std only. Use a **new empty directory outside the repository** for each run.
Keep it private. The certificates contain numerical transformations of
the data. Run only with the original verified inputs.

```sh
P=experiments/forecast-limits
O=$(mktemp -d)
python3 -IB "$P/audit.py" "$D" --lean "$O"
sh "$P/proof/check.sh" "$O"
```

With the extended inputs replace the Python command by
`"$PY" -IB "$P/audit.py" "$D" --transfer --lean "$O"` in a fresh directory.
Expect seven modules or nine with transfer. Check the axiom lists and
the module names replayed by `leanchecker`. Development and Discrete
prove the bounds on the two transformed 509-row tables. Stress and
Retained check the 750 and 106 panels respectively. The kernel verifies
the inequalities, witnesses and optimality for those lists. It does not
validate the sensor inputs, the Python transforms, biological assumptions
or interpretation of the roles. A separate reconstruction checked all
509 and 750 residuals and cue values. The overlap reconstruction,
perturbation analysis and deletion checks are numerical controls.

## Optional rotation controls

Use the S01 CSV and all 22 [S06 v2](../../SOURCES.md#s06-depth-and-posture)
MAT files in the [launch](../inputs.sha256) and [additional](../recipient/inputs.sha256)
manifests. For [#37](../README.md#entry-and-movement), put the same
S19A CSV at the root of `D` as well as under `S88A`. No S13 files are needed.

```sh
"$PY" -m pip install numpy==2.4.6 scipy==1.15.3
"$PY" -IB experiments/forecast-limits/controls.py "$D" --large
"$PY" -IB experiments/forecast-limits/test_limits.py
```

Omit `--large` to skip #18. Allow about 1 GiB for that check. Expect the
same #2 words, 2503/5460 for #1 and 2/10 for the fixed-training #37 check.
The #18 lower and upper counts agreed here on 247319797069493,
451384364 and 5761195684. For the original simulation controls, use
[listener depth](../README.md#listener-depth),
[recipient acceleration](../README.md#recipient-acceleration) and
[entry and movement](../README.md#entry-and-movement).
