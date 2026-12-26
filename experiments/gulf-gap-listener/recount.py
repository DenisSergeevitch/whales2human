"""Independent SQL join + augmented least-squares forecast. No import of test.py."""
import csv, json, math, sqlite3, sys
from pathlib import Path
from collections import Counter
import numpy as np

folder=Path(sys.argv[1])
db=sqlite3.connect(":memory:")
def import_table(table,name,append=False):
    with (folder/name).open(newline="") as f:
        reader=csv.reader(f); cols=next(reader)
        if not append: db.execute("CREATE TABLE "+table+" ("+",".join('"'+x+'"' for x in cols)+")")
        db.executemany("INSERT INTO "+table+" VALUES ("+",".join("?" for _ in cols)+")",reader)
import_table("calls","calls.csv")
import_table("calls","whole.csv",True)
import_table("lines","listeners.csv")
import_table("eyes","looks.csv")
def key(file,start): return f"{file}@{float(start):.4f}"
def numeric(s):
    try: x=float(s); return math.isfinite(x)
    except (TypeError,ValueError): return False
def first(s):
    try:
        x=float(s.split()[0]); return x if math.isfinite(x) and x>0 else None
    except (ValueError,IndexError): return None
db.create_function("ckey",2,key)
db.create_function("finite",1,numeric)
db.create_function("firstgap",1,first)
db.create_function("log2",1,math.log2)
db.create_function("ln",1,math.log)
db.execute("ALTER TABLE calls ADD COLUMN ck TEXT")
db.execute("UPDATE calls SET ck=ckey(file,start)")
db.execute("CREATE UNIQUE INDEX idx ON calls(ck)")
Q="""
WITH eligible AS (
 SELECT l.call, l.encounter, l.deployment, CAST(c.clock AS REAL) t, log2(firstgap(c.gaps)) gap,
 CAST(l.before AS REAL) b, abs(CAST(l.before AS REAL)) ab,
 CAST(l.strength AS REAL) s, CAST(l.last AS REAL) last, ln(CAST(l.age AS REAL)) age,
 CAST(l.delay AS REAL) d, log2(CAST(l.quiet AS REAL)) q,
 CAST(l.way AS REAL)-CAST(l.before AS REAL) y
 FROM lines l JOIN calls c ON c.ck=l.call
 WHERE l.training='0' AND l.what='bout' AND l.delay<>'' AND l.own_ms=''
 AND NOT EXISTS (SELECT 1 FROM eyes WHERE eyes.call=l.call AND eye='not')
 AND c.deployment=l.deployment AND c.kind=l.kind
 AND abs(CAST(c.clock AS REAL)-CAST(l.moment AS REAL))<=.0011
 AND firstgap(c.gaps) IS NOT NULL
 AND finite(l.before) AND finite(l.strength) AND finite(l.last)
 AND finite(l.age) AND finite(l.delay) AND finite(l.quiet) AND finite(l.way)
 AND CAST(l.age AS REAL)>0 AND CAST(l.quiet AS REAL)>0
)
SELECT call,encounter,deployment,t,gap, count(*),avg(b),avg(ab),avg(s),avg(last),avg(age),
avg(d),avg(q),log2(1+count(*)),avg(y)
FROM eligible GROUP BY call,encounter,deployment,t,gap ORDER BY call
"""
R=db.execute(Q).fetchall()
assert len({r[0] for r in R})==len(R)
dep=sorted(set(r[2] for r in R))
x=np.array([list(r[6:14])+[r[2]==d for d in dep] for r in R])
g=np.array([r[4] for r in R])
t=np.array([r[3] for r in R])
e=np.array([r[1] for r in R])
y=np.array([r[14] for r in R])
w=t.astype("int64")//604800
def fit(A,train,test,weights):
    B=A[train]; center=np.average(B,axis=0,weights=weights)
    scale=np.sqrt(np.average((B-center)**2,axis=0,weights=weights))
    scale[scale<1e-12]=1
    D=np.column_stack((np.ones(len(train)),(B-center)/scale))
    P=np.column_stack((np.zeros(A.shape[1]), np.eye(A.shape[1])*math.sqrt(.1)))
    M=np.vstack((D*np.sqrt(weights[:,None]),P))
    S=np.r_[y[train]*np.sqrt(weights),np.zeros(A.shape[1])]
    coef=np.linalg.lstsq(M,S,rcond=None)[0]
    pred=coef[0]+((A[test]-center)/scale)@coef[1:]
    return float(np.mean(abs(y[test]-pred))), float(coef[-1])
a=[]; b=[]; betas=[]; details=[]
for wk in sorted(set(w)):
    test=[i for i in range(len(R)) if w[i]==wk]
    test_e={e[i] for i in test}
    train=[i for i in range(len(R)) if w[i]!=wk and e[i] not in test_e
           and all(abs(t[i]-t[j])>86400 for j in test)]
    assert len(train)>=20 and len({w[i] for i in train})>=5
    sizes=Counter(w[train])
    weight=np.array([1/sizes[w[i]] for i in train],dtype=float)
    weight/=sum(weight)
    aa,_=fit(x,train,test,weight)
    bb,beta=fit(np.column_stack((x,g)),train,test,weight)
    a.append(aa); b.append(bb); betas.append(beta)
    details.append([int(wk),len(test),len(train),int(sum(w!=wk)-len(train)),aa,bb])
print(json.dumps(dict(calls=len(R),listeners=sum(r[5] for r in R),
                      dates=len(set(t.astype("int64")//86400)),weeks=len(set(w)),
                      encounters=len(set(e)),deployments=len(dep),
                      baseline=float(np.mean(a)),added=float(np.mean(b)),
                      gain=float(np.mean(np.array(a)-b)),coef=float(np.median(betas)),
                      folds=details),indent=2))
