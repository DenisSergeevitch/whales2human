"""Cold check. No import from the primary analysis; independent Decimal clocks and SQL timelines."""
import csv, hashlib, itertools, json, sqlite3, sys
from decimal import Decimal as D
from collections import Counter
from pathlib import Path
from statistics import median
U=10**9
P=['106ab','119ab','078ab','078ac','078bc','090ab','091ab','100ab']
def nano(v):return int((D(v)*U).to_integral_value())
def verify(path,sha):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=sha: raise ValueError(path.name)
    with path.open(newline='') as f:return list(csv.DictReader(f))
def independently(root):
    timing=verify(root/'dswp-2014-2016-retagged-maor-2025.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    md=verify(root/'codamd.csv','e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899')
    hand={c['codanum']:c for c in md}; raw={}
    for i,row in enumerate(timing,2):
        if not row['TagOnTime']:continue
        h,m,s=map(int,row['TagOnTime'].split(':')); n=int(row['nClicks'])
        g=tuple(nano(row[f'ICI{j}']) for j in range(1,min(n,41)))
        begin=(3600*h+60*m+s)*U+nano(row['TsTo']); match=hand.get(row['codaNUM2018'])
        label=(match['handv'] or '?') if match and abs(D(match['Duration'])-D(row['Duration']))<=D('.001') else '?'
        raw[i]=(row['Tag'],begin,begin+sum(g),row['Focal']=='1.0',n,g,label)
    result=[]; excl=Counter(); offs={}
    for key in P:
        x='sw'+key[:4]; y='sw'+key[:3]+key[-1]
        xs=sorted((v[1],i,v) for i,v in raw.items() if v[0]==x)
        ys=sorted((v[1],i,v) for i,v in raw.items() if v[0]==y)
        match=[]
        for st,i,a in xs:
            for et,j,b in ys:
                if a[4]<3 or a[4]!=b[4] or abs(et-st)>=4000*U:continue
                if max(abs(z-t) for z,t in zip(a[5],b[5]))<=2000000:match.append((et-st,i,j))
        hist=Counter(t//U for t,_,_ in match)
        pool=[]
        if hist:
            modal=max(hist,key=hist.get)
            pool=[z for z,i,j in match if modal-1<=z/U<=modal+2]
        if len(pool)<5:
            excl['no clock']+=sum(v[3] for _,_,v in xs+ys);continue
        offset=median(pool);offs[key]=[offset,len(pool)]
        double=set()
        for t,i,j in match:
            if abs(t-offset)<=U and raw[i][3] and raw[j][3]: double.update([i,j])
        db=sqlite3.connect(':memory:');db.execute('CREATE TABLE C(i INT PRIMARY KEY, src INT, s REAL, e REAL, disputed INT, cat TEXT)')
        for k,(tag,st,en,foc,n,g,label) in raw.items():
            if tag not in (x,y) or not foc:continue
            delta=offset if tag==y else 0
            db.execute('INSERT INTO C VALUES(?,?,?,?,?,?)',(k,int(tag==y),st-delta,en-delta,int(k in double),label))
        # Rank A by last completion and p by last B completion (rather than scanning sorted lists).
        alld=db.execute("""WITH AB AS (
          SELECT b.i bi,a.i ai,ROW_NUMBER() OVER (PARTITION BY b.i ORDER BY a.e DESC,a.s,a.i) pos
          FROM C b LEFT JOIN C a ON a.src<>b.src AND a.e<b.s),
        X AS (SELECT * FROM AB WHERE pos=1),
        H AS (SELECT X.bi, X.ai,p.i pi,ROW_NUMBER() OVER (PARTITION BY X.bi ORDER BY p.e DESC,p.s,p.i) ppos
          FROM X JOIN C b ON b.i=X.bi LEFT JOIN C a ON a.i=X.ai
          LEFT JOIN C p ON p.src=b.src AND p.e<=a.s)
        SELECT a.i,p.i,b.i, a.cat,p.cat,b.cat,
        CASE WHEN a.i IS NULL OR b.s-a.e>10000000000 THEN 'no recent A'
        WHEN EXISTS(SELECT 1 FROM C z WHERE z.src=b.src AND z.i<>b.i AND
         ((z.s>=a.s AND z.s<b.s) OR (z.s<a.s AND z.e>a.s))) THEN 'B active'
        WHEN p.i IS NULL OR a.s-p.e>60000000000 THEN 'no prior B'
        WHEN p.disputed OR a.disputed OR b.disputed THEN 'dual focal conflict'
        ELSE 'keep' END FROM H JOIN C b ON H.bi=b.i LEFT JOIN C a ON a.i=H.ai
        LEFT JOIN C p ON p.i=H.pi WHERE ppos=1""")
        for *t,out in alld:
            if out=='keep':result.append(tuple(t))
            else:excl[out]+=1
        db.close()
    return sorted(result),dict(sorted(excl.items()))
def keyed(xs):
    data=''.join(' '.join(map(str,row))+'\n' for row in sorted(xs))
    return hashlib.sha256(data.encode()).hexdigest()
if __name__=='__main__':
    k,e=independently(Path(sys.argv[1]))
    print(json.dumps(dict(n=len(k),ledger=e,keys_sha256=keyed(k),
      complete=sum('?' not in row[3:] for row in k),complete_keys_sha256=keyed(row for row in k if '?' not in row[3:])),sort_keys=True))
    if len(sys.argv)>2:
        expected=[]
        for row in Path(sys.argv[2]).read_text().splitlines():
            a,p,b,av,pv,bv,*_=row.split();expected.append((int(a),int(p),int(b),av,pv,bv))
        assert sorted(expected)==k, 'source keys differ'
        print('all keys agree')
