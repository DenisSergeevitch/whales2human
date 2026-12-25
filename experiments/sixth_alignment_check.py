"""T-886. Separate readers, assignment masks and dual ridge check."""
from pathlib import Path
import sys
from collections import Counter
from itertools import permutations
from io import StringIO
from contextlib import redirect_stdout
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sixth_code_check as s3
import sixth_transfer_check as dom
import sixth_alignment as test

g=Path(sys.argv[1])
lines=StringIO()
with redirect_stdout(lines):
    test.study(g,Path(sys.argv[2]))
text=lines.getvalue()
print(text)
def dates(rows):
    n=Counter(r[0] for r in rows)
    return [r for r in rows if n[r[0]]>=2]
gal=dates(list(s3.records(g,True)))
directions=dates([(d,k,v,x,z) for d,n,k,v,x,z in dom.test_rows(Path(sys.argv[2]))])
day,prefix,y,x,orig=map(np.asarray,zip(*(gal+directions)))
ind=np.arange(len(y))<len(gal)
mask=np.array([[int(k.count(v)<3) for v in k[1:5]] for k in prefix])
mask=mask/mask.sum(axis=1)[:,None]
orders=np.asarray(list(permutations(range(4))))
features=np.einsum('bkj,bj->bk', x[:,orders], mask)
assert np.allclose(features[:,0],orig[:,0])
def fit(x,y,tr,te):
    s=x[tr].std(axis=0)
    s[s<1e-12]=1.
    z=(x-x[tr].mean(axis=0))/s
    gram=z[tr]@z[tr].T+10*np.identity(tr.sum())
    weights=np.linalg.solve(gram,y[tr]-y[tr].mean())
    return np.clip(y[tr].mean()+z[te]@z[tr].T@weights,0,1)
for j,selected in enumerate((ind,~ind)):
    rows=[]
    for d in sorted(set(day[selected])):
        tr=ind & (day!=d)
        te=selected & (day==d)
        assert tr.sum()==len(gal)-sum(te&ind)
        p=[fit(np.c_[x,v],y,tr,te) for v in features.T]
        p+=[fit(x,y,tr,te),np.mean(p[1:],axis=0)]
        rows.append(((np.array(p)-y[te])**2).mean(axis=1))
    a=np.array(rows)
    avg=a.mean(axis=0)
    ref=text.split('identity history ensemble')[1+j].splitlines()
    got=[float(r.split()[1]) for r in ref[2:26]]
    got.extend(map(float,ref[0].split()[1:]))
    print(j, 'independent average losses',avg[[0,-2,-1]],'rank',int(sum(avg[:24]<=avg[0]+1e-12)),'max delta',np.max(abs(avg-got)))
    np.testing.assert_allclose(avg,got,rtol=0,atol=5.01e-10)
