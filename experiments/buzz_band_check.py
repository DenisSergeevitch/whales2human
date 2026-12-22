"""Independent S160W recount via exact second offsets and shifted columns."""
import hashlib
from pathlib import Path
import sys
import warnings

import pandas as pd
import rdata

path = Path(sys.argv[1]) / "Supplementary_data.Rdata"
if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"):
    raise ValueError("unexpected S160W")
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    data = rdata.read_rda(path)
m = data["mtab"].copy()
m["base"] = data["fitBool_baseline"]
m["time"] = m.datetime.astype(float)
m["depth"] = m.depth_first.astype(float)
m["buzz"] = m.BUZZ_pres.astype(float)


def tag(name):
    return m[m.ind == "sw19_" + name].sort_values("time").reset_index(drop=True)


counts = []
for pair in ["241a 241b", "244a 245a", "255b 255c", "259a 259b"]:
    for a, b in (pair.split(), pair.split()[::-1]):
        u, v = tag(a), tag(b)
        prior = v.depth.rolling(4)
        nxt = v.depth.shift(-1)
        ok = (v.base.rolling(5).sum().shift(-1) == 5) & v.buzz.shift().notna()
        ok &= (prior.count() == 4) & nxt.notna()
        outcome = (nxt < prior.min()) | (nxt > prior.max())
        ready = (u.base.rolling(2).sum() == 2) & (u.depth.rolling(2).count() == 2)
        cues = pd.Series(u.buzz.where(ready).to_numpy(), index=u.time.to_numpy())
        lag = 75 + ((v.time.iloc[0] - u.time.iloc[0] - 75) % 60)
        flag = cues.reindex(v.time - lag).reset_index(drop=True)
        use = ok & flag.notna()
        cued = use & flag.eq(1)
        row = [use.sum(), (use & outcome).sum(), cued.sum(), (cued & outcome).sum()]
        print(a, b, *row)
        counts.append(row)
print(*map(sum, zip(*counts)))
