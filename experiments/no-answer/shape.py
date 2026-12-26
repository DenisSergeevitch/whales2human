"""Do the tables of tools/no_answer.py keep every coda, and what do their exchanges look like beside the published ones?

  python3 -I experiments/no-answer/shape.py RETAG.csv TABLES

TABLES is the folder that tools/no_answer.py wrote. Checks that each table holds the same codas and that all codas of the tag wearers stand where
they stood, then prints the mean of each world. Needs numpy and pandas.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NAMES = {"exchanges": "exchanges", "two": "with two whales or more", "median_long": "median length of these, s", "starts": "starts of the two longest voices apart, median s",
         "ends": "ends of the two longest voices apart, median s", "both": "part of the time in which both call", "other": "next coda by another whale", "over": "next coda of another whale overlaps",
         "same_type": "next coda of another whale has the same type", "pause": "from coda to coda of one whale, median s", "spread": "the same, width of the middle half, s",
         "self": "codas that overlap one of the same whale, %", "home": "moved codas within 60 s of their old time, %"}


def look(r):
    r = r.sort_values(["REC", "TsTo"], kind="stable")
    exchange = ((r.REC != r.REC.shift()) | (r.TsTo - r.TsTo.shift() > 15)).cumsum()
    groups = r.groupby(exchange)
    whales = groups.Whale.nunique()
    two = whales[exchange].to_numpy() > 1
    after = r.TsTo.shift(-1) - r.TsTo - r.Duration
    other = (r.Whale.shift(-1) != r.Whale) & (exchange.shift(-1) == exchange)
    voices, apart = r.assign(exchange=exchange).groupby(["exchange", "Whale"]).TsTo.agg(["min", "max", "size"]).reset_index(), []
    for _, v in voices[voices.exchange.isin(whales.index[whales > 1])].groupby("exchange"):
        v = v.sort_values("size", ascending=False).iloc[:2]
        if v["size"].min() >= 3:
            a, b = v["min"].to_numpy(), v["max"].to_numpy()
            apart.append((abs(a[0] - a[1]), abs(b[0] - b[1]), max(0, b.min() - a.max()) / (b.max() - a.min())))
    apart, own = np.array(apart), r.groupby(["REC", "Whale"]).TsTo.diff()
    near = own[(own > 0) & (own < 15)]
    itself = (own < r.groupby(["REC", "Whale"]).Duration.shift()) & (own >= 0)
    return dict(exchanges=len(whales), two=(whales > 1).sum(), median_long=(groups.TsTo.max() - groups.TsTo.min())[whales > 1].median(), starts=np.median(apart[:, 0]), ends=np.median(apart[:, 1]),
                both=apart[:, 2].mean(), other=other[two].mean(), over=((after < 0) & other)[two].mean(), same_type=(r.guy_coda_type.shift(-1) == r.guy_coda_type)[other & two].mean(),
                pause=near.median(), spread=near.quantile(.75) - near.quantile(.25), self=100 * itself.mean())


def main():
    if len(sys.argv) != 3 or "--help" in sys.argv:
        sys.exit(__doc__ if "--help" not in sys.argv else print(__doc__))
    old = pd.read_csv(sys.argv[1])
    keys = ["codaNUM2018", "nClicks", *(c for c in old if c.startswith("ICI"))]
    kept, out = old[keys].sort_values(keys).to_numpy(), {"published": [look(old)]}
    for folder in sorted(Path(sys.argv[2]).iterdir()):
        new = pd.read_csv(folder / "retag.csv")
        if not np.array_equal(kept, new[keys].sort_values(keys).to_numpy(), equal_nan=True):
            sys.exit(f"{folder.name}: not the same codas")
        both = new.merge(old[["codaNUM2018", "ICI1", "REC", "TsTo"]], on=["codaNUM2018", "ICI1"], suffixes=("", "_old"))
        stays = (both.REC == both.REC_old) & (abs(both.TsTo - both.TsTo_old) < 1e-6)
        if not stays[both.Focal == 1].all() or len(both) != len(old):
            sys.exit(f"{folder.name}: a coda of a wearer has moved")
        moved = both[(both.Focal != 1) & ~stays]
        home = 100 * ((moved.REC == moved.REC_old) & (abs(moved.TsTo - moved.TsTo_old) < 60)).mean()
        out.setdefault(re.sub(r"\d+$", "", folder.name), []).append(look(new) | {"home": home})
    print(f"{'':52s}" + "".join(f"{f'{k} ({len(v)})':>16s}" for k, v in out.items()))
    for key, name in NAMES.items():
        print(f"{name:52s}" + "".join(f"{np.mean([x[key] for x in v]):16.2f}" if key in v[0] else f"{'':16s}" for v in out.values()))


if __name__ == "__main__":
    main()
