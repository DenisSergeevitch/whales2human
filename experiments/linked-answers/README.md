# Reuse of an answer in a later forecast

[T-965 results and counterexamples](../../theories/current/linked-answers.md)
· [first plan](../reused-outcomes-plan.md) · [width proof](width.md)

[S01](../../SOURCES.md#s01-dominica-dialogues) is the dialogue table
of Sharma et al. (2024), Project CETI and Dominica Sperm Whale Project.
[S19A](../../SOURCES.md#s19a-retagged-deployment) is the retagging by
Assayag, Gero, Paradise and Diamant (2026) of DSWP recordings, including
overlapping days. Neither table has an identified standalone dataset
license here. Download separately under the linked terms. SHA-256 for S01
`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`,
S19A `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Known stop flags come through W02 [dive.py](../dive.py) from
[Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
They are suspected releases. No raw sensor files used.

## Reproduction

Use a clean checkout containing this contribution. Tested with Python
3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Original plans and calculation
code by @eugeneasib ([#298](https://github.com/DenisSergeevitch/whales2human/pull/298)) and @weals-theater ([#604](https://github.com/DenisSergeevitch/whales2human/pull/604), [#664](https://github.com/DenisSergeevitch/whales2human/pull/664),
[#697](https://github.com/DenisSergeevitch/whales2human/pull/697), [#722](https://github.com/DenisSergeevitch/whales2human/pull/722)) are pinned below. These are previous PR snapshots
outside the main tree. First download and inspect. The second command
block **executes** those sources, so use an isolated environment without
credentials. Each wrapper checks the source hash before use. Data readers
check input hashes. Keep inputs and new outputs outside the checkout.

```sh
D=$(mktemp -d)
mkdir -p "$D/S01" "$D/S19A"
f=sperm-whale-dialogues.csv
g=dswp-2014-2016-retagged-maor-2025.csv
curl -fLsS "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/$f" -o "$D/S01/$f"
curl -fLsS "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/$g" -o "$D/S19A/$g"
C="$D/methods"
mkdir "$C"
curl -fLsS "https://raw.githubusercontent.com/eugeneasib/whales2human/f5b5c2e66691b219e96e8fdb9cb0768cfa490fd9/experiments/other_count.py" -o "$C/other_count.py"
curl -fLsS "https://raw.githubusercontent.com/weals-theater/whales2human/60a5ceff9c81f6634451f0a9b524ae8437be3b3a/experiments/missed_beat.py" -o "$C/missed_beat.py"
curl -fLsS "https://raw.githubusercontent.com/weals-theater/whales2human/d6ed8fa4d17e91359fcc586014f21ebcdfdf943c/experiments/opening_width.py" -o "$C/opening_width.py"
curl -fLsS "https://raw.githubusercontent.com/weals-theater/whales2human/2c5252e670230e250e82792b0a65bf3d1369f2fe/experiments/rhythm-bend.py" -o "$C/rhythm-bend.py"
curl -fLsS "https://raw.githubusercontent.com/weals-theater/whales2human/0ad7a9947a7ff940242063d3a552cae210bf3e6b/experiments/stale_gap.py" -o "$C/stale_gap.py"
```

```sh
sh experiments/linked-answers/run.sh "$D" "$C" "$D/results"
```

No hand labels or notebook. Script arguments and output filenames
are in [run.sh](run.sh). Row numbers count the CSV header except for
#697, which numbers observations from 1. Preserve each source's tag
choice, readiness, role definitions, cross-view screens, near-click
filters and REC policy. Other views supply checks only. Release screens
follow the parent, including the separate unfiltered #298 comparison.
#697 used its own 12-tag list without the W02 cut. Dates overlap other
projects. None of the later scores is untouched validation.

| Output | What to check |
| --- | --- |
| count.txt | #298. Three panels (no screen, 0 s and 30 s). Seven dates and sw103a separately. First mean columns are observed, free and linked gains. Native sign test, synthetic refit and remove-one-date refits. |
| stale.txt | #722. Early then later. The first three mean columns compare the switch to latest under actual, free and copied answers. The remaining columns are linked gains vs median, inverse and shifts. Native replay must agree. |
| reissue.txt | #722. Four and five synthetic early edits and one later edit. Check changes to the latest forecast and the minimum deletion score. |
| width.txt, features.txt | #664. Early and later tables. Integer refit upper bounds over 408 and 2,136 boxes. |
| binary.txt | #697 reports **fractions** for relative gain. #604 reports absolute savings. The two neighbor-constrained columns apply only to development. Later cases never train another forecast here. |

All score omissions keep original features and estimates unless marked
refit. #298 additionally uses ten S19A transfer examples. #604 and #664
use seven development and seven later tags on S19A, including 119a
rather than 119b. #722 uses S01 on seven plus six. #697 uses S19A for
the primary test and S01 in the original exact-match control. No pooling
across these views or claims of new encounters.

The parent selectors supply case definitions. Independent checks during
development included a second least-squares solve for #298 and #697,
direct rational arithmetic for #722 and the #604 gain certificates,
and checking #664 histories and the piecewise bound against enumeration.
The published scripts check selected IDs, input consistency and direct
scores as appropriate. For #604 a feasible binary vector and a dual
upper bound are checked numerically on each deletion. The sign-flip
challenge, numerical-input and width refits, contradiction counts and
synthetic edits are post hoc. They do not estimate plausible label error.
The examples were sought to break an overbroad claim.
