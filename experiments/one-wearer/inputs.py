"""Input checks and clocks adapted from #5733. Keep all external files outside Git."""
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
NOR.update(sw19_248a=1567658034000, sw19_248b=1567664620000)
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
    clicks = {tag: set() for tag in (*OFF, *NOR, *annotations)}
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


def norway(path):
    """As in #5652. Keep the two 248 instruments including the excluded view."""
    import math
    import recount as qr
    source, _ = ref.load_sources(path)
    other, _ = qr.load_all_inputs(path)
    data = path.read_bytes()
    reader = ref.InertRDX3(data)
    frame = reader.pairs(reader.parse())['mtab']
    cols = {k.val: v for k, v in zip(frame.attr['names'].val, frame.val)}
    levels = [v.val for v in cols['ind'].attr['levels'].val]
    rows = {k: [] for k in NOR}
    cuts = {k: [] for k in NOR}
    for i, index in enumerate(cols['ind'].val):
        k = levels[index-1]
        if k not in rows:
            continue
        t = round(cols['datetime'].val[i]*1000)
        fields = [cols[c].val[i] for c in ref.EXPOSURE_COLS]
        if any(math.isfinite(x) and x > 0 for x in fields):
            cuts[k].append(t)
        rows[k].append(ref.DepthRow(t, t, cols['depth_first'].val[i],
                                   int(frame.attr['row.names'].val[i]), all(map(math.isfinite, fields))))
    _, values, attrs = qr.decode_rdx3_mtab(data)
    tab = {v[1]: x for v, x in zip(attrs['names'][1], values)}
    names = [x[1] for x in tab['ind'][2]['levels'][1]]
    for k in rows:
        rows[k].sort(key=lambda d: d.available)
        assert len({d.available for d in rows[k]}) == len(rows[k])
        if k in TAGS:
            assert rows[k] == source[1][k] and set(cuts[k]) <= set(source[2][k])
        idx = [j for j, v in enumerate(tab['ind'][1]) if names[v-1] == k]
        assert len(idx) == len(rows[k])
        for j, d in zip(idx, rows[k]):
            assert round(tab['datetime'][1][j]*1000) == d.available
            assert tab['depth_first'][1][j] == d.metres and attrs['row.names'][1][j] == d.locator
            assert all(math.isfinite(tab[c][1][j]) for c in qr.EXPOSURE_FIELDS)
            assert (d.available in cuts[k]) == any(tab[c][1][j] > 0 for c in qr.EXPOSURE_FIELDS)
    fit = [r for g in ref.COMP_GROUPS for r in ref.collect_group(source, g, 0, True)['scored']]
    check = [r for g in qr.COMP_IDS
             for r in qr.scan_collect_group(other, g, dict(qr.PAIRS)[g], 0, True)[1]]
    assert len(fit) == len(check) == 36
    return rows, cuts, fit, check
