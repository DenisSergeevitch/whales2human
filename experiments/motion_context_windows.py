"""T-921. Extend the T-916 reader to eight other S06 tags on known dates."""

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


def cases(root, files=Path(__file__).resolve().parent/'translator/sensors.sha256'):
    files = Path(files)
    if not files.exists():
        files = Path(root)/'experiments/translator/sensors.sha256'
    if sha256(files.read_bytes()).hexdigest()!='5c56d07e72de4f82177781ab387220cd3ed0ee7da5e1f939d237383cb278ce35':
        raise ValueError(files)
    pins = {s[5:9]:(s,h) for h,s in map(str.split,files.read_text().splitlines())}
    for day,tags in sorted(read(root).items()):
        for tag in sorted(tags):
            k = tag[2:]
            if k not in TAGS+ALT:
                continue
            name, digest = pins[k]
            file = Path(root)/'S06'/name
            if sha256(file.read_bytes()).hexdigest()!=digest:
                raise ValueError(file)
            x = loadmat(file, squeeze_me=True, variable_names=['fs','p','pitch','roll','head','A'])
            assert x['fs']==10
            dims = [x[i] for i in ('p','pitch','roll','head')]
            n = min(*(len(z) for z in dims), int(10*(END.get(k,1e9)-30)))
            last = -100*SEC
            proposals = anchors(tags,tag)
            kept = 0
            rejected = Counter()
            for q,p,a in proposals:
                j = q*10//SEC
                if j<120 or j+61>=n:
                    rejected["coverage"]+=1
                    continue
                if q-last<61*SEC//10:
                    rejected["spacing"]+=1
                    continue
                raw = np.array([z[j-120:j+62] for z in dims],float)
                if not np.isfinite(raw).all():
                    rejected["missing"]+=1
                    continue
                acc = np.asarray(x["A"][j-120:j+62],float)
                if acc.shape!=(182,3) or not np.isfinite(acc).all():
                    rejected["acceleration"]+=1
                    continue
                yield day,k,p,a,raw,acc
                last = q
                kept += 1
            print("selection",day,tag,len(proposals),kept,dict(rejected))
