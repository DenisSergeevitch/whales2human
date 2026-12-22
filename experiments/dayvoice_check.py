"""Direct hypergeometric enumeration of two ten-call samples."""

from collections import defaultdict
import csv
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from math import comb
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


def distribution(n, h):
    for j in range(11):
        p = F(comb(h, j)*comb(n-h, 10-j), comb(n, 10))
        if p:
            yield j, p


def counts(v):
    return {d: (len(x), sum(s[0] == "a" for s in x)) for d, x in v.items() if len(x) >= 20}


def mean(data):
    return sum(F(h, n) for n, h in data.values())/len(data)


def evaluate(sample, groups, rate):
    scores = []
    for d, (n, h) in groups.items():
        other = {j: values for j, values in groups.items() if j != d}
        q = mean(other) if rate is None else rate
        base, own, swap = F(), F(), F()
        for j, p in distribution(n, h):
            base += p*(q-F(j, 10))**2
            for k, prob in distribution(n-10, h-j):
                own += p*prob*((q+F(k, 10))/2-F(j, 10))**2
            for donors in other.values():
                for k, prob in distribution(*donors):
                    swap += p*prob*((q+F(k, 10))/2-F(j, 10))**2/len(other)
        rec = saved.pop((sample, str(d)))
        assert n == int(rec["n"])
        for key, x in zip(("prior", "baseline", "other", "own"), (q, base, swap, own)):
            assert abs(float(rec[key])-float(x)) < 1e-13
        scores.append((base, swap, own))
    print(sample, len(scores), *map(fmean, zip(*scores)))


with open(sys.argv[2]) as f:
    raw = list(csv.DictReader(f, delimiter="\t"))
saved = {(r["sample"], r["date"]): r for r in raw}
assert len(saved) == len(raw)
pac, main, alt = load(1)
cut = sorted(pac)[12]
prior = mean(counts({d: v for d, v in pac.items() if d < cut}))
test = counts({d: v for d, v in pac.items() if d >= cut})
local = counts({d: [w for _, w in v] for d, v in main.items()})
evaluate("Galapagos", test, prior)
evaluate("Dominica", local, prior)
evaluate("locally-calibrated", local, None)
evaluate("alternate", counts({d: [w for _, w in v] for d, v in alt.items()}), prior)
assert not saved
print(len(raw), "date-panel rows verified")
