"""Optional exact reconstruction from active constraints, validated on replay."""
from fractions import Fraction as F
from math import lcm
from pathlib import Path
import json
import runpy
import sys

v=runpy.run_path(str(Path(__file__).with_name('verify.py')))
api=v['api']
decode,compact,upper,separate=(api[x] for x in ('decode','compact','upper','separate'))


def solve(rows,n):
    """Solve independent rows as exact rationals. Ignore dependent rows."""
    basis={}
    for values in rows:
        r=list(map(F,values))
        for i,old in basis.items():
            if r[i]:
                r=[a-r[i]*b for a,b in zip(r,old)]
        j=next((i for i in range(n) if r[i]),None)
        if j is None:
            continue
        r=[x/r[j] for x in r]
        for i,old in basis.items():
            if old[j]:
                basis[i]=[a-old[j]*b for a,b in zip(old,r)]
        basis[j]=r
        if len(basis)==n:
            return [basis[i][-1] for i in range(n)]
    return None


def recover(row,w):
    mix=[(m,c,decode(s)) for m,c,s in row['mixture']]
    k=len(mix)
    columns=list(zip(*(d for m,c,d in mix)))
    total=sum(m for m,_,_ in mix)
    eq=[[1]*k+[1]]
    for a in columns:
        if abs(sum(m*x for x,(m,c,d) in zip(a,mix)))*10**8<=total:
            eq.append([*a,0])
    x=solve(eq,k)
    if not x or min(x)<0:
        return row
    den=lcm(*(u.denominator for u in x))
    new=[(int(u*den),c,d) for u,(_,c,d) in zip(x,mix) if u]
    bound=upper(new,w)
    if bound<F(row['upper']):
        return dict(row,mixture=[[m,c,api['encode'](d)] for m,c,d in new],upper=str(bound))
    return row


def exact_policy(game,w,cap,row):
    """Use tight rows plus constraints discovered by exact separation."""
    q,*p=row['policy']
    target=F(row['upper'])
    d=sum(w)
    free=[i for i,u in enumerate(p) if 0<u<q]
    if not free:
        return row
    def equation(c,a):
        const=sum(x*y*(z//q-c) for x,y,z in zip(a,w,p) if z in (0,q))
        return [a[i]*w[i] for i in free]+[target*d-const+c*sum(a[i]*w[i] for i in free)]
    rows=[equation(c,decode(s)) for m,c,s in row['mixture']]
    for _ in range(len(free)+1):
        guessed=rows[:]
        for j,i in enumerate(free):
            guessed.append([int(r==j) for r in range(len(free))]+[F(p[i],q).limit_denominator(20000)])
        solution=solve(guessed,len(free))
        if not solution or min(solution)<0 or max(solution)>1:
            break
        x=[F(u,q) for u in p]
        for j,i in enumerate(free):
            x[i]=solution[j]
        den=lcm(*(a.denominator for a in x))
        if den*d>=2**60:
            break
        policy=compact([int(u*den) for u in x],den)
        score,c,a=min(separate(game,w,policy,cap))
        if score==target:
            return dict(row,policy=policy,lower=str(score))
        rows.append(equation(c,a))
    return row


def run(folder,reader,source,dest):
    data=json.loads(Path(source).read_text())
    g=api['field'](folder,reader)
    for name,game,equal,budgets in api['conditions'](g):
        w,_=api['weights'](game.pop,equal)
        for cap in budgets:
            tag=f'{name}-{cap}'
            row=data[tag]
            row=recover(row,w)
            if row['lower']!=row['upper']:
                row=v['simplify'](game,w,cap,row)
            if row['lower']!=row['upper']:
                row=exact_policy(game,w,cap,row)
            data[tag]=row
            print(tag,row['lower'],row['upper'],flush=True)
    Path(dest).write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':
    run(*sys.argv[1:])
