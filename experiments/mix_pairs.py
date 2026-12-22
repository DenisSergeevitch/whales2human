"""T-857 independent check. Enumerate pairs and possible circular alignments."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from statistics import mean
import sys

import pandas as pd


def audit(csv, book):
    x = pd.read_csv(csv, keep_default_na=False)
    x = x.loc[x.codaNUM2018.between(1, 4930)].copy()
    y = pd.read_excel(book, sheet_name="allcodas", usecols=["codaNUM2018", "REC"])
    y = y[y.codaNUM2018.isin(x.codaNUM2018)]
    x = x.merge(y, on="codaNUM2018", validate="one_to_one").sort_values("codaNUM2018")
    assert len(x) == 4930
    x["gaps"] = [tuple(getattr(r, "ICI"+str(i)) for i in range(1, r.nClicks))
                 for r in x.itertuples()]
    x = x.loc[~x.duplicated(["Date", "gaps"], keep=False)
              & x.IDN.str.fullmatch("[0-9]{4}") & ~x.CodaType.str.contains("NOISE")]
    assert not x.duplicated(["Unit", "Date", "codaNUM2018"]).any()
    for mode in ["primary", "five", "same"]:
        results = defaultdict(list)
        for (unit, date), g in x.groupby(["Unit", "Date"]):
            if mode == "five":
                g = g[g.nClicks == 5]
            if not (g.groupby(["nClicks", "IDN"]).REC.nunique() > 1).any():
                continue
            checks = []
            for n, part in g.groupby("nClicks"):
                labels = list(part.CodaType)
                codes = list(part.IDN)
                files = list(part.REC)
                sequences = {c: [v for v, k in zip(labels, codes) if k == c] for c in set(codes)}
                ranks = [codes[:i].count(c) for i, c in enumerate(codes)]
                if len(labels) < 2:
                    continue
                base = agreement(tuple(labels))

                @lru_cache(None)
                def rotate(code, lag):
                    seq = sequences[code]
                    return mean(v == seq[(i+lag) % len(seq)] for i, v in enumerate(seq))

                for i, j in combinations(range(len(labels)), 2):
                    a, b = codes[i], codes[j]
                    if files[i] != files[j] or (mode == "same" and a != b):
                        continue
                    if a == b:
                        fixed = agreement(tuple(sequences[a]))
                        circular = rotate(a, ranks[j]-ranks[i])
                    else:
                        fixed = circular = cross(tuple(sequences[a]), tuple(sequences[b]))
                    checks.append((base, fixed, labels[i] == labels[j], circular))
            if checks:
                results[date].append(tuple(map(mean, zip(*checks))))
        days = [tuple(map(mean, zip(*rows))) for rows in results.values()]
        print(mode, len(days), "base fixed observed rotation", *map(mean, zip(*days)))


@lru_cache(None)
def agreement(seq):
    return mean(x == y for x, y in combinations(seq, 2))


@lru_cache(None)
def cross(a, b):
    return mean(x == y for x in a for y in b)


if __name__ == "__main__":
    audit(*sys.argv[1:])
