"""S09 timing subset. Hashes cover the exact gzip files, not unpacked CSVs."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import gzip
import numpy as np

HASH = {
    'voices': 'eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1',
    'delays': 'c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5',
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
}
NAMES = ('A1', 'A2', 'A3', 'C', 'B1', 'B2', 'B3')
BLOCK = 100000
MINUTE = 6*BLOCK


def content(root, name):
    path = Path(root)/(name+'.csv.gz')
    assert sha256(path.read_bytes()).hexdigest() == HASH[name]
    with gzip.open(path, 'rt', newline='') as f:
        yield from csv.DictReader(f)


def number(s, scale):
    v = D(s)*scale
    assert v == int(v)
    return int(v)


def key(r):
    return int(r['time']), r['site'], r['way']


@dataclass
class Train:
    line: int
    site: str
    time: int
    night: str
    voice: int
    gap: int
    n: int
    offsets: dict
    clicks: np.ndarray | None


def sample(root):
    anchors = {}
    for site in 'AB':
        for r in content(root, 'decisive-'+site):
            assert r['site'] == site
            if r['hydrophone'] != site+'1':
                continue
            assert key(r) not in anchors
            marks = np.array([number(z, 10) for z in r['clicks'].split()])
            assert np.all(np.diff(marks) > 0)
            anchors[key(r)] = marks
    seen, trains = set(), []
    stream = zip(content(root, 'voices'), content(root, 'delays'), strict=True)
    for line, (r, s) in enumerate(stream, 2):
        k = key(r)
        assert k == key(s) and k not in seen
        seen.add(k)
        x = anchors.get(k)
        if x is not None:
            assert len(x) == int(r['clicks'])
            if x[0] < 0 or x[-1] >= MINUTE:
                x = None
        if not (D(r['share']) < D('.30') and D(r['quality']) >= 2
                and D(r['voice']).is_finite() and D(r['voice']) > D('5.75')):
            continue
        night = date(1970, 1, 1) + timedelta(days=(k[0]+14400)//86400-1)
        dt = {h: number(s[h], 100) for h in NAMES if s[h]}
        trains.append(Train(line, k[1], k[0], night.isoformat(), number(r['voice'], 1000),
                            number(r['gap'], 1000), int(r['clicks']), dt, x))
    assert set(anchors) <= seen
    return trains


def paired(trains):
    groups = defaultdict(list)
    for t in trains:
        groups[t.night, t.site, t.time].append(t)
    for _, batch in sorted(groups.items()):
        yield from combinations(batch, 2)


def label(a, b, skip=False, floating=False):
    sensors = a.offsets.keys() & b.offsets.keys()
    if skip:
        sensors.discard(a.site+'1')
    if len(sensors) < 4:
        return 'few'
    d = sorted((a.offsets[h]/100-b.offsets[h]/100 if floating
                else a.offsets[h]-b.offsets[h]) for h in sensors)
    best = max(sum(lo <= v <= lo+(1.5 if floating else 150) for v in d) for lo in d)
    return '+' if best >= 4 else '-' if best <= 2 else '?'


def exposed(x, y):
    a = np.bincount(x//BLOCK, minlength=6)
    b = np.bincount(y//BLOCK, minlength=6)
    return ((a >= 2) & (b >= 2)).sum() >= 2
