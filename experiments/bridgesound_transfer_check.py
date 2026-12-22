"""Independent reconstruction with fractions and CSV columns by position."""

from collections import defaultdict
import csv
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys


def data(name, pin):
    path = Path(sys.argv[1]) / name
    assert sha256(path.read_bytes()).hexdigest() == pin
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))[1:]


def load(n):
    src = data("S03/codasp.galapagos.20260423.csv",
               "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d")
    spec = data("S58B/codasp.csv", "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b")
    meta = data("S58B/codamd.csv", "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    cat = data("S01/DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    tags = data("S19A/dswp-2014-2016-retagged-maor-2025.csv",
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pac = defaultdict(list)
    for r in src:
        pac[date.fromisoformat(r[12])].append(r[1])
    old = {r[0]: r for r in cat}
    spans = {r[0]: F(r[4]) for r in meta}
    words = {r[0]: (i, r[1]) for i, r in enumerate(spec, 2)}
    byday = defaultdict(lambda: defaultdict(list))
    for r in tags:
        k = r[13]
        if k not in words or k not in old or k not in spans:
            continue
        line, word = words[k]
        if len(word) < n or F(r[15]) != len(word) or F(old[k][2]) != len(word):
            continue
        if any(c not in "ai" for c in word):
            continue
        dd, mm, yyyy = map(int, old[k][1].replace("-", "/").split("/"))
        d = date(yyyy, mm, dd)
        if d.toordinal()-date(yyyy, 1, 1).toordinal()+1 != int(r[0][2:5]):
            continue
        nums = [spans[k], F(r[2]), F(old[k][3])]
        if max(nums)-min(nums) <= F(1, 1000):
            byday[d][r[0]].append((line, word))
    main, alt = {}, {}
    for d, group in sorted(byday.items()):
        tag = max(sorted(group), key=lambda x: len(group[x]))
        main[d] = group[tag]
        alt[d] = group[sorted(group)[-1]]
    return dict(sorted(pac.items())), main, alt


pac, main, alt = load(5)
train = [w[:5] for d in sorted(pac)[:12] for w in pac[d] if len(w) >= 5 and set(w[:5]) <= set("ai")]
assert len(train) == 213
with open(sys.argv[2]) as f:
    raw = list(csv.DictReader(f, delimiter="\t"))
records = {(r["sample"], int(r["line"])): r for r in raw}
assert len(records) == len(raw)
for panel, groups in (("primary", main), ("alternate", alt)):
    byday = defaultdict(list)
    diff = defaultdict(list)
    for d, v in groups.items():
        for i, full in v:
            w = full[:5]
            record = records.pop((panel, i))
            assert str(d) == record["day"]
            near = [s for s in train if s[1::2] == w[1::2]]
            p = F(1+sum(s[2] == "a" for s in near), 2+len(near))

            def update(rows):
                return (8*p+sum(s[2] == "a" for s in rows))/(len(rows)+8)

            q = update([s for s in near if sorted(s[::4]) == sorted(w[::4])])
            z = update([s for s in near if s[::4] == w[::4]])
            assert w[::4] == record["edge"] and w[1::2] == record["pair"]
            y = int(w[2] == "a")
            assert y == int(record["target"])
            for key, x in zip(("near", "count", "ordered"), (p, q, z)):
                assert abs(float(record[key])-float(x)) < 1e-14
            loss = [(x-y)**2 for x in (p, q, z)]
            byday[d].append(loss)
            if w[0] != w[4]:
                diff[d].append(loss)
    for name, sample in (("all", byday), ("opposite", diff)):
        means = [list(map(fmean, zip(*v))) for v in sample.values()]
        print(panel, name, sum(map(len, sample.values())), *map(fmean, zip(*means)))
assert not records
print(len(raw), "rows verified")
