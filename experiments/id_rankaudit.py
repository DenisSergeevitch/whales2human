"""Rebuild paired groups and masks without the transfer scorer."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
MS = D('0.001')


def read(path, pin):
    assert sha256(path.read_bytes()).hexdigest() == pin
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def decode(r):
    times, ticks = [], []
    t = D(r['TsTo'])
    for j in range(int(r['nClicks'])):
        if j:
            step = D(r.get('ICI'+str(j)) or 0)
            if not step.is_finite() or step <= 0:
                break
            t += step
        times.append(t)
        x = D(r.get('IPI'+str(j+1)) or 0)
        ticks.append(int((120*x).to_integral_value(rounding=ROUND_HALF_UP))
                     if x.is_finite() and x > D('2.72') and x != 65535 else None)
    return times, ticks


def align(pair, marks, bad):
    elapsed = [[t-marks[i][0][0] for t in marks[i][0]] for i in pair]
    options = []
    for side in range(2):
        other = elapsed[1-side]
        options.append([range(bisect_left(other,t-MS), bisect_right(other,t+MS))
                        for t in elapsed[side]])
    ticks = [[], []]
    for j, partners in enumerate(options[0]):
        if len(partners) != 1 or len(options[1][partners[0]]) != 1:
            continue
        indices = (j, partners[0])
        if any(p in bad[i] for i,p in zip(pair, indices)):
            continue
        for side, (i,p) in enumerate(zip(pair, indices)):
            value = marks[i][1][p]
            if value is not None:
                ticks[side].append(value)
    if min(map(len, ticks)) < 3:
        return None
    def middle(x):
        x.sort()
        return 2*(x[(len(x)-1)//2]+x[len(x)//2])
    return tuple(map(middle, ticks))


def groups(root):
    source = read(root/'S19A/dswp-2014-2016-retagged-maor-2025.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    links = read(root/'coda-pairs-62225543.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    rows = dict(enumerate(source, 2))
    raw, freq = defaultdict(list), Counter()
    for r in links:
        if r['table'] != 'S19A':
            continue
        pair = sorted((int(r[s+'line']) for s in ('', 'other_')), key=lambda i: rows[i]['Tag'])
        assert all(rows[int(r[s+'line'])]['Tag'] == r[s+'tag'] for s in ('', 'other_'))
        freq.update(pair)
        if any(rows[i]['Tag'].startswith('sw090') for i in pair):
            continue
        raw[tuple(tuple(rows[i][k] for k in ('Tag','REC','Bout')) for i in pair)].append(pair)
    tags = {key[0] for keys in raw for key in keys}
    marks = {i: decode(r) for i,r in rows.items() if r['Tag'] in tags}
    events, bad = defaultdict(list), defaultdict(set)
    for i, (times, _) in marks.items():
        events[rows[i]['Tag']].extend((t,i,p) for p,t in enumerate(times))
    for tape in events.values():
        tape.sort()
        for k, (t,i,p) in enumerate(tape):
            for h in range(k+1,len(tape)):
                u,j,q = tape[h]
                if u-t > MS:
                    break
                if i != j:
                    bad[i].add(p)
                    bad[j].add(q)
    for g, (key,pairs) in enumerate(sorted(raw.items())):
        kept = [pair for pair in pairs if all(freq[i]==1 for i in pair)]
        kept.sort(key=lambda pair:(marks[pair[0]][0][0],pair[0]))
        complete = []
        for pair in kept:
            v = align(pair, marks, bad)
            if v is not None:
                complete.append(SimpleNamespace(v=v, start=[marks[i][0][0] for i in pair],
                                                end=[marks[i][0][-1] for i in pair]))
        yield g, key[0][0][:-1], len(pairs), len(kept), complete


def score(rows, rank):
    for current in rows:
        prior = [p.v for p in rows if all(t<u for t,u in zip(p.end,current.start))]
        if len(prior)<9:
            continue
        sides = list(map(sorted, zip(*prior)))
        if all(map(rank['eligible'], sides)):
            a,b = (rank['stability'](x,v) for x,v in zip(sides,current.v))
            yield a[0], b[0], a[2], b[2]


def main(root):
    rank = runpy.run_path(str(HERE/'id_rankind.py'))
    h = sha256()
    output = []
    for g,day,n,kept,rows in groups(root):
        results = list(score(rows,rank))
        for index, flags in enumerate(results):
            h.update((','.join(map(str, (g,index,*flags)))+'\n').encode('ascii'))
        accepted = [r for r in results if r[2] and r[3]]
        output.append([g,day,n,kept,len(rows),len(results),sum(r[0]!=r[1] for r in results),
                       len(accepted),sum(r[0]!=r[1] for r in accepted)])
    print(h.hexdigest())
    with (HERE/'id-rankaudit.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('group day raw unique complete scored errors accepted residual'.split())
        out.writerows(output)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
