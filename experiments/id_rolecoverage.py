"""Credit the frozen tag peaks by Focal flag within seconds."""
from pathlib import Path
from hashlib import sha256
import csv
import sys
import numpy as np

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_rolecoverage_support import cells,read


def write(key,rows):
    with (here/f'id-rolecoverage-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def credit(t,p):
    d = abs(t[:,None]-p)
    nearest = (d==d.min(axis=0))&(d<=240)
    out = (nearest/np.maximum(1,nearest.sum(axis=0))).sum(axis=1)
    assert np.all(out<=1)
    return out,int(np.sum((d<=240).sum(axis=0)>1)),int(np.sum(nearest.sum(axis=0)>1))


def evaluate(root,support,decisions):
    for line in (here/'stereo-caller-label.sha256').read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            if sha256((root/name).read_bytes()).hexdigest()!=digest:
                raise ValueError(name)
    if sha256(decisions.read_bytes()).hexdigest()!='2384192bb2efbc82c20ef522da1d5669fcc71d8626b5f0283de1160051278978':
        raise ValueError(decisions)
    lookup = {(r['second'],int(r['channel'])):r for r in read(decisions)}
    for row,seq,levels in cells(root,support):
        t,lines,role = np.array(seq).T
        focal = role==1
        n = int(focal.sum())
        iso = np.sum(abs(t[:,None]-t)<=1200,axis=1)==1
        for c,l in enumerate(levels.T,1):
            ranks = lookup[row['second'],c]
            assert ranks['targets']==row['targets'] and ranks['clip']==row['clip']
            delta = np.median(l[focal])-np.median(l[~focal])
            matches = [(abs(20*np.log10(l[a]/l[b])),a,b)
                       for a in np.flatnonzero(iso&focal&(l>0))
                       for b in np.flatnonzero(iso&~focal&(l>0))]
            db,a,b = min(matches,default=(np.inf,None,None))
            for method,k in [('gap',int(ranks['gap'])),('given',len(t))]:
                p = np.fromstring(ranks['picks'],sep=' ',dtype=int)[:k]
                hits,amb,ties = credit(t,p)
                f,o = hits[focal],hits[~focal]
                diff = f.mean()-o.mean()
                yield dict(second=row['second'],cluster=row['cluster'],channel=c,method=method,
                           partial=int(row['partial']),isolated=int(iso.all()),n1=n,n0=len(o),
                           balance=int(np.sign(n-len(o))),picks=k,ambiguous=amb,ties=ties,
                           unmatched=k-hits.sum(),hit1=f.sum(),hit0=o.sum(),diff=diff,
                           louder=int(np.sign(delta)),level_diff=diff*np.sign(delta) if delta else '',
                           pair_diff=hits[a]-hits[b] if db<=3 else '',
                           pair_db=db if db<=3 else '',pair1=t[a] if db<=3 else '',
                           pair0=t[b] if db<=3 else '',targets=row['targets'],
                           roles=' '.join(map(str,role)),rms=' '.join(map(str,l)),
                           credits=' '.join(map(str,hits)))


def summary(rows):
    for c in [1,2]:
        for m in ['gap','given']:
            sub = [r for r in rows if r['channel']==c and r['method']==m]
            assert len(sub)==66
            groups = {'all':sub,'isolated':[r for r in sub if r['isolated']],
                      'complete':[r for r in sub if not r['partial']]}
            for i,k in enumerate(['fewer','equal','more']):
                groups[k] = [r for r in sub if r['balance']==i-1]
            for i in sorted({r['cluster'] for r in sub}):
                groups['cluster'+i] = [r for r in sub if r['cluster']==i]
                groups['omit'+i] = [r for r in sub if r['cluster']!=i]
            for g,rs in groups.items():
                diff = np.array([r['diff'] for r in rs])
                pair = [r['pair_diff'] for r in rs if r['pair_diff']!='']
                level = [r['level_diff'] for r in rs if r['level_diff']!='']
                yield dict(channel=c,method=m,group=g,n=len(rs),diff=np.mean(diff),
                           pos=sum(diff>0),zero=sum(diff==0),neg=sum(diff<0),
                           level_n=len(level),level=np.mean(level) if level else '',
                           pairs=len(pair),paired=np.mean(pair) if pair else '',
                           **{key:sum(r[key] for r in rs) for key in
                              ('hit1','n1','hit0','n0','picks','unmatched','ambiguous','ties')})


if __name__=='__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    table = list(summary(rows))
    write('decisions',rows)
    write('summary',table)
    print(*table[0])
    for r in table:
        print(*r.values())
