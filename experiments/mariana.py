"""Intervening directions in MACS 2018 DS3. No absolute positions or audio needed."""
from collections import Counter, defaultdict, namedtuple
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from statistics import mean
import sys
import warnings

import rdata

Click = namedtuple('Click', 't angle err uid')


def attrs(obj):
    node = obj.attributes
    while node and node.value is not None:
        key = node.tag.referenced_object or node.tag
        yield key.value.value.decode(), node.value[0]
        node = node.value[1]


def named(obj):
    return {k.value.decode(): v for k, v in zip(dict(attrs(obj))['names'].value, obj.value)}


def read(root):
    paths = []
    for line in Path(__file__).with_name('mariana.sha256').read_text().splitlines():
        h, name = line.split()
        path = root/name
        assert sha256(path.read_bytes()).hexdigest() == h
        paths.append(path)
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Unknown file type: assumed RDS')
        warnings.filterwarnings('ignore', 'Wrong extension .rda for file in RDS format')
        study = rdata.parser.parse_file(paths[0]).object
    events, index, samples = {}, defaultdict(set), Counter()
    for key, event in named(dict(attrs(study))['events']).items():
        e = dict(attrs(event))
        label = named(e['species'])['id'].value[0].value.decode()
        samples[label] += 1
        if label != 'Pm110':
            continue
        code = key.split('.')[-1]
        clicks = defaultdict(list)
        for detector, table in named(e['detectors']).items():
            cols = named(table)
            ids = [v.value.decode() for v in cols['UID'].value]
            for uid in set(ids):
                index[uid].add((code, detector[-1]))
            if detector != 'Click_Detector_1':
                continue
            for i, uid in enumerate(ids):
                tick, angle, err = (float(cols[k].value[i]) for k in ('UTC', 'angle', 'angleError'))
                assert err > 0 and cols['eventLabel'].value[i].value == b'Pm110'
                chan = cols['Channel'].value[i].value
                clicks[uid].append((chan, Click(round(tick*1e6), angle, err, uid)))
        assert all(len(v) == 2 and v[0][1] == v[1][1] and {a for a, _ in v} == {b'1', b'2'}
                   for v in clicks.values())
        events[code] = sorted(v[0][1] for v in clicks.values())
    assert all(len(set(k for k, _ in hits)) == 1 for hits in index.values())
    print('events', sum(samples.values()), len(events), 'uids', len(index),
          'multiple', sum(len(hits)>1 for hits in index.values()))
    for f in paths[1:]:
        ids = rdata.read_rda(f)['UID']
        print('reference', f.name, len(ids), dict(Counter(tuple(sorted(index.get(i, ()))) for i in ids)))
    return events


def ratio(a, b):
    return abs(a.angle-b.angle)/(a.err+b.err)


def maximum(clicks):
    return max(((ratio(i, j), i.uid, j.uid) for i, j in combinations(clicks, 2)
                if j.t-i.t <= 3000000), default=(0, '-', '-'))


def run(code, seq, strict, turn, results):
    # Rotate only measurement pairs. A mark's time and UID stay together.
    n = len(seq)
    shift = turn*n//4
    marks = [c._replace(angle=d.angle, err=d.err)
             for c, d in zip(seq, seq[shift:]+seq[:shift])]
    label = ('full' if strict else 'weak')+str(turn)
    pairs, counts = {}, Counter()
    for i, b in enumerate(marks):
        previous = [p for p in marks[:i] if abs(p.angle-b.angle) <= .025]
        if not previous or not 200000 <= b.t-previous[-1].t <= 1500000:
            continue
        p = previous[-1]
        counts['history'] += 1
        pairs[b] = p
        cues = []
        for end, first in pairs.items():
            if not p.t+40000 <= end.t <= b.t-40000 or first == p:
                continue
            cross = list(product((first, end), (p, b)))
            if all(ratio(x, y)>1 if strict else abs(x.angle-y.angle)>.075 for x, y in cross):
                cues.append((first, end))
        if len(cues)>1:
            counts['ambiguous'] += 1
            continue
        kind = 'cue' if cues else 'alone'
        counts[kind] += 1
        if cues:
            a = cues[0]
            m = max(ratio(x, y) for x, y in combinations((*a, p, b), 2))
            print('issue', code, label, *(x.uid for x in (*a, p, b)), f'{m:.9f}')
        target = next((q for q in marks[i+1:] if abs(q.angle-b.angle) <= .025
                       and q.t-b.t <= 1500000), None)
        if target is None or target.t-b.t <= 40000:
            counts[kind+('_unknown' if target is None else '_early')] += 1
            continue
        observed, base = target.t-b.t, b.t-p.t
        loss = abs(observed-base)/1000, abs(10*observed-11*base)/10000
        results[label, kind].append((code, *loss))
        print('target', code, label, kind, p.uid, b.uid, target.uid, base, observed, *loss)
    print('flow', code, label, dict(counts))


def report(days):
    pool = defaultdict(list)
    for day, table in days.items():
        for key, group in sorted(table.items()):
            old, new = (mean(r[i] for r in group) for i in [1, 2])
            print('day', day, *key, len(group), sum(b > c for _, b, c in group),
                  f'{old:.6f}', f'{new:.6f}', f'{old-new:.6f}')
            pool[key].append(old-new)
            if key[0].endswith('0'):
                for block in sorted(set(r[0] for r in group)):
                    keep = [b-c for k, b, c in group if k != block]
                    print('omit', day, *key, block, len(keep), mean(keep) if keep else 'NA')
    for key, values in sorted(pool.items()):
        n = len(values)
        flips = sum(sum(a*b for a, b in zip(s, values)) >= sum(values)
                    for s in product([-1, 1], repeat=n))
        print('mean', *key, n, f'{mean(values):.6f}', flips, 2**n)


if __name__ == '__main__':
    days = defaultdict(lambda: defaultdict(list))
    for code, raw in read(Path(sys.argv[1])).items():
        dates = {datetime.fromtimestamp(c.t/1e6, timezone.utc).date() for c in raw}
        day, = dates
        clean = [raw[0]]+[v for u, v in zip(raw, raw[1:]) if v.t-u.t > 20000]
        print('sample', code, day, len(raw), len(clean), *maximum(raw), *maximum(clean))
        for turn, strict in product(range(4), (True, False)):
            run(code, clean, strict, turn, days[day])
    report(days)
