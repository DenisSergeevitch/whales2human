"""Read only digest-pinned S19A and S429C. Keep absolute locators local."""
from collections import Counter
import csv
from hashlib import file_digest
from itertools import pairwise
from pathlib import Path

from periodic import SEC, ticks

C_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S_HASH = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
REQUIRED = {2, 5, 8, 9, 12, 13, 16, 18, 19, 20, 21, 22, 23, 24, 29, 30}
TAGS = ("sw15_061b","sw15_061c","sw14_119a","sw14_119b","sw15_090a","sw15_090b")


def pin(path, expected):
    with open(path, "rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Unexpected input digest")
    return Path(path)


def inputs(csv_file,click_file):
    with pin(csv_file,C_HASH).open(encoding="utf-8-sig",newline="") as f:
        rows = list(csv.DictReader(f))
    target = sorted((ticks(r["TsTo"]),r["REC"],r["Focal"]) for r in rows if r["Tag"]=="sw061b")
    times = Counter(t for t,_,_ in target)
    def valid(t,f):
        return times[t]==1 and ticks(f or -1) in (0,SEC)
    assert sum(valid(t,f) for t,_,f in target)==1266
    w = [(y-10*SEC,x+10*SEC) for (x,a,f),(y,b,g) in pairwise(target)
         if a==b and valid(x,f) and valid(y,g) and 10*SEC < y-x <= 20*SEC]
    assert len(w)==32 and w[8][1]-w[8][0]==ticks("1.4731")
    c = {}
    for tag in TAGS:
        result = set()
        for r in rows:
            if r["Tag"] != "sw"+tag[-4:]:
                continue
            d = ticks(r["nClicks"])
            if d < 4*SEC or d%SEC:
                continue
            if all(ticks(r.get(f"ICI{i}") or 0)>0 for i in range(1,d//SEC)):
                result.add(ticks(r["TsTo"]))
        c[tag] = sorted(result)
    assert not c["sw15_061c"]
    s = {k:set() for k in TAGS}
    alias = {('"'+k+'"').encode():k for k in TAGS}
    with pin(click_file,S_HASH).open("rb") as f:
        assert next(f).split() == [b'"sss"', b'"tag"', b'"z"']
        for row in f:
            if b'"sw15_0' not in row and b'"sw14_119' not in row:
                continue
            _,t,k,_ = row.split()
            if k in alias:
                s[alias[k]].add(ticks(t.decode()))
    return w, c, {k:sorted(v) for k,v in s.items()}
