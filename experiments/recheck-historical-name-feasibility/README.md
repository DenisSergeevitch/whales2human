# Reproduce T-3128

[Result](../../theories/current/historical-name-feasibility.md) · [Frozen plan](plan.md) · [Audit](score.py) · [Independent replay](check.py)

Run from the repository root with Python 3.11 or later. Keep the pinned, already published joined output outside the tracked paths. The commands assume the slot's sibling private directory exists. Both programs check SHA-256 `edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774`. A checkout lacking the pinned revision can take the same bytes from [T-2547's output](https://github.com/NikitaZhidkov/whales2human/blob/36359c6c0e1e001c51a33647d2d7ace9a86c2b85/experiments/photo-names/output.txt) and pass its local path to both programs.

```powershell
python -I -c "import pathlib, subprocess; pathlib.Path('../private/photo-names.txt').write_bytes(subprocess.check_output(['git', 'show', '8f90e2d502a94403471a2b97830e937c86f29dc1:experiments/photo-names/output.txt']))"
python -I experiments/recheck-historical-name-feasibility/score.py ../private/photo-names.txt
python -I experiments/recheck-historical-name-feasibility/check.py ../private/photo-names.txt
```

Expect five long-gap queries on four dates, four with an empty correct-name region. Giving dates equal weight yields `3/4` impossible with an omit-date range of `1/4` to `1`. Expect `right=0 wrong=0 refused=16` for the full strict gate comparison. Fractions in the width and displacement columns are in milliseconds.

The first implementation tests the points and intervals of a partition defined by every rival's exclusion boundaries. The independent replay subtracts the open rival intervals one by one and builds its earlier galleries incrementally. Each accepts an optional `--private-details` flag for the 29 query decisions and 17 replays after leaving out a date. Keep that output local. No manual cases, raw workbook or sound recording is needed.
