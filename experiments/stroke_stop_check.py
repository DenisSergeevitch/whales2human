import hashlib
import sys
from pathlib import Path

import pandas as pd
import rdata


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb":
    raise ValueError("Wrong S148M release")
m = rdata.read_rda(path)["mtab"]


def history(name):
    g = m.loc[m.Tag_ID == name].copy()
    assert g.Start_UTC.diff().dropna().eq(60).all()
    fields = ["depth_first", "depth_mean", "pitch_mean", "fl_rate", "nBUZZ", "BUZZ_prop", "RC_prop"]
    valid = g.Session.eq("Baseline") & g[fields].notna().all(axis=1)
    g["complete"] = valid.rolling(5).sum().eq(5)
    g["row"] = g.index
    g["active"] = g.fl_rate.shift().ge(3) & g.fl_rate.shift(2).ge(3)
    g["regular"] = g.RC_prop.shift().ge(45)
    g["clean"] = (g.nBUZZ.eq(0) & g.BUZZ_prop.eq(0)).rolling(2).sum().eq(2)
    return g


for day, expected in [("182", [45, 1, 0, 0]), ("186", [89, 1, 2, 0])]:
    frames = []
    for first, second in ["ab", "ba"]:
        a, b = [history("sw17_"+day+x) for x in (first, second)]
        a["available"] = a.Start_UTC + 120
        b = b[b.complete.shift(fill_value=False) & b.active & b.depth_first.ge(100)
              & b.Session.eq("Baseline") & b.fl_rate.notna()]
        joint = pd.merge_asof(b, a, left_on="Start_UTC", right_on="available",
                              tolerance=59.999, suffixes=("_b", "_a"))
        frames.append(joint[joint.complete_a.eq(True) & joint.depth_first_a.ge(100)
                            & joint.clean_a.eq(True) & joint.regular_a.eq(True)])
    kept = pd.concat(frames)
    cue = kept.RC_prop_a.le(15)
    stop = kept.fl_rate_b.eq(0)
    assert kept.row_b.is_unique
    assert [len(kept), cue.sum(), stop.sum(), (cue & stop).sum()] == expected
    print(day, expected)
    for row in kept[cue | stop].itertuples():
        print(int(row.row_a), row.row_b, row.Start_UTC_b-row.Start_UTC_a-60, row.fl_rate_b)
