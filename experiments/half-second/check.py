"""Independently enumerate from each A and check both sets of saved forecasts."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path

import numpy as np

DEV = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b".split()
TEST = "sw091b sw097a sw100b sw115b sw133b sw134a sw103a".split()
ms2, buffer = Decimal(".002"), Decimal(".2")
path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"):
    raise ValueError("unexpected CSV")
with path.open(encoding="utf-8", newline="") as stream:
    data = dict(enumerate(csv.DictReader(stream), 2))


def time(x):
    return round(Decimal(x or "0"), 9)


tag = {i: x["Tag"] for i, x in data.items()}
at = {i: time(x["TsTo"]) for i, x in data.items()}
focal = {i for i, x in data.items() if x["Focal"] == "1.0"}
records, views, gaps, clicks = defaultdict(list), defaultdict(list), {}, {}
unsafe = set()
for i, x in data.items():
    records[tag[i], x["REC"]].append(i)
    views[tag[i]].append(i)
    gaps[i] = [time(x.get("ICI%d" % k)) for k in range(1, int(x["nClicks"]))]
    clicks[i] = [at[i]]
    for gap in gaps[i]:
        clicks[i].append(clicks[i][-1] + gap)
    if not x["Focal"] or min(gaps[i]) <= 0:
        unsafe.add(i)
        for j in data:
            if tag[j] == tag[i] and -ms2 <= at[j]-at[i] <= time(x["Duration"])+ms2:
                unsafe.add(j)

for i, j in product(focal, repeat=2):
    if tag[i][:5] == tag[j][:5] and tag[i] != tag[j] and len(gaps[i]) == len(gaps[j]):
        if max(map(abs, (a-b for a, b in zip(gaps[i], gaps[j])))) <= ms2:
            unsafe.add(i)
for deployment in views.values():
    for i, j in product(deployment, repeat=2):
        if i != j and at[j]-ms2 <= at[i] <= clicks[j][-1]+ms2:
            if any(abs(at[i]-u) <= ms2 for u in clicks[j]):
                unsafe.add(i)

expected = {}
for (day, key), group in records.items():
    if day not in DEV + TEST:
        continue
    B = sorted(focal.intersection(group), key=lambda i: (at[i], i))
    A = set(group).difference(B)
    for cue in A - unsafe:
        pos = sum(at[i] < at[cue] for i in B)
        if pos < 2 or pos == len(B):
            continue
        p, b, n = B[pos-2:pos+1]
        if {p, b, n} & unsafe or max(at[n]-at[b], at[b]-at[p]) > 10:
            continue
        delta = at[cue]-at[b]
        k = int(delta)+1
        clock = at[b]+k+buffer
        if k > 7 or clock > at[n] or sum(int(at[i]-at[b]) == k-1 for i in A
                                          if at[i] >= at[b]) != 1:
            continue
        late = int(delta % 1 >= Decimal(".5"))
        y = int(at[n]-clock < 1)
        seen = [u for u in clicks[b] if u < clock]
        recent = sum(0 < at[b]-at[i] <= 10 for i in B)
        older = sum(1 < clock-buffer-at[i] <= 6 for i in A)
        extra = sum(0 < clock-at[i] <= buffer for i in A)
        features = [int(k == h) for h in range(1, 8)] + [
            float(at[b]-at[p]), recent, len(seen), float(clock-seen[-1]), older, extra]
        expected[day, key, p, b, cue, n, k, late, y, int(k > 1 and not extra)] = features


def verify(file, dates):
    actual, halves, delta = {}, defaultdict(list), defaultdict(list)
    for line in Path(file).read_text().splitlines():
        if line.startswith("trial sw"):
            _, day, key, *v = line.split()
            index = (day, key, *map(int, v[:8]))
            assert index not in actual
            actual[index] = list(map(float, v[8:]))
            halves[day, key].append(index[-3])
    assert set(actual) == {i for i in expected if i[0] in dates}
    for day in dates:
        test = [i for i in actual if i[0] == day]
        if not test:
            continue
        train = [i for i in expected if i[0] in DEV and i[0] != day]
        x, u = (np.array([expected[i] for i in keys]) for keys in (train, test))
        y = np.array([i[-2] for i in train])
        p_b, p_c, p_new, gain = np.array([actual[i] for i in test]).T
        for width, saved in [(11, p_b), (13, p_c)]:
            v = x[:, :width]
            sd = np.where(v.std(0) == 0, 1, v.std(0))
            X = np.column_stack([np.ones(len(x)), (v-v.mean(0))/sd])
            # Iteratively reweighted least squares with a ridge pseudo-sample.
            penalty = np.sqrt(10)*np.eye(width+1)[1:]
            coef = np.zeros(width+1)
            for _ in range(25):
                z = X @ coef
                prob = 1/(1+np.exp(-z))
                w = np.sqrt(prob*(1-prob))
                coef = np.linalg.lstsq(np.vstack([X*w[:, None], penalty]),
                                       np.r_[z*w+(y-prob)/w, np.zeros(width)], rcond=None)[0]
            odds = np.exp(coef[0] + ((u[:, :width]-v.mean(0))/sd) @ coef[1:])
            np.testing.assert_allclose(odds/(1+odds), saved, rtol=0, atol=1e-8)
        updated = p_c/(1-p_c) * np.sqrt([2 if i[-3] else .5 for i in test])
        np.testing.assert_allclose(updated/(1+updated), p_new, rtol=0, atol=1e-10)
        d = np.log2(np.where([i[-2] for i in test], p_new/p_c, (1-p_new)/(1-p_c)))
        np.testing.assert_allclose(d, gain, rtol=0, atol=1e-8)
        delta[day] = d.mean()
    mixed = [v for v in halves.values() if len(set(v)) == 2]
    print("verified", len(actual), "gain %.8f" % np.mean(list(delta.values())),
          "mixed recordings", len(mixed), "/", len(halves), "ticks", sum(map(len, mixed)),
          "late/outcome", sorted(Counter((i[-3], i[-2]) for i in actual).items()))

    # Descriptive only, after both scores. Under uniform conditional assignment,
    # each tick gets the late label with the same probability q in its REC x k.
    cells, null, table = defaultdict(list), defaultdict(float), Counter()
    for i in actual:
        cells[i[0], i[1], i[6]].append(i)
        table[int(i[6] >= 2), i[-3], i[-2]] += 1
    counts = Counter(i[0] for i in actual)
    movable, informative, by_day = [], [], Counter()
    for (day, rec, k), group in cells.items():
        q = sum(i[-3] for i in group)/len(group)
        if 0 < q < 1:
            movable.append(len(group))
            if len({i[-2] for i in group}) == 2:
                informative.append(len(group))
                by_day[day] += 1
        for i in group:
            pc = actual[i][1]
            for factor, weight in [(2**.5, q), (2**(-.5), 1-q)]:
                ratio = (factor if i[-2] else 1)/(1-pc+pc*factor)
                null[day] += weight*np.log2(ratio)/counts[day]
    print("first vs later", sorted(table.items()))
    print("distinct anchors", len({i[3] for i in actual}),
          "higher loss", sum(r[-1] < 0 for r in actual.values()))
    print("REC x k", len(cells), "mixed labels", len(movable), sum(movable),
          "mixed labels and outcomes", len(informative), sum(informative),
          "by day", dict(by_day), "expected gain %.8f" % np.mean(list(null.values())))


verify(sys.argv[2], DEV)
verify(sys.argv[3], TEST)
