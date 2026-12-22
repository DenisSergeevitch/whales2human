"""T-936. T-921 selection plus two omitted dates and a native-grid check."""

import csv
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat


SEC = 10_000_000
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    rec: str
    start: int
    gaps: tuple
    identity: int
    focal: bool
    other: bool
    ipis: tuple

    @property
    def known(self):
        return self.focal and self.identity != 9999

    @property
    def end(self):
        return self.start + sum(self.gaps)


def read(root):
    path = Path(root) / "S19A" / "retag.csv"
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A input version")
    days = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
            day = date(int(y), int(m), int(d))
            tag = r["Tag"]
            if int(tag[2:5]) != day.timetuple().tm_yday:
                raise ValueError(f"Inconsistent date on S19A row {row}")
            n = int(r["nClicks"])
            gaps = tuple(round(float(r[f"ICI{i}"] or 0)*SEC) for i in range(1, min(n, 41)))
            if not 3 <= n <= 41 or min(gaps) <= 0:
                gaps = ()
            identity = int(r["IDN"])
            focal = r["Whale"] == "1" and r["Focal"] == "1.0" and identity > 0
            other = r["Whale"] == "2" and r["Focal"] == "0.0" and identity == 0
            ipis = tuple(float(r[f"IPI{i}"] or 0) for i in range(1, 5))
            call = Call(row, r["REC"], round(float(r["TsTo"])*SEC), gaps,
                        identity, focal, other, ipis)
            days[day.isoformat()][tag].append(call)
    return days


TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b': 26830, '078a': 35600, '085a': 34260, '106a': 30655, '119a': 33470}


def anchors(tags, tag):
    calls = sorted(tags[tag], key=lambda c: (c.start, c.row))
    counts = Counter((x.rec,x.start) for x in calls)
    others = [x for name,lst in tags.items() if name!=tag for x in lst if x.focal and x.gaps]
    own = [r.start for r in calls if r.focal]
    prior = {}
    out = []
    for a in calls:
        if '_' not in a.rec or counts[a.rec,a.start]>1 or len(a.gaps)<3 or min(a.gaps[:3])<SEC//100:
            continue
        q = a.start+sum(a.gaps[:3])
        if a.known:
            if not any(len(x.gaps)==len(a.gaps) and
                       max(abs(u-v) for u,v in zip(x.gaps,a.gaps))<SEC//500 for x in others):
                prior.setdefault(a.rec,[]).append(a)
        elif a.other and not any(a.start-SEC<=s<=q for s in own):
            p = next((p for p in reversed(prior.get(a.rec,[]))
                      if p.start+sum(p.gaps[:3])<a.start and a.start-p.start<=60*SEC),None)
            if p is not None:
                out.append((q,p,a))
    return sorted(out, key=lambda row:(row[0],row[2].row))


ALT = '106b 114b 119b 078b 078c 090b 091b 100b'.split()
END.update({'106b':32175,'114b':23390,'119b':31620,'090b':32485})


OMITTED = ["133a","134a"]


def check_clocks(path,days):
    """Check S01 versus S19A. Never shift S19A."""
    path = Path(path)
    if sha256(path.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
        raise ValueError(path)
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for day,tag in (("2016-05-12","sw133a"),("2016-05-13","sw134a")):
        original = [r for r in rows if r["REC"].startswith(tag)]
        retag = days[day][tag]
        matched = set()
        shifts = Counter()
        for r in original:
            gaps = [round(float(r[f"ICI{i}"])*SEC) for i in range(1,int(r["nClicks"]))]
            match = [c for c in retag if c.rec==r["REC"] and len(c.gaps)==len(gaps)
                     and all(abs(a-b)<=SEC//1000 for a,b in zip(gaps,c.gaps))]
            if len(match)==1:
                c = match[0]
                matched.add(c.row)
                shifts[round(float(r["TsTo"])*SEC)-c.start] += 1
        print("S01-S19A",day,tag,len(original),len(retag),len(matched),
              {d/SEC:n for d,n in shifts.items()})
        if tag=="sw133a":
            assert len(original)==len(retag)==len(matched)==52
            assert shifts=={74_463_355_000:52}


def cases(root, s01, files=Path(__file__).resolve().parent/'translator/sensors.sha256', linear=False):
    files = Path(files)
    if not files.exists():
        files = Path(root)/'experiments/translator/sensors.sha256'
    if sha256(files.read_bytes()).hexdigest()!='5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35':
        raise ValueError(files)
    pins = {s[5:9]:(s,h) for h,s in map(str.split,files.read_text().splitlines())}
    days = read(root)
    check_clocks(s01,days)
    assert set(days["2016-05-12"])=={"sw133a","sw133b"}
    assert set(days["2016-05-13"])=={"sw134a"}
    assert sum(len(t) for t in days.values())==23
    for day,tags in sorted(days.items()):
        for tag in sorted(tags):
            k = tag[2:]
            if k=="133b":
                assert not anchors(tags,tag)
                print("no anchors",day,k,len(tags[tag]))
            if k not in TAGS+ALT+OMITTED or (linear and k!="134a"):
                continue
            name, digest = pins[k]
            file = Path(root)/'S06'/name
            if sha256(file.read_bytes()).hexdigest()!=digest:
                raise ValueError(file)
            x = loadmat(file, squeeze_me=True, variable_names=['fs','p','pitch','roll','head','A'])
            rate2 = 25 if k=="134a" else 20
            assert x['fs']==rate2/2
            dims = [x[i] for i in ('p','pitch','roll','head')]
            n = min(*(len(z) for z in dims), len(x["A"]), int(rate2/2*(END.get(k,1e9)-30)))
            if k in OMITTED:
                print("coverage",k,rate2/2,(n-1)*2/rate2,"last >20 m",
                      np.flatnonzero(dims[0]>20)[-1]*2/rate2)
            last = -100*SEC
            proposals = anchors(tags,tag)
            kept = 0
            rejected = Counter()
            for q,p,a in proposals:
                j = q*rate2//(2*SEC)
                # Units of 1/20 native tick. Ties go to the later sample.
                ticks = np.r_[20*j+rate2*np.arange(-120,1),
                              20*(j+1)+rate2*np.arange(61)]
                if ticks[0]<0 or ticks[-1]>(n-1)*20:
                    rejected["coverage"]+=1
                    continue
                if q-last<61*SEC//10:
                    rejected["spacing"]+=1
                    continue
                def sample(z):
                    if not linear:
                        return np.asarray(z[(ticks+10)//20],float)
                    low,high = ticks//20,(ticks+19)//20
                    w = (ticks%20/20).reshape((-1,)+(1,)*(z.ndim-1))
                    return (1-w)*z[low]+w*z[high]
                raw = np.array([sample(z) for z in dims])
                if not np.isfinite(raw).all():
                    rejected["missing"]+=1
                    continue
                acc = sample(x["A"])
                if acc.shape!=(182,3) or not np.isfinite(acc).all():
                    rejected["acceleration"]+=1
                    continue
                if k in OMITTED:
                    print("holdout",day,k,p.row,a.row,q/SEC,j*2/rate2,(j+1)*2/rate2,
                          ticks[-1]/(10*rate2),p.identity)
                yield day,k,p,a,raw,acc
                last = q
                kept += 1
            print("selection",day,tag,len(proposals),kept,dict(rejected))
