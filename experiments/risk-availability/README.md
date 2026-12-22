# T-1301 · Reproduce the third-click risk audit

[Result](../../theories/failed/risk-availability.md) · [Methods and all 16 rules](method.md) ·
[First public plan](https://github.com/astandrik/whales2human/blob/34b80c4f5579d94145fce53b25c23562d0c94e3c/experiments/risk-availability/plan.md) ·
[PR #1301](https://github.com/DenisSergeevitch/whales2human/pull/1301)

@astandrik with OpenAI Codex, 22 December 2026. This is an exploratory
reanalysis of S01. The local results were known before the public plan.
The decisions-before-B3 check and common-date decomposition were specified
there before the publication replay. We have no new test encounters.

## Start with Python and one CSV

From the repository root follow [Start with one file](../README.md#start-with-one-file)
to get the pinned [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
CSV outside the checkout. No other download is needed for this check.

```sh
D="$HOME/whales2human-inputs"
C=experiments/risk-availability
F="$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/check_inputs.py "$D" S01/sperm-whale-dialogues.csv
python3 -IB "$C/quick.py" "$F"
```

The standard-library [quick check](quick.py) uses the hash-checked
[#88 reader](../third_click.py). It masks the actual third mark at each
query, gives B a dummy valid gap, removes later B marks and hides all
starts after B1. It checks that the same targets, A and P locators and
context features qualify. A3 and P3 must already be at least 100 ms
ahead of the following start. We use only marked prefixes. This does
not test whether an online detector could find them in raw audio.

The independent step search tries each observed nonzero cutoff, both
directions, all clipping intervals and their interior stationary points.
It should select the absolute cutoff **25017** µs and probability change
**−740277/4162040**. Look for the following values.

| Views | Rows | Misses | Dates | Changed | Gain |
|---|---:|---:|---:|---:|---:|
| bbb, main | 133 | 19 | 6 | 12 | .003156232 |
| bba, change only 12 May | 107 | 15 | 5 | 9 | .005247229 |
| aaa, all alternate | 74 | 6 | 5 | 8 | .005321249 |

Letters refer to tags 091, 100 and 133, in that order.
Use `--cases` for the complete held-date and later step forecasts,
including failures. Columns after `case` give the B source row (CSV
header is 1), date, x in µs, outcome, baseline, step, peer-only control,
baseline loss and step loss. Keep that output local.

## Check overlap with another warning

```sh
python3 -IB "$C/overlap.py" "$F"
```

The optional [row comparison](overlap.py) uses the same CSV and Python's
standard library. It reconstructs only the S01 decisions and rhythm events
in [#1305](method.md#later-overlap-check-with-1305), including 94 starts
on sw119b in place of the 95 on sw119a. No new rows enter a forecast.
Expect 253 common triples and four counts in order, `21 50 9 173`.

## Which recordings enter?

One annotation release and checksum for every row below. S01 by
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues), Project CETI and
the Dominica Sperm Whale Project, CSV at
[7228c8e](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
The article is CC BY 4.0. Separate data terms on this Git revision
are unclear. No original annotations or waveforms are redistributed.

| Date | Tag | Marked starts | Decisions at B2 = scored | Use |
|---|---|---:|---:|---|
| 2014-04-16 | sw106a | 107 | 22 | Development |
| 2014-04-24 | sw114b | 50 | 12 | Development |
| 2014-04-29 | sw119a | 95 | 5 | Development |
| 2015-03-02 | sw061b | 1,284 | 324 | Development |
| 2015-03-19 | sw078a | 185 | 50 | Development |
| 2015-03-26 | sw085a | 436 | 57 | Development |
| 2015-03-31 | sw090a | 334 | 39 | Development |
| 2015-04-01 | sw091b | 130 | 37 | Main |
| 2015-04-01 | sw091a | 119 | 36 | Alternate |
| 2015-04-07 | sw097a | 44 | 9 | Both |
| 2015-04-10 | sw100b | 173 | 40 | Main |
| 2015-04-10 | sw100a | 47 | 8 | Alternate |
| 2016-04-24 | sw115b | 45 | 10 | Both |
| 2016-05-12 | sw133b | 158 | 26 | Main |
| 2016-05-12 | sw133a | 52 | 0 | Alternate |
| 2016-05-13 | sw134a | 42 | 11 | Both |

Each view uses all marked starts in the indicated tag on that date.
The scoring interval is B2 to B3, 15–600 ms. Continuous observation
outside those marks is unknown. [Original exclusions](../../theories/failed/third-click.md#coverage-and-limits)
leave 509 of 2,491 starts, sharing 917 codas in 50 recording labels.
[#932](../../theories/failed/risk-bound.md#forecasts-and-controls) reports
the prior use and exclusions for 133 of 592 main and 74 of 349 alternate
starts. On sw133a specifically, 34 starts lacked an adjacent different
role, two lacked previous B, two were too old and 14 failed the minimum
lead. There was no further exclusion for missing or invalid B3 in either
flag class. No eligible query lacked 15 peers.

Follow the [spent-date rules](../README.md#which-recordings-count) and
[overlap register](../../SOURCES.md#which-recordings-overlap). All views
of a date have the same split. No other annotations, partial excerpts or
sensors enter training or scoring. The seven early dates were used in
#88 and #156, both later panels in #932. Even across dates the same
animal may recur. In particular #932 notes the shared wearer name of
sw078a and sw085a. No inference relies on that name.

Times use the same recorder within each REC, rounding starts and each
interval separately to integer µs. There is no cross-recorder alignment,
waveform sample-rate calibration, drift or filter correction, path
verification or evidence of receipt by B. The original possible-copy
guard is retained. The retrospective clear screen uses later marks and
other starts, never for issuing a forecast. Movement is unmeasured here.
B has already started. The estimand concerns labelled sequences only.

## Full replay

Use a fresh environment. Tested with CPython 3.12.14, NumPy 2.4.6 and
SciPy 1.15.3. The optional output path must be new and outside Git.

```sh
python3.12 -m venv "$D/risk-env"
P="$D/risk-env/bin/python"
"$P" -m pip install numpy==2.4.6 scipy==1.15.3
"$P" -IB "$C/tests.py"
"$P" -IB "$C/reference.py" "$F"
OUT="$D/risk-1301.json"
"$P" -IB "$C/run.py" "$F" --out "$OUT"
"$P" -IB "$C/check_binary.py" "$F" "$OUT"
python3 -IB "$C/quick.py" "$F" --check "$OUT"
```

- [tests.py](tests.py) compares small instances with exhaustive assignments
  and plateau optima, including unequal cell sizes, ties and clipping.
  It also changes all held outcomes and clear flags. All 16 forecasts
  must be unchanged. Expect `PASS`.
- [reference.py](reference.py) checks pinned local copies of #88, #156
  and #932. Compare [SQL reconstruction](samples.py) against the original
  cases and both flag losses on 509, 133, 74 and 3,054 internal training
  rows. Also compare rotations and the common and per-date upper bounds.
- [run.py](run.py) prints the 16 forecast gains (held, later, alternate),
  Brier limits and lead tests. Look for .021981426 and .007623250 with
  free reassignment and weights. The JSON records exact fractions,
  score components, all date omissions, the eight views and both clocks.
  `now` is donor B2 and `raw` is A3. `null` for the lead means even
  unrestricted reassignment failed. The two continuous lead candidates
  were located during exploration. Each is verified on both sides.
- [check_binary.py](check_binary.py) checks the joint binary optima by
  another algorithm. Expect 24 line-order intervals on the earlier table.
  The last command independently checks the fitted step, seven held dates,
  eight view choices and two peer-only controls. No scores depend on a
  manual reading of a plot or on another unmerged branch.

## Optional formal check

The optional check uses only Std. Put Lean 4.33.1 and its checker on PATH.

```sh
T=$(mktemp -d)
cp "$C/RiskAudit.lean" "$T/"
(cd "$T" && lean -j 1 -o RiskAudit.olean RiskAudit.lean && LEAN_PATH=. leanchecker -v RiskAudit)
```

Expect seven axiom reports and `replaying RiskAudit`.
[RiskAudit.lean](RiskAudit.lean) checks the algebraic identities, an
exchange comparison, affine dominance and the order obstruction after
clearing denominators or using integer ranks. Data extraction and the
optimization programs are checked separately in Python. Codex implemented
and replayed the study and drafted the report. OpenResearch independently
checked mathematical cases and the support decomposition on supplied
aggregates. It had no whale data.
