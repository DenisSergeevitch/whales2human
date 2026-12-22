"""Independent nominal count from the same three pinned releases. Run after hash check."""
import sys
import zipfile
from pathlib import Path

import pandas as pd
import rdata

root = Path(sys.argv[1])
classes = {**rdata.conversion.DEFAULT_CLASS_MAP, "POSIXct": lambda x, attrs: x}
m = rdata.read_rda(root/"m.Rd", constructor_dict=classes)["mtab"]
r = pd.read_csv(root/"r.csv", usecols=["label", "ind", "sfromtot"])
starts = set(zip(r.ind[r.label == "BUZZ"], r.sfromtot[r.label == "BUZZ"].round(3)))

with zipfile.ZipFile(root/"b.zip") as archive:
    b = pd.read_csv(archive.open("IsojunnoMiller_2018_btab.csv"), low_memory=False)
for group, limit in [("sw05_199", "2005-07-20"), ("sw17_182", "2017-07-02 00:54"),
                     ("sw17_186", "2017-07-06 08:32")]:
    stop = pd.Timestamp(limit, tz="UTC").timestamp()
    sub = m[m.Tag_ID.str.startswith(group) & (m.Start_UTC < stop)]
    depth, marks = {}, {}
    for tag in sub.Tag_ID.unique():
        x = sub[sub.Tag_ID == tag].sort_values("Start_UTC")
        assert x.Start_UTC.diff().dropna().eq(60).all() and x.depth_first.notna().all()
        depth[tag] = x.set_index("Start_UTC").depth_first
        zero = x.Start_UTC.iloc[0]-x.sfromtot.iloc[0]
        marks[tag] = [(round(zero+y.sfromtot, 3), round(zero+y.sfromtot+y.duration, 3),
                       y.duration >= 10, group.endswith("199") or (tag, round(y.sfromtot, 3)) in starts)
                      for y in b[b.ind == tag].itertuples()]
    hits = []
    for tag, z in depth.items():
        for _, block in z.groupby(z.le(20).cumsum()):
            if block.iloc[0] > 20 or block.max() < 100:
                continue
            t = block[block >= 100].index[0]+720
            if block.index[-1] < t or z[t] < 100 or z.index[-1] < t+300:
                continue
            for other, y in depth.items():
                if tag == other or y.index[0] > t-660 or y.index[-1]+60 <= t:
                    continue
                pair = []
                for lo in (60, 360):
                    options = [q for q in marks[other] if lo <= t-q[1] < lo+300]
                    if not options:
                        break
                    s,e,long,ok = max(options, key=lambda q: (q[1], -q[0]))
                    if not ok or any(abs(u-s)<=1 and abs(v-e)<=1 and v<=t
                                     for k in marks if k != other for u,v,*_ in marks[k]):
                        break
                    pair.append(long)
                if len(pair) == 2:
                    hits.append((tag,t,pair[0] != pair[1]))
    print(group, len(hits), len(set(h[:2] for h in hits)), sum(h[2] for h in hits))
