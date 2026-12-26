"""Reconstruct consecutive Monte Carlo samples independently from the two private catalogues."""
from pathlib import Path
from runpy import run_path
from collections import defaultdict
import json
import sys
import numpy as np

base = Path(__file__).parent
calc = run_path(str(base/"pairing.py"))
check = calc["check"]
pacific, dominica, out = sys.argv[1:]
removed = {int(r[k]) for _, r in check["read"]("tools/coda-pairs.csv", "pairs")
           if r["table"] == "DominicaCodas" for k in ("line", "other_line")}
for test, path in (("S02", pacific), ("S01", dominica)):
    rng = np.random.default_rng(352322)
    src = "S01" if test == "S02" else "S02"
    params = [json.loads((Path(out)/f"{src}-census-{k}.json").read_text())["theta"] for k in range(4)]
    cells = check["collect"](path, test, removed)
    full = np.loadtxt(Path(out)/f"{test}-random.txt")
    worst = 0.
    for replicate in range(3):
        # Keep the original cell order, but reconstruct contrasts as log ratios.
        observations = defaultdict(list)
        for key in sorted(cells):
            d = key[0]
            unit = "2015-03-31" if test=="S01" and d=="2015-04-01" else d
            rows = cells[key]
            slots = rng.permutation(len(rows))
            for i, j in zip(slots[::2], slots[1::2]):
                u = check["direction"](rows[i][1], rows[j][1])
                if u is not None:
                    observations[unit].append(u)
        score = check["means"](params, {k:np.array(v) for k, v in observations.items()})
        result = np.mean([s[3]-s[2] for s in score.values()])
        gap = abs(result-full[replicate])
        assert gap < 1e-9, (test, result, full[replicate])
        worst = max(worst, gap)
    print(test, "first three draws, max discrepancy", worst)
