"""Check the simulated counts with integer inequalities and date omission."""
import csv
from collections import defaultdict
from itertools import groupby
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parent))
from first import ACT, HERE, verified_source


def durations(codas):
    by_tag = defaultdict(list)
    with open(codas, newline="", encoding="utf-8") as f:
        for v in csv.DictReader(f):
            if v["Focal"]:
                day = (int(v["Date"][-4:]), int(v["Tag"][2:5]))
                a = float(v["TsTo"])
                by_tag[day, v["Tag"]].append((a, a+float(v["Duration"] or 0), int(float(v["Focal"]))))
    # In this specific input the edge checks in first.py removed no isolated cue.
    selected = []
    for (day, tag), rows in sorted(by_tag.items()):
        series = sorted(rows)
        for k, (a, b, label) in enumerate(series):
            if label == 0 and all(a-end >= 120 for _, end, _ in series[:k]):
                selected.append((day, int(b)+1-int(a)))
    sizes = [len(list(g)) for _, g in groupby(selected, key=lambda v: v[0])]
    field = np.array([[int(q) for q in row.split()[1:]] for row in
                      (HERE/"first.txt").read_text().splitlines() if row.startswith("20")])
    assert sizes == field[:, 0].tolist() and sum(sizes) == 57
    return np.array([q[1] for q in selected]), np.array(sizes), field


def calculate(a, b):
    ratio = lambda x, y: np.log((x.sum(1)+.5)/(y.sum(1)+.5))
    theta = ratio(a, b)
    d = a.shape[1]
    jack = np.stack([ratio(np.delete(a, i, 1), np.delete(b, i, 1)) for i in range(d)])
    half = np.sqrt((d-1)/d*np.sum((jack-jack.mean(0))**2, axis=0))*t.isf(.025, d-1)
    return np.exp(theta), np.exp(theta-half), np.exp(theta+half)


def verify(codas, folder):
    _, parent = verified_source(codas, folder)
    widths, sizes, field = durations(codas)
    for i in (1, 5):
        print("from date totals", *(f"{v[0]:.5f}" for v in calculate(
            field[None, :, i], field[None, :, i+1])))
    rng = np.random.default_rng(264201)
    choice = rng.random((10000, 57))
    offset = (28*rng.random(choice.shape)).astype(int)
    prior = choice < .25
    later = (choice >= .25) & (choice < .75)
    first = np.r_[0, np.cumsum(sizes)[:-1]]
    lines = (HERE/"plant.txt").read_text().splitlines()
    for label, delay in (("prompt", np.full_like(offset, 2)), ("diffuse", offset)):
        # Rapid 10, 20, 30 degree steps cross 15 at sample u+1.
        # Its first comparison starts nine seconds before u.
        before = (prior & (offset >= 9)) | (later & (widths+delay < 9))
        after = later & (delay >= 9)
        for name, left, right in (("onset", prior, later), ("detector", before, after)):
            a, b = [np.add.reduceat(z.astype(int), first, axis=1) for z in (right, left)]
            _, lo, hi = calculate(a, b)
            out = (sum(hi < 2), sum((hi >= 2) & (lo <= 2)), sum(lo > 1))
            saved = next(line for line in lines if line.startswith(label+" "+name))
            assert list(out) == list(map(int, saved.split()[-3:]))
            # One artificial tag for every call, assigned to its original date.
            # Compare directly with the released before/after routine.
            for k in (0, 4999, 9999):
                tags = []
                for j, width in enumerate(widths):
                    ev = np.zeros(1000, bool)
                    if left[k, j]:
                        ev[490] = True
                    if right[k, j]:
                        ev[510] = True
                    tags.append(dict(n=1000, start=0, date=np.searchsorted(first, j, "right")-1,
                                     acts={ACT: (np.ones(1000, bool), ev, None)},
                                     codas=[(500., width-.5, False)]))
                result = parent.around(tags, ACT, 30, text=False)
                np.testing.assert_allclose(result, [lo[k], hi[k]], rtol=1e-9)
            print(label, name, *out)
    print("Four distributions agree, 12 direct interval checks agree")


if __name__ == "__main__":
    verify(*sys.argv[1:])
