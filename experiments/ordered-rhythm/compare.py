import pandas as pd, numpy as np, json
from pathlib import Path

for mode in ["motion", "strict", "output", "retrospective"]:

    def get(v):
        a = pd.read_csv(v + "/" + mode + "/cases.csv")
        assert not a.duplicated(["tag", "t"]).any()
        return a

    a, b = get("S19"), get("S01")
    z = a.merge(b, on=["tag", "t"], how="outer", suffixes=["19", "01"], indicator=True)
    z["paired"] = abs(z.start19 - z.start01) <= 0.001
    z["diff"] = z.g2101.fillna(0) - z.g2119.fillna(0)
    z["contrib"] = z.g2101.fillna(0) / len(b) - z.g2119.fillna(0) / len(a)
    z = z.sort_values("contrib", key=abs, ascending=False)
    z.to_csv(mode + ".csv", index=False)
    p = z[z.paired]
    print(
        mode,
        len(p),
        sum(p.y19 != p.y01),
        z._merge.value_counts().tolist(),
        len(z[(z._merge == "both") & ~z.paired]),
    )
    print("contrib", z.groupby(["_merge", "paired"], observed=True).contrib.sum())
    print(
        z[["tag", "t", "start19", "start01", "y19", "y01", "g2119", "g2101", "contrib"]]
        .head(6)
        .round(5)
        .to_string(index=False)
    )
    assert (p.start19 == p.start01).all()
    Path(mode + ".json").write_text(
        json.dumps(p[["tag", "start19", "t"]].values.tolist())
    )

import pandas as pd, numpy as np

x = pd.read_csv("motion.csv")
print(x.iloc[[0, 1, 2]][["n19", "n01", "A19", "A01", "B19", "B01"]])
print(x[x.t.between(9403, 9406)][["t", "g2119", "g2101", "contrib"]])
print(x[x.paired].eval("n19!=n01").sum())
d = pd.concat(
    [
        pd.read_csv(v + "/motion/groups.csv")
        .head(13)
        .set_index("group")[["N", "g21"]]
        .add_suffix(v)
        for v in ["S19", "S01"]
    ],
    axis=1,
)
d.to_csv("dates.csv")
print(d)
idx = np.random.default_rng(4241).integers(13, size=(10000, 13))


def boot(v):
    n = d["N" + v].values
    return (n * d["g21" + v].values)[idx].sum(1) / n[idx].sum(1)


print(np.percentile(boot("S01") - boot("S19"), [2.5, 97.5]))
import json

z = x[x.paired & (x.y19 == x.y01)]
open("same.json", "w").write(json.dumps(z[["tag", "start19", "t"]].values.tolist()))
