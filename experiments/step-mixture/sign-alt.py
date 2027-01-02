"""Second sign check. Reuse fit roster, cross-multiply integral gap ticks."""
import csv
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from runpy import run_path

import numpy as np

fit = run_path(str(Path(__file__).with_name("fit.py")))


def compare(path,key):
    raw = dict(fit["read"](path,key))
    totals = defaultdict(lambda:[Fraction(0),Fraction(0),Fraction(0)])
    rng = np.random.default_rng(352325)
    for (d,_,_),rows in sorted(fit["cells"](path,key).items()):
        n = len(rows)
        if n<10:
            continue
        day = "2015-03-31" if key=="S01" and d=="2015-04-01" else d
        data = [[Decimal(raw[i]["ICI"+k]) for k in "1234"] for i,_ in rows]
        power = max(0,max(-v.as_tuple().exponent for r in data for v in r))
        a,b,c,e = np.array([[int(v*10**power) for v in r] for r in data],dtype=np.int64).T
        assert max(a.max(),b.max(),c.max(),e.max())<2**31
        for panel,ix in [("random",rng.permutation(n)),("order",np.arange(n)),("census",None)]:
            i,j = np.triu_indices(n,1) if ix is None else (ix[:2*(n//2):2],ix[1::2])
            y = np.sign(b[i]*a[j]-a[i]*b[j])*np.sign(e[i]*c[j]-c[i]*e[j])
            zero = (a[i]*b[j]==b[i]*a[j])&(b[i]*c[j]==c[i]*b[j])&(c[i]*e[j]==e[i]*c[j])
            scale = n-(n%2==0) if ix is None else 1
            stats = [len(y)-zero.sum(),y.sum(),(y==0).sum()-zero.sum()]
            for k,v in enumerate(stats):
                totals[key,panel,day][k] += Fraction(int(v),scale)
    return {k:(s/n,t/n) for k,(n,s,t) in totals.items()}


if __name__=="__main__":
    vals = compare(sys.argv[1],"S02") | compare(sys.argv[2],"S01")
    with open(sys.argv[3]) as f:
        for key,p,d,x,t in csv.reader(f,delimiter="\t"):
            assert vals.pop((key,p,d))==(Fraction(x),Fraction(t))
    assert not vals
    print("All exact sign products and tie fractions match")
