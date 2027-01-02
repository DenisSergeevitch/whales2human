"""Pinned sources and clocks. Do not copy the recordings into Git."""
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def verify(p, digest):
    with p.open('rb') as f:
        if file_digest(f, 'sha256').hexdigest() != digest:
            raise ValueError(f'wrong input {p.name}')


for line in (HERE/'input.sha256').read_text().splitlines():
    digest, filename = line.split()
    verify(ROOT/filename, digest)
sys.path[:0] = [str(ROOT/'tools'), str(HERE.parent/'norway-clock-decomp')]
import s06
import analyze as ref

OFF = dict(sw14_119a=0, sw14_119b=1870170, sw15_061b=0, sw15_061c=3833840,
           sw15_078a=0, sw15_078b=1224220, sw15_078c=2466840,
           sw15_090a=0, sw15_090b=1449720)
PAIRS = {a+'-'+b: (a, b) for a in OFF for b in OFF if a[:-1] == b[:-1] and a < b}
TAGS = ref.GROUPS['241']
NOR = dict(zip(TAGS, (1567067565400, 1567071795400)))
PINS = {name: h for h, name in (line.split() for line in
        (HERE.parent/'listener-map/inputs.sha256').read_text().splitlines())}


def load(folder, annotations):
    from scipy.io import loadmat
    import numpy as np
    raw = {}
    for tag in OFF:
        f = f'S06/{tag}prh10.mat'
        verify(folder/f, PINS[f])
        m = loadmat(folder/f, variable_names=['p', 'fs'], squeeze_me=True)
        assert m['fs'] == 10 and m['p'].ndim == 1
        limit = 16346 if tag == 'sw15_078c' else s06.END.get(tag, len(m['p'])/10)
        values = m['p'][:round(10*limit)].astype(float)
        for start, end in s06.FAULTS.get(tag, ()):
            values[round(start*10):round(end*10)+1] = np.nan
        raw[tag] = values
    path = folder/'clall.txt'
    verify(path, PINS['clall.txt'])
    clicks = {tag: set() for tag in (*OFF, *annotations)}
    with path.open() as f:
        assert next(f).split()[:2] == ['"sss"', '"tag"']
        for line in f:
            _, s, tag, _ = line.split()
            tag = tag.strip('"')
            if tag in clicks:
                if Decimal(s) < 0:
                    continue
                ms = round(Decimal(s)*1000)
                if tag not in OFF or ms < len(raw[tag])*100:
                    clicks[tag].add(ms)
    return raw, {k: sorted(v) for k, v in clicks.items() if v}


def labels():
    from collections import defaultdict
    import csv
    import gzip

    path = ROOT/'experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz'
    marks = defaultdict(list)
    with gzip.open(path, 'rt') as f:
        for row in csv.DictReader(f):
            tag = row['ind']
            if row['label'] != 'RC' or tag in ('sw10_147a', 'sw19_243a'):
                continue
            start, length = map(Decimal, (row['sfromtot'], row['duration']))
            assert start.is_finite() and length.is_finite() and length >= 0
            marks[tag].append((round(start*1000), round((start+length)*1000)))
    result = {}
    for k, ranges in marks.items():
        out = []
        for a, b in sorted(ranges):
            if out and a <= out[-1][1]:
                out[-1] = out[-1][0], max(out[-1][1], b)
            else:
                out.append((a, b))
        result[k] = out
    return result
