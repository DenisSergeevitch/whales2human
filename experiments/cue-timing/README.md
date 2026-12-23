# T-804 · Check when the cue was available

[Study](../../theories/failed/cue-timing.md) · [Math and related work](method.md) ·
[PR #804](https://github.com/DenisSergeevitch/whales2human/pull/804) ·
[First public plan](https://github.com/astandrik/whales2human/blob/895c536afe70f88a4f90b2acc5e10ed5382d2592/experiments/cue-timing/plan.md) ·
[Extra checks before scoring](https://github.com/astandrik/whales2human/blob/9e8faab984c78272dcd2f05c8821159706a6161f/experiments/cue-timing/clock-plan.md)

@astandrik with OpenAI Codex. Exploratory. The first plan was published
after the study was run locally. The second was committed after the
boundary pair was identified and before testing the three new restrictions.
No other PR branch or model download is needed.

## Quick check with one file

From the repository root follow [Start with one file](../README.md#start-with-one-file)
to put the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
CSV at `$D/S01/sperm-whale-dialogues.csv`. Keep all inputs outside Git.

```sh
D="$HOME/whales2human-inputs"
C=experiments/cue-timing
python3 -IB "$C/clock_audit.py" "$D"
```

Python 3.11+ and its standard library suffice. This uses the
[original parser and forecast](../third_click.py) with a pinned file hash.
Expect **509 slots, 133 blocks, 48 singletons, 3,003 pairs**.
The three minimum separations are 1,422,834, 423,645 and 325,579 µs.
The last must be positive to conclude that even waiting for the answer
would precede the next raw cue in the group.

A second check uses only a threshold and a sort. Take the step selected
with answers, +23,581 µs when A is at least 33,708 µs late. In each block
count how many deviations trigger it. Give the step to that many targets
with the largest savings. Expect **1.317571 ms** in recorded order and
**2.411426 ms** after reassignment. This demonstrates feasibility above
2 ms without proving the maximum or training a predictor.

## Reproduce the bound and predictions

Tested with CPython 3.12.14. Use a fresh environment. Input hashes are
checked before parsing. The scripts run locally and write only to stdout.

```sh
python3.12 -m venv "$D/curve-env"
P="$D/curve-env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -IB "$C/tests.py"
"$P" -IB "$C/study.py" "$D"
```

Expect `PASS` on the synthetic checks. Use the default run first.

* [samples.py](samples.py) reconstructs eligibility with SQL and the
  neighbour bank by integer distance. Check 509 outer and 3,054 inner
  forecasts against #88. [simple.py](simple.py) reconstructs each
  candidate from marked prefixes without using B3 for inclusion. The
  candidate sets agree. This assumes the published coda boundaries and
  role labels. [#88's coverage](../../theories/failed/third-click.md#coverage-and-limits)
  accounts for 3,840 starts, 2,491 on seven tags. In order, 953 lacked
  an adjacent other role, 106 lacked prior B, 12 tied, 135 were too old,
  14 had invalid prefixes, 757 had too little lead and 5 were possible
  copies. No remaining B3 was missing or out of range. No training
  abstentions occurred.
* The first `zero` row should read **1.498345355, 2.952657822,
  0.971451899** for recorded maximum, joint maximum and upper bound for
  the reverse direction. The free-intercept row begins **1.507910916,
  2.965478792**. [curves.py](curves.py) constructs an actual assignment
  and curve. [layers.py](layers.py) bounds all assignments independently.
* In the gain rows `current` uses recorded pairs, `history` the lower
  median so far, `step` a single step and `rank` the main rank-trained
  curve. Columns give savings on 509 and 426 cases, then optionally 106.
  Counts and omissions refer to the seven main dates in chronological
  order. Expect **−3.307613 ms** for the main rule, one winning date,
  and error **26.259090 ms** versus **22.951477 ms**. Cases and dates
  are different units.
* [lead.py](lead.py) and [restriction.py](restriction.py) report the
  first sufficient lead at B2 (`now`) and A3 (`raw`). Look for 15888162,
  15247344, B row 1851 to B row 1845 and the 54 µs near-coincidence.
  A separate rational CSV read verifies the marks.

```sh
"$P" -IB "$C/study.py" "$D" --cases
"$P" -IB "$C/study.py" "$D" --lock
"$P" -IB "$C/study.py" "$D" --stress
```

Options can be combined. `--cases` prints the 509 S01 recording and
row locators, cue, baseline, held correction, target and both misses in
microseconds. Keep this output local. `--lock` reproduces the
[extra lead table](method.md#the-lead-test). `--stress` verifies the
[other checks](method.md#other-checks), including the first step past the
target for both budgets, interval perturbations and all 18 slope controls.
These options take longer. The budget search was sized for this table
and uses about 1 GB of memory. All score and equality assertions must
stay enabled.

## Optional transfer

For [S19A](../../SOURCES.md#s19a-retagged-deployment) download the pinned
retagged CSV using [#88's path](../README.md#third-click-on-four-other-dates)
under `$D/S88A/`. For [S04](../../SOURCES.md#s04-may-recordings) put the
[listed May sheets](../README.md#other-recordings) in `$D/S04/`.
Only 21 of the 27 workbook names in [the manifest](../inputs.sha256)
are read. Skip sw140a, sw140b_Coda_27 and sw143a_Coda_8. Use the first
worksheet and the original binary-role screen. No audio or S05 is needed.

```sh
"$P" -m pip install xlrd==2.0.2
"$P" -IB "$C/study.py" "$D" --transfer
```

Expect 22, 51 and 33 cases with gains +2.901, −4.979 and −3.057 ms on
12 April 2016, 20 and 23 May 2018. The training bank stays fixed. See
[selection and exclusions](../../theories/failed/third-click.md#what-entered-the-transfer).
No manual caller identification is added.

## Optional formal and independent checks

With Lean 4.33.1 and its `leanchecker` on PATH, use a fresh directory.

```sh
T=$(mktemp -d)
cp "$C/CueAudit.lean" "$T/"
(cd "$T" && lean -j 1 -o CueAudit.olean CueAudit.lean && LEAN_PATH=. leanchecker -v CueAudit)
```

[CueAudit.lean](CueAudit.lean) checks the order obstruction, exchange
inequality, a necessary prefix bound and shuffle invariance, among
other finite lemmas. It uses Std only. Expect eight axiom reports and
`replaying CueAudit`. Python handles the observations and searches.

Codex implemented and reran the tests, checked the forecasts against
the original reader, and drafted the text. Separate OpenResearch checks
examined the mathematical argument on synthetic data. They supplied the
search and interpretation counterexamples in [tests.py](tests.py).
The OpenResearch checks did not score the whale observations. Neither a
second implementation nor a proof about permutations supplies new animals.
