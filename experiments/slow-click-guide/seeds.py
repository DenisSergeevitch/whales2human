"""Post hoc: the planned primary score with ten other seeds for the 200 random times per case.

    python3 -I experiments/slow-click-guide/seeds.py

The bootstrap of weeks keeps its seed 0, as in rate.py."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rate  # noqa: E402

seen = 0
for seed in range(1, 11):
    rng = np.random.default_rng(seed)
    x = np.vstack([rate.cases(y, rng)[0] for y in (2022, 2024)])
    E, ei, D, di, w, m, ra, rb = rate.score(x)
    s = ei[1] < 0 and E <= rate.HALF
    seen += s
    print(f"seed {seed:2d}: E {E:+.4f} [{ei[0]:+.3f}, {ei[1]:+.3f}]  {'seen' if s else 'undecided' if ei[0] <= rate.HALF else 'not transferred'}")
print(f"'A drop of the Norwegian size is seen' in {seen} of 10 seeds")
