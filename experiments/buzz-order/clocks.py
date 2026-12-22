"""Post hoc T-1180 sensitivity. Read the scorer's private CSV only."""
import itertools
import sys

import numpy as np
import pandas as pd


rows = pd.read_csv(sys.argv[1], dtype={"group": str})
offsets = [-15, 0, 15]
# Require exactly the same B minute across all scenarios in either direction.
views = [rows[rows.offset == s].set_index(["group", "b", "br"], verify_integrity=True)
         for s in offsets]
keys = views[1].index.intersection(views[0].index).intersection(views[2].index)
early, nominal, late = (v.loc[keys] for v in views)
for other in (early, late):
    assert nominal.a.equals(other.a) and nominal.y.equals(other.y)
print("common B targets", len(keys))
for view in (early, nominal, late):
    table = view.groupby(["group", "b"]).gain.agg(["size", "mean"])
    table["lag"] = view.groupby(["group", "b"]).lag.first()
    table["changed_A"] = (view.ar != nominal.ar).groupby(["group", "b"]).sum()
    table["changed_X"] = (view.x != nominal.x).groupby(["group", "b"]).sum()
    print("offset", view.offset.iloc[0], "equal gain", view.groupby("group").gain.mean().mean())
    print(table.to_string(float_format="%.9f"))
drop = late.gain - nominal.gain
for group, values in drop.groupby("group"):
    key = values.idxmin()
    print("largest drop", key, values.min())
    for view in (nominal, late):
        print(view.loc[key, ["a", "ar", "k", "x", "y", "d", "m", "gain"]].to_dict())

# Lexical order matches the tag order in the plan. If A is the second
# tag, delaying the first means moving A earlier relative to B.
first = nominal.a.to_numpy() < keys.get_level_values("b").to_numpy()
changes = pd.DataFrame(index=keys)
changes[-15] = np.where(first, early.gain, late.gain)
changes[0] = nominal.gain
changes[15] = np.where(first, late.gain, early.gain)
scores = changes.groupby("group").mean()
print("gain by first tag's relative shift")
print(scores.to_string(float_format="%.9f"))
scenarios = {s: np.mean([scores.loc[g, shift] for g, shift in zip(scores.index, s)])
             for s in itertools.product(offsets, repeat=len(scores))}
print("nonpositive", sum(x <= 0 for x in scenarios.values()), "of", len(scenarios))
for extreme in (min, max):
    case = extreme(scenarios, key=scenarios.get)
    print(case, scenarios[case])
