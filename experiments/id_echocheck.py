"""Independent integer recount. Read only catalogue tables plus published aggregates."""
from collections import defaultdict, Counter
import csv
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
W = 'who-calls-next/'
P = 'distil-echoes/'


def read(name, folder=HERE):
    with (folder/(name+'.csv')).open(newline='') as f:
        return list(csv.DictReader(f))


def us(s, factor=1000000):
    scaled = Decimal(s)*factor
    assert int(scaled) == scaled
    return int(scaled)


def origin(key):
    return datetime.strptime(key[1], '%Y%m%d_%H%M%S').replace(tzinfo=timezone.utc)


def key(r):
    return r['deployment'], r['file']


def stamp(name):
    return '20'+'_'.join(Path(name).name.split('.')[0].split('_')[-2:])


def select():
    archive = read(P+'pacific_calls')
    old = {(r['deployment'], stamp(r['file'])) for r in archive}
    days = {origin(k).date() for k in old}
    days.update((origin((None, stamp(r['file'])))+timedelta(microseconds=us(r['start']))).date()
                for r in archive)
    content = defaultdict(set)
    ids = defaultdict(set)
    manifests = [r for r in read(P+'recordings') if r['sea'].startswith('Pacific')]
    assert {stamp(r['file']) for r in manifests} == {k[1] for k in old}
    lookup = {r['file']:r['deployment'] for r in archive}
    for r in manifests:
        r['deployment'] = lookup[Path(r['file']).stem]
    for folder in ('deep-callers/', 'deep-callers/samoa/', W):
        manifests.extend(read(folder+'recordings'))
    for r in manifests:
        k = r['deployment'], stamp(r['file'])
        triple = r['sha256'], r['md5'], int(r['bytes'])
        content[k].add(triple)
        for digest in triple[:2]:
            ids[digest].add(k)
    calls = defaultdict(list)
    for i, r in enumerate(read(W+'calls')):
        calls[key(r)].append((us(r['start']), i, us(r['clock']), r['gaps']))
    for k, entries in calls.items():
        if k in old or len(content[k]) != 1:
            continue
        sha, md5, size = next(iter(content[k]))
        if not (size and len(sha)==64 and md5 and ids[sha]==ids[md5]=={k}):
            continue
        base = origin(k)
        if base.date() in days or len({e[0] for e in entries}) != len(entries):
            continue
        if any(datetime.fromtimestamp(clock//1000000, timezone.utc).date() in days or
               abs(clock-start-int(base.timestamp())*1000000) > 2000
               for start, _, clock, _ in entries):
            continue
        yield k, sorted(entries)


def pairs(files):
    for k, entries in files.items():
        marks = [list(accumulate((us(g,1000) for g in gaps.split()), initial=t))
                 for t, _, _, gaps in entries]
        for i, a in enumerate(marks):
            for j in range(i+1, len(marks)):
                b = marks[j]
                dt = b[0]-a[0]
                if dt >= 3000000:
                    break
                if 500000 <= dt < 1000000:
                    continue
                assert len(a)>=4 and len(b)>=4
                lags = [b[m]-a[m] for m in range(4)]
                prefix = lags[:3]
                center = sum(prefix)-min(prefix)-max(prefix)
                passed = max(prefix)-center <= 750 and center-min(prefix) <= 750
                hit = passed and abs(lags[3]-center)<=750
                future = passed and min(a[3], b[3]) > max(a[2], b[2])
                date = (origin(k)+timedelta(microseconds=a[0])).date().isoformat()
                yield (k[0],date), ('near' if dt < 500000 else 'control'), k, i, j, passed, hit, future


def check(rows, ref):
    kind, label = ref['split'], ref['label']
    if kind != 'all':
        index = 0 if kind.endswith('deployment') else 1
        rows = [r for r in rows if (r[0][index]==label) != kind.startswith('omit_')]
    counts = {}
    for band in ('near','control'):
        sub = [r for r in rows if r[1]==band]
        expected = dict(pairs=len(sub), calls=len({(r[2],i) for r in sub for i in r[3:5]}),
                        files=len({r[2] for r in sub}), days=len({r[0][1] for r in sub}),
                        no_prefix=0,no_fourth=0,passed=sum(r[5] for r in sub),
                        tested=sum(r[5] for r in sub),hits=sum(r[6] for r in sub),
                        future=sum(r[7] for r in sub), future_hits=sum(r[6] and r[7] for r in sub))
        for name, value in expected.items():
            assert int(ref[band+'_'+name])==value, (kind,label,band,name,value)
        counts[band] = [Counter(r[0] for r in sub if r[6]), Counter(r[0] for r in sub if r[5]),
                        Counter(r[0] for r in sub)]
    for idx, metric in [(1,'conditional'),(2,'joint')]:
        shared = counts['near'][idx].keys() & counts['control'][idx].keys()
        assert len(shared)==int(ref[metric+'_cells'])
        for band, c in counts.items():
            val = sum(Fraction(c[0][d], c[idx][d]) for d in shared)
            assert ref[metric+'_'+band] == (f'{float(val/len(shared)):.6f}' if shared else '')


def main(folder):
    files = dict(select())
    dates = {datetime.fromtimestamp(c//1000000, timezone.utc).date()
             for batch in files.values() for _, _, c, _ in batch}
    def signature(r):
        return key(r), us(r['start']), tuple(us(v, 1000) for v in r['gaps'].split())
    gulf = Counter(signature(r) for table in ('calls','practice-calls','whole')
                   for r in read('gulf-fast-start/'+table))
    actual = Counter(signature(r) for r in read(W+'gulf'))
    assert not (actual-gulf)
    held = {'Pacific':(len(files),sum(map(len,files.values())),len(dates)), 'Gulf':(0,0,0)}
    ref = read('id-echofresh-audit', folder)
    assert held == {r['ocean']:tuple(int(r[k]) for k in ('files','calls','days'))
                    for r in ref if r['stage']=='kept'}
    pairs_all = list(pairs(files))
    scores = read('id-echofresh-summary',folder)
    expected = {('all','all')}
    for tag, labels in [('deployment',{k[0] for k in files}), ('date',{r[0][1] for r in pairs_all})]:
        expected.update((prefix+tag,label) for label in labels for prefix in ('','omit_'))
    assert len(scores)==len(expected) and expected=={(r['split'],r['label']) for r in scores}
    for row in scores:
        check(pairs_all,row)
    print(held, 'Gulf exact reuse', sum(actual.values()), 'pairs',len(pairs_all),'summary rows',len(scores))


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
