"""Audit overlap among potential four-click anchors without loading waveforms."""
import csv
import hashlib
import io
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path

here = Path(__file__).resolve().parent


def read(raw, digest):
    assert hashlib.sha256(raw).hexdigest()==digest
    return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))


def save(name, rows):
    with (here/f'id-bandcopy-wearermarks-{name}.csv').open('w') as f:
        out = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def main(path):
    table = read(path.read_bytes(),'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    deploy = read(subprocess.check_output(['git','show','134c8a46e:experiments/behaviour-labels/deployments.csv'],cwd=here),
                  'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    bounds = {r['tag']:(D(r['on_whale_s'])+60,D(r['off_whale_s'])-60) for r in deploy}
    b,c = bounds['sw15_061b'],bounds['sw15_061c']
    marks, roles, rows = {}, {}, {}
    for i,r in enumerate(table,2):
        if r['Tag']!='sw061b':
            continue
        rows[i] = r
        roles[i] = int(D(r['Focal']))
        gaps = [D(r[f'ICI{k}']) for k in range(1,min(41,int(D(r['nClicks']))))]
        marks[i] = list(accumulate(gaps,initial=D(r['TsTo'])))
    assert len(rows)==1270 and all(i in rows for i in range(2,220))
    assert set(roles.values())=={0,1}
    baseline = {0:(1149,9,1118,57,43,3),5:(1148,9,1117,56,43,3),305:(1112,8,1081,40,23,2)}
    panels = {}
    for pad, expected in baseline.items():
        low,high = max(b[0],c[0]+3832+pad),min(b[1],c[1]+3832-pad)
        groups = defaultdict(list)
        for i,t in marks.items():
            duration = D(rows[i]['Duration'])
            if len(t)>=4 and all(x<y for x,y in zip(t[:3],t[1:4])) and duration>=0:
                if low<=t[0] and max(t[3],t[0]+duration)<=high:
                    groups[rows[i]['REC']].append(i)
        mixed = {k:v for k,v in groups.items() if len({roles[i] for i in v})==2}
        joined = {k:[i for i in v if i<=219] for k,v in mixed.items()}
        totals = Counter(roles[i] for v in joined.values() for i in v)
        assert (sum(map(len,groups.values())),len(mixed),sum(map(len,mixed.values())),totals[0],totals[1],
                sum(len({roles[i] for i in v})==2 for v in joined.values()))==expected
        panels[pad] = joined
    stream = []
    tiny = set()
    for i,v in marks.items():
        if any(b-a<D('.001') for a,b in zip(v[:3],v[1:4])):
            tiny.add(i)
        for k,t in enumerate(v):
            if k and t<=v[k-1]:
                break
            stream.append((t,i))
    stream.sort()
    collisions = defaultdict(set)
    for k,(t,i) in enumerate(stream):
        j = k+1
        while j<len(stream) and stream[j][0]-t<=D('.001'):
            u,h = stream[j]
            if i!=h:
                if t in marks[i][:4]:
                    collisions[i].add(roles[h])
                if u in marks[h][:4]:
                    collisions[h].add(roles[i])
            j+=1
    details, totals = [], []
    for mode in ('baseline','drop_opposite','drop_any','drop_tiny','drop_both'):
        summaries, sets = [], []
        for pad,groups in panels.items():
            good = set()
            combined = Counter()
            for group,v in sorted(groups.items()):
                def keep(i):
                    if mode in ('drop_tiny','drop_both') and i in tiny:
                        return False
                    if mode in ('drop_any','drop_both') and collisions[i]:
                        return False
                    return mode!='drop_opposite' or 1-roles[i] not in collisions[i]
                cts = Counter(roles[i] for i in v if keep(i))
                combined.update(cts)
                if cts[0] and cts[1]:
                    good.add(group)
                details.append(dict(screen=mode,margin=pad,REC=group,joined0=cts[0],joined1=cts[1]))
            sets.append(good)
            summaries.append(dict(screen=mode,margin=pad,mixed=len(groups),joined0=combined[0],
                                  joined1=combined[1],surviving=sum(combined.values()),both=len(good)))
        for row in summaries:
            row['both_all_margins'] = len(set.intersection(*sets))
            totals.append(row)
    save('summary',totals)
    save('groups',details)


if __name__=='__main__':
    main(Path(sys.argv[1]))
