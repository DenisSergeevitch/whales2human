"""Recount first-click distances, held Fork labels and widest follow-up."""
import contextlib
import io
import sys
from collections import Counter, defaultdict
from math import log, sqrt
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import minimal_vowels as parent
from spectral_change import rows


def check(root):
    with contextlib.redirect_stdout(io.StringIO()):
        keep = {i: c for i, c in parent.read(root).items() if c.agrees}
    # Reuse eligibility only. Reread the power bins rather than fitted templates.
    index = {r['codaNUM2018']: i for i, r in enumerate(rows(root, parent.entry.TIMES), 2)
             if i in keep and keep[i].rhythm == '1+1+3'}
    data = defaultdict(dict)
    for r in rows(root, 'clickspec.csv'):
        key, k = r.pop('codanum'), int(r.pop('clicknum'))
        if key in index and k <= 3:
            power = [log(float(v)) for hz, v in r.items() if 1000 <= float(hz) < 10000]
            center = mean(power)
            data[index[key]][k] = [v-center for v in power]

    def distance(x, y):
        return sqrt(mean((a-b)**2 for a, b in zip(x, y, strict=True)))

    for a, b in [(1683, 1717), (1683, 1701), (1689, 1701), (1689, 1712)]:
        print(a, b, distance(data[a][1], data[b][1]))
    vectors = {i: d[1]+d[2]+d[3] for i, d in data.items()}
    templates = {}
    for label in 'ai':
        training = []
        for tag in ('119b', '061b', '090a'):
            sample = [v for i, v in vectors.items() if keep[i].tag == tag
                      and keep[i].name != 'FORK' and keep[i].label == label]
            print(label, tag, len(sample))
            training.append(list(map(mean, zip(*sample))))
        templates[label] = list(map(mean, zip(*training)))
    confusion = Counter()
    for i, v in vectors.items():
        if keep[i].tag == '085a':
            assert keep[i].name == 'FORK'
            d = {s: distance(v, t) for s, t in templates.items()}
            assert d['a'] != d['i']
            if i in (1691, 1721):
                print(i, d)
                assert min(d, key=d.get) == keep[i].label
            elif i not in (1683, 1717):
                confusion[keep[i].label+min(d, key=d.get)] += 1
    print('held date', confusion)
    assert confusion == {'aa': 47, 'ai': 18, 'ii': 17}

    # Directly enumerate every timing-eligible pair with both follow-ups.
    ref = [c for c in keep.values() if c.isolated and c.target in ('other', 'wearer')]
    follow = []
    for a in ref:
        for b in ref:
            if a.label != 'a' or b.label != 'i':
                continue
            if (a.tag, a.rec, a.name, a.rhythm, a.history) != (b.tag, b.rec, b.name, b.rhythm, b.history):
                continue
            if len(a.gaps) != len(b.gaps) or abs(a.time-b.time) < 10**10:
                continue
            if abs(a.pitch-b.pitch) > 30 or abs(a.depth-b.depth) > 10:
                continue
            if abs(sum(a.gaps)-sum(b.gaps)) > 60_000_000:
                continue
            if max(abs(x-y) for x, y in zip(a.gaps, b.gaps)) <= 30_000_000:
                follow.append((a.row, b.row, a.target, b.target))
    print('all eligible edges', follow)
    # Three disjoint witnesses and a three-vertex cover certify the maximum.
    assert {(1685, 1721), (2022, 2026), (2023, 2018)} <= {(a, b) for a, b, _, _ in follow}
    assert all(i in (2022, 2023) or j == 1721 for i, j, _, _ in follow)
    assert [(i, j) for i, j, a, b in follow if a != b] == [(1685, 1721)]


if __name__ == '__main__':
    check(Path(sys.argv[1]))
