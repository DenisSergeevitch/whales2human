"""Audit two-flag support on preallocated absolute-height prefixes."""
from pathlib import Path
from collections import defaultdict
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_tagfour_freeze import read,write,tag,here,budget


def annotations(path,grid):
    """Rebuild #2284 marks locally, preserving worksheet order on time ties."""
    cells = defaultdict(list)
    for row in read(path,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        if row['Tag']!='sw061b':
            continue
        flag = int(float(row['Focal']))
        assert flag in (0,1) and flag==int(row['Whale']=='1')
        time = float(row['TsTo'])
        for i in range(min(41,int(float(row['nClicks'])))):
            if i:
                delta = float(row[f'ICI{i}'] or 0)
                if delta<=0:
                    break
                time += delta
            second,offset = divmod(round(time*120000),120000)
            cells[second].append((offset,flag))
    targets,roles = {},{}
    for r in grid:
        s = int(r['second'])
        pairs = sorted(cells[s],key=lambda pair:pair[0])
        assert len(pairs)==int(r['entries'])
        targets[s] = [p for p,f in pairs]
        flags = [f for p,f in pairs]
        if len(set(flags))==2:
            roles[s] = flags
    assert len(targets)==139 and len(roles)==66
    return targets,roles


def score(tagfile,worksheet):
    rows = read(budget,'c2db84b82cedb1a93f0513a4d57584ec035c9dbc477d87c33b89b46f75a782ef')
    grid = tag(tagfile)
    targets,roles = annotations(worksheet,grid)
    audio = {(r['second'],r['channel']):r for r in grid}
    for r in rows:
        key = r['second'],r['channel']
        data = audio[key]
        second = int(key[0])
        t = np.array(targets[second])
        p = np.fromstring(data['picks'],dtype=int,sep=' ')
        d = abs(t[:,None]-p)
        nearest = (d==d.min(axis=0))&(d<=240)
        credits = nearest/np.maximum(1,nearest.sum(axis=0))
        assert np.all(credits.sum(axis=1)<=1)
        flags = np.array(roles.get(second,[-1]*len(t)))
        for method in ('uniform','raw','gated'):
            n = int(r[method])
            mass = credits[:,:n].sum(axis=1)
            first = credits[:,:min(n,4)].sum(axis=1)
            hits = [mass[flags==j].sum() for j in (0,1)]
            top = [first[flags==j].sum() for j in (0,1)]
            possible = int(min(sum(flags==j) for j in (0,1))>=2)
            if n<4:
                label = 'short'
            elif second not in roles:
                label = 'single'
            elif not possible:
                label = 'insufficient'
            elif sum(first==1)!=4:
                label = 'unmatched_or_tied'
            elif min(top)!=2:
                label = 'unbalanced'
            else:
                label = 'balanced'
            yield dict(channel=key[1],omit=r['omit'],method=method,second=key[0],
                       clip=data['clip'],cluster=data['cluster'],n=1,slots=n,hit=mass.sum(),
                       unmatched=n-mass.sum(),mixed=int(second in roles),hit0=hits[0],hit1=hits[1],
                       possible=possible,both=int(min(hits)>=1),joint=int(min(hits)>=2),
                       zero=int(n==0),short=int(n<4),short_possible=int(n<4 and possible),
                       four=int(n>=4),single=int(label=='single'),insufficient=int(label=='insufficient'),
                       unmatched_or_tied=int(label=='unmatched_or_tied'),unbalanced=int(label=='unbalanced'),
                       balanced=int(label=='balanced'),missing_flag=int(n>=4 and second in roles and min(top)==0),
                       later=int(min(hits)>=2 and min(top)<2))


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['channel'],r['omit'],r['method']].append(r)
    for (c,o,m),sub in groups.items():
        total = {k:sum(r[k] for r in sub) for k in list(rows[0])[6:]}
        assert total['slots']==len(sub)==sum(total[k] for k in
               ['short','single','insufficient','unmatched_or_tied','unbalanced','balanced'])
        yield dict(channel=c,omit=o,method=m,**total)


if __name__=='__main__':
    rows = list(score(*map(Path,sys.argv[1:])))
    table = list(summary(rows))
    write(here/'id-tagfour-decisions.csv',rows)
    write(here/'id-tagfour-summary.csv',table)
