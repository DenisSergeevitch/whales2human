"""Necessary timing condition for one flat surface return, in ms."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from math import dist
from pathlib import Path

E = Path(__file__).absolute().parents[1]
C = 1469.1
DIGEST = {
    'buoys': 'e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457',
    'clicks': '3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119',
    'zero-buoys': 'e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711',
    'zero-clicks': '3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b',
}


def read(label):
    p = E / ('s09-3of4-pace-' + label + '.tsv')
    if sha256(p.read_bytes()).hexdigest() != DIGEST[label]:
        raise ValueError(label)
    with p.open() as f:
        for i, r in enumerate(csv.DictReader(f, delimiter='\t'), 2):
            yield i, tuple(r[k] for k in ('wave','date','file','seg_start','ref')), r


def possible(gaps, xyz, error):
    return any(all(-2*error <= sign*d <= 2000*abs(p[2])/C + 2*error
                   for d, p in zip(gaps, xyz)) for sign in [1, -1])


def controls(xyz, err):
    x, y = [sum(a)/4 for a in zip(*xyz)][:2]
    gap = [1000*(dist(p, (x,y,500))-dist(p, (x,y,-500)))/C for p in xyz]
    bad = gap.copy()
    bad[1] += 50
    assert possible(gap, xyz, err) and possible(bad[:1], xyz, err)
    assert not possible(bad, xyz, err)
    return possible([5]*4, xyz, err)


def pairs(prefix):
    stations, marks = defaultdict(list), defaultdict(list)
    stats = Counter()
    for _, key, r in read(prefix+'buoys'):
        order = key[-1] + 'ABCD'.replace(key[-1], '')
        xyz = [[float(r[b+'_'+a]) for a in 'xyz'] for b in order]
        stations[key].append((float(r['t0_rel']), xyz))
        stats['geometries'] += 1
        for err in [0, 1, 3]:
            stats['5ms pass '+str(err)] += controls(xyz, err)
    for i, key, r in read(prefix+'clicks'):
        stats['marks'] += 1
        if r['is_3of4'] != '0':
            stats['incomplete'] += 1
            continue
        order = key[-1] + 'ABCD'.replace(key[-1], '')
        ref = Decimal(r['t_rel_s'])*10**6
        times = [round(ref+1000*Decimal(r['tau_'+b+'_ms'])) for b in order]
        assert times[0] == round(ref)
        marks[key].append((times, r['tid'], i))
    for key, group in marks.items():
        group.sort(key=lambda p: p[0][0])
        for j, (a, track, i) in enumerate(group):
            for b, other, h in group[j+1:]:
                if b[0]-a[0] > 40000:
                    break
                if b[0] == a[0]:
                    stats['ties'] += 1
                    continue
                if not stations[key]:
                    stats['no geometry'] += 1
                    continue
                xyz = min(stations[key], key=lambda p:abs(p[0]-a[0]/1e6))[1]
                yield key[1], track == other, [(v-u)/1000 for u,v in zip(a,b)], xyz, (i,h)
    print(prefix+'inventory', dict(stats))


def main():
    tables = {p:list(pairs(p)) for p in ('','zero-')}
    for err in [1,0,3]:
        counts = defaultdict(Counter)
        examples = {}
        for name, rows in tables.items():
            for day, same, ds, xyz, ids in rows:
                ref = possible(ds[:1], xyz, err)
                all4 = possible(ds, xyz, err)
                for key in [day, 'same' if same else 'other', name+'table', 'total']:
                    counts[key].update({'n':1, 'ref':ref, 'all':all4})
                if err == 1 and all4:
                    print('survivor', name+'clicks', ids, ds, 'within 1 ms', sum(abs(d)<=1 for d in ds))
                if ref:
                    examples.setdefault(all4, (name+'clicks', ids, ds))
        print('ms per arrival', err, 'witnesses', examples)
        t = counts['total']
        for key, c in sorted(counts.items()):
            omit = ''
            if key.startswith('20'):
                den, num = t['ref']-c['ref'], t['all']-c['all']
                omit = ('omit rejected', den-num, 'of', den)
            print(key, dict(c), *([omit] if omit else []))


if __name__ == '__main__':
    main()
