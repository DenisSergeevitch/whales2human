# T02 · Conditional first-gap change

[Original test report](../../theories/failed/gap-size.md) · [Frozen plan](plan.md)
· [S01 credit and terms](../../SOURCES.md#s01-dominica-dialogues).
From the repository root, Python 3.10+ standard library, curl, GNU coreutils.
Use a fresh private directory for each arithmetic replay. No manual labels.

```sh
set -eu
D=$(mktemp -d)
curl --max-time 25 -fsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
echo "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  $D/S01.csv" | sha256sum -c -
timeout 15 python3 -I experiments/gap-size/score.py "$D/S01.csv"
timeout 15 python3 -I experiments/gap-size/score.py "$D/S01.csv" --details > "$D/cases.csv"
timeout 15 python3 -I experiments/gap-size/check.py "$D/S01.csv" "$D/cases.csv"
```

Expected 149 distinct targets, equal-date MAE H C F R in milliseconds
40.455672 42.750203 42.530195 42.804883, retire. Details list source
line numbers, observed Y, predictions and absolute errors. Independent
integer-nanosecond reconstruction from adjacent starts checks every
line and forecast (86 worse, 63 better vs H). Same data, same author,
no biological replication. No repository analysis or notebook dependencies.

## Complete replay including both follow-ups

[Combined report](../../theories/failed/gap-size-checks.md) ·
[Second plan](follow-up-plan.md) · [S19A credit](../../SOURCES.md#s19a-retagged-deployment).
Run from the repository root in a POSIX shell with the tools above.

```sh
set -eu
D=$(mktemp -d)
E=experiments/gap-size
curl --max-time 25 -fsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/S01.csv"
curl --max-time 25 -fsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
echo "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  $D/S01.csv" | sha256sum -c -
echo "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  $D/S19A.csv" | sha256sum -c -
timeout 15 python3 -I "$E/score.py" "$D/S01.csv"
timeout 15 python3 -I "$E/score.py" "$D/S01.csv" --details > "$D/cases.csv"
timeout 15 python3 -I "$E/check.py" "$D/S01.csv" "$D/cases.csv"
timeout 15 python3 -I "$E/follow.py" "$D/S01.csv" "$D/S19A.csv"
timeout 15 python3 -I "$E/follow.py" "$D/S01.csv" "$D/S19A.csv" --details > "$D/follow.csv"
timeout 15 python3 -I "$E/verify_follow.py" "$D/S01.csv" "$D/S19A.csv" "$D/follow.csv"
```

Expected H / F mean absolute errors in ms are 40.456 / 42.530 on
149 original cases, 39.798 / 41.641 on 203 including the same 149,
and 7.310 / 16.603 on eight separate 2016 cases. The added subset
alone gives 24.409 / 28.231 on 54 cases. In follow.csv select the
S19A input only for sw103a, S01 otherwise. The added flag marks
recovered S01 cases. Keep both source files and outputs outside Git.
