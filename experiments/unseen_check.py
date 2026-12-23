"""Direct recount from CSV positions, exact comparisons and normal equations."""
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from math import log2
from pathlib import Path
import csv
import sys

import numpy as np


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
codas = defaultdict(list)
with path.open(encoding="utf-8-sig") as f:
    raw = csv.reader(f)
    next(raw)
    for row in raw:
        try:
            day = datetime.strptime(row[6], "%Y-%m-%d").date().isoformat()
        except ValueError:
            continue
        g = list(map(Fraction, row[12:16]))
        if int(row[10]) < 5 or min(g) <= 0:
            continue
        code = tuple("-" if v/u < Fraction(9, 10) else "+" if v/u > Fraction(11, 10) else "="
                     for u, v in zip(g, g[1:]))
        codas[day, row[4]].append(code)
rng = np.random.default_rng(3213)
records = {}
for (day, site), group in sorted(codas.items()):
    if len(group) < 40:
        continue
    for i in range(100):
        chosen = [group[k] for k in rng.choice(len(group), 40, replace=False)]
        seen = Counter(chosen[:20])
        rare = list(seen.values()).count(1)/20
        h = log2(20)-sum(n*log2(n) for n in seen.values())/20
        y = sum(k not in seen for k in chosen[20:])/20
        records[day, site, str(i)] = [1, rare, h, y]

with open(sys.argv[2]) as f:
    rows = list(csv.DictReader(f, delimiter="\t"))
remaining = len(rows)
for exclusion in ("all", "GAL"):
    # Equal weighting is exact here because every eligible day has one site.
    groups = {(d, s) for d, s, i in records if s != exclusion}
    assert len(groups) == len({d for d, s in groups})
    train = np.array([r for (d, s, i), r in records.items() if d < "2000" and s != exclusion])
    fits = []
    for j in (2, 3):
        a = train[:, :j]
        fits.append(np.linalg.solve(a.T @ a, a.T @ train[:, 3]))
    test = {k: v for k, v in records.items() if k[0] >= "2000" and k[1] != exclusion}
    errors = []
    for row in rows:
        if row["exclude"] != exclusion:
            continue
        remaining -= 1
        v = test.pop((row["day"], row["site"], row["draw"]))
        forecasts = [v[1]]+[min(1, max(0, v[:len(c)] @ c)) for c in fits]
        assert abs(float(row["entropy"])-v[2]) < 1e-12 and float(row["target"]) == v[3]
        for name, pred in zip(("raw", "calibrated", "extended"), forecasts):
            assert abs(float(row[name])-pred) < 1e-11
        errors.append([abs(p-v[3]) for p in forecasts])
    assert not test
    print(exclusion, len(train), len(errors), np.mean(errors, axis=0))
assert remaining == 0
print(len(rows), "held-out draws agree")
