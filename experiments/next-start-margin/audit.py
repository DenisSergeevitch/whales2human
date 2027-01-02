"""Audit outcome availability in the T-5595 strict score. See plan.md."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
import sys

import numpy as np
from scipy.stats import rankdata

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root / "experiments/next-caller-form"), str(root / "tools")]
import score

raw = score.load(sys.argv[1])
eligible = [r for r in raw if r["next"]]
rows = score.clean(eligible)
print("rows, successors, strict", len(raw), len(eligible), len(rows))
y = np.array([int(r["whale"] != r["next"]["whale"]) for r in rows])
days = np.array([r["day"] for r in rows])
s, _ = score.forecast(score.table(rows, "timing without R"), y, days)
parent = score.within_auc(rows, y, s)["mean"]
print("parent", round(parent, 6))
assert len(rows) == 3141 and abs(parent - .5372) < .001


def audit(mode):
    later = []
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        end = Decimal(str(r["d"]))
        if mode == "gaps":
            end = sum(Decimal(str(g)) for g in r["g"][:r["n"] - 1])
        later.append(Decimal(str(r["next"]["t"])) > Decimal(str(r["t"])) + end)
        if mode != "bout" or r["bout"] == r["next"]["bout"]:
            groups[r["own"]].append(i)

    # Rows are dates, columns are pairs with an observed outcome and pairs
    # with both outcomes later. Track pair count, weight and centered credit.
    parts = defaultdict(lambda: np.zeros((2, 3)))
    support = [0, 0]
    examples = {}
    for ids in groups.values():
        pos = [i for i in ids if y[i]]
        neg = [i for i in ids if not y[i]]
        if not pos or not neg:
            continue
        support[0] += 1
        support[1] += len(ids)
        block = np.zeros((2, 3))
        for i in pos:
            for j in neg:
                k = int(later[i] and later[j])
                value = np.sign(s[i] - s[j]) / 2
                block[k] += [1, 1 / len(ids), value / len(ids)]
                examples.setdefault((k, value), (rows[i]["line"], rows[j]["line"]))
        # Recount by rank sums on all pairs and on later pairs alone.
        for only_later in [False, True]:
            ix = [i for i in ids if later[i] or not only_later]
            a = y[ix].sum()
            b = len(ix) - a
            u = rankdata(s[ix])[y[ix] == 1].sum() - a * (a + 1) / 2
            check = [a*b, a*b / len(ids), (u - a*b/2) / len(ids)]
            np.testing.assert_allclose(block[int(only_later):].sum(0), check, atol=1e-10)
        parts[days[ids[0]]] += block

    total = sum(parts.values())
    w = total[:, 1].sum()
    print(mode, "kept, mixed groups, mixed cues", sum(map(len, groups.values())), *support)
    print("pairs, weight, AUC, contribution")
    for n, weight, gain in total:
        print(int(n), round(weight, 5), round(.5 + gain/weight, 6), round(gain/w, 6))
    if mode == "duration":
        assert np.isclose(.5 + total[:, 2].sum()/w, parent)
        print("examples (later, centered credit): changed, unchanged lines", examples)
        print("date, observed and later contributions to full AUC")
        for day, part in sorted(parts.items()):
            print(day, *np.round(part[:, 2]/w, 6))
    shares = []
    for t in [total] + [total - part for part in parts.values()]:
        assert min(t[:, 1]) > 0 and t[:, 2].sum() > 0
        shares.append(t[1, 2]/t[:, 2].sum())
    print("later share, deletion min/max", *np.round([shares[0], min(shares[1:]), max(shares[1:])], 5))


for variant in ["duration", "gaps", "bout"]:
    audit(variant)
