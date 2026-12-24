"""Fit discrete-time delay hazards, mixed labels and the two single-role forecasts."""
from bisect import bisect_left
from collections import defaultdict
from functools import lru_cache
from math import exp, fsum, isfinite, log, log1p, sqrt, sumprod
import sys

A,B,BOTH = 1,2,3
EDGES = (2,5,10,15,20,25,30,35,40,50,70,100)
K = len(EDGES)
OMEGA = K+1
R = (0,-1,1,0)


def age(x):
    return bisect_left(EDGES,x) if x is not None else OMEGA


def due(x):
    return bisect_left((-10,-2,0,2,10),x) if x is not None else 6


def gaps(times):
    return tuple(times[-1-j]-times[-2-j] if len(times)>j+1 else None for j in (0,1))


def history(seq):
    # All times in tenths. Direct state is rebuilt from the prior prefix.
    t,current = seq[-1]
    run = 0
    for _,r in reversed(seq):
        if r!=current or run==4:
            break
        run+=1
    roles = tuple(seq[-j][1] if len(seq)>=j else 0 for j in (1,2,3,4,5))
    at,bt = ([s for s,r in seq if r&v] for v in (A,B))
    share = 5*(len(bt)+2)//(len(at)+len(bt)+4)
    previous = age(t-seq[-2][0] if len(seq)>1 else None)
    fixed = [*roles[:3],run,share,previous,current*(K+2)+previous]
    targets = []
    for times in (at,bt):
        g1,g2 = gaps(times)
        since = t-times[-1] if times else None
        targets.append(g1-since if g1 is not None else None)
        fixed.extend((min(4,sum(x>t-20 for x in times)),min(8,sum(x>t-100 for x in times)),
                      age(g1),age(g2),age(since)))
    return tuple(fixed),tuple(targets),roles


def dynamic(targets,current,index):
    end = EDGES[index]
    return (index,(current-1)*K+index,
            *(due(end-g if g is not None else None) for g in targets))


def transition(last,new,prob):
    if last==BOTH or new==BOTH:
        return None
    return -R[last]*(int(new==B)-prob)


def features(seq,errors,kind,index,base=None):
    fixed,targets,roles = base or history(seq)
    bins = fixed+dynamic(targets,roles[0],index)
    if kind in ("hazard","mixed","initial"):
        return bins,()
    # Give both forecasts the latest surprise and symmetric summaries
    # of the preceding two. A single residual requires two pure endpoints.
    # Use the latest whenever present. The summaries need all three.
    e,a,b = (errors[-j] if j<=len(errors) else None for j in (1,2,3))
    ok = None not in (e,a,b)
    z,d = (a+b,abs(a-b)) if ok else (0.,0.)
    r = R[roles[0]]
    real = (float(e is not None),e or 0.,r*(e or 0.),float(ok),z,d,r*z,r*d)
    if kind=="coarse":
        # Zero-based column 18 already contains the full role by fine delay.
        g = bisect_left((5,20),EDGES[index])
        bins += (3*(roles[0]-1)+g,)
    return bins,real


def unpack(row):
    # Candidate delay is a distribution coordinate, never a future input.
    bins,real = row
    return [(("x",j,k),1.) for j,k in enumerate(bins)]+[
            (("v",j,0),x) for j,x in enumerate(real) if x]


def sigmoid(z):
    p = exp(-abs(z))
    return (1 if z>=0 else p)/(1+p)


def logit(model,row):
    bins,real = row
    return (model["a"]+sum(col[x] if x<len(col) else 0. for col,x in zip(model["cat"],bins))+
            sumprod(model["num"],real))


def compact(rows,keys,beta):
    first = next(iter(rows))
    cats = [[0.]*(1+max(x[0][j] for x in rows)) for j in range(len(first[0]))]
    real = [0.]*len(first[1])
    for (typ,j,k),v in zip(keys,beta[1:],strict=True):
        if typ=="x":
            cats[j][k] = v
        else:
            real[j] = v
    return dict(a=beta[0],cat=cats,num=real)


def solve(matrix, rhs):
    """Solve a positive definite system by Cholesky, intercept first."""
    lower, y = [], []
    for i, row in enumerate(matrix):
        v = []
        for j in range(i):
            v.append((row[j]-sumprod(v, lower[j][:j]))/lower[j][j])
        diag = row[i]-sumprod(v,v)
        if not diag > 0:
            raise ArithmeticError("Ill-conditioned ridge system")
        root = sqrt(diag)
        y.append((rhs[i]-sumprod(v,y))/root)
        lower.append(v+[root])
    step = [0.]*len(y)
    for i in reversed(range(len(y))):
        step[i] = (y[i]-fsum(lower[j][i]*step[j] for j in range(i+1,len(y))))/lower[i][i]
    return step


def fit_numeric(rows,n,penalty):
    hits = sum(y for u,t,y in rows)
    b = [log(hits/(sum(t for u,t,y in rows)-hits))]+[0.]*(n-1)
    def score(b,grad):
        val = []
        if grad:
            rhs = [0.]+[-penalty*x for x in b[1:]]
            matrix = [[0.]*(j+1) for j in range(n)]
            for j in range(1,n):
                matrix[j][j] = penalty
        for items,total,yes in rows:
            z = fsum(b[j]*v for j,v in items)
            val.append(max(0.,z)*total-yes*z+total*log1p(exp(-abs(z))))
            if grad:
                p = sigmoid(z)
                resid,curv = yes-total*p,p*(1-p)*total
                for i,(j,v) in enumerate(items):
                    rhs[j]+=v*resid
                    row = matrix[j]
                    for k,u in items[:i+1]:
                        row[k]+=v*u*curv
        loss = fsum(val)+.5*penalty*sumprod(b[1:],b[1:])
        return (loss,rhs,matrix) if grad else loss
    for it in range(60):
        value,g,H = score(b,True)
        if max(map(abs,g))<1e-8:
            return b
        direction = solve(H,g)
        pred = sumprod(direction,g)
        for k in range(40):
            scale = .5**k
            candidate = [v+scale*u for v,u in zip(b,direction)]
            if score(candidate,False)<=value-.0001*scale*pred+1e-11:
                b = candidate
                break
        else:
            raise ArithmeticError("line search")
    raise ArithmeticError("solver")


def fit(rows,kind):
    yes = sum(y for t,y in rows.values())
    no = sum(t-y for t,y in rows.values())
    keys = sorted({key for row in rows for key,x in unpack(row)})
    code = {k:j+1 for j,k in enumerate(keys)}
    n = len(keys)+1
    if not min(no,yes) or (kind=="mixed" and min(no,yes)<20):
        beta = [log((yes+.5)/(no+.5))]+[0.]*(n-1)
    else:
        vals = [([(0,1.)]+sorted((code[key],val) for key,val in unpack(row)),t,y)
                for row,(t,y) in rows.items()]
        beta = fit_numeric(vals,n,5.)
    result = compact(rows,keys,beta)
    assert all(isfinite(x) for x in beta)
    for row in rows:
        assert abs(logit(result,row)-fsum([beta[0]]+[beta[code[k]]*x for k,x in unpack(row)]))<1e-10
    return result


@lru_cache(maxsize=2)
def groups(step):
    blocks = defaultdict(list)
    for d in range(step,101,step):
        blocks[age(d)].append(d)
    return tuple((j,ds[0],ds[-1],len(ds)) for j,ds in blocks.items())


def training(episodes,step,kind,stage=None):
    counts = defaultdict(lambda:[0,0])
    for day,seq in episodes:
        last = []
        errors = []
        for i,(t,r) in enumerate(seq):
            last.append((t,r))
            base = history(last)
            d,y = (seq[i+1][0]-t,seq[i+1][1]) if i+1<len(seq) else (101,0)
            if kind=="hazard":
                for j,start,end,size in groups(step):
                    if start>d:
                        break
                    q = counts[features(last,errors,kind,j,base)]
                    q[0]+=min(size,1+(d-start)//step)
                    q[1]+=int(start<=d<=end)
                continue
            if not y:
                break
            j = age(d)
            if kind=="mixed" or y!=BOTH:
                q = counts[features(last,errors,kind,j,base)]
                q[0]+=1
                q[1]+=int(y==(BOTH if kind=="mixed" else B))
            if stage:
                p = sigmoid(logit(stage[day],features(last,[], "initial",j,base)))
                errors.append(transition(r,y,p))
    return counts


def train(episodes,step):
    # Build the development residuals without training on their own date.
    days = sorted({d for d,_ in episodes})
    folds = {d:fit(training([e for e in episodes if e[0]!=d],step,"initial"),"initial")
             for d in days}
    models = {}
    for kind in ("initial","hazard","mixed","enhanced","coarse"):
        stage = folds if kind in ("enhanced","coarse") else None
        models[kind] = fit(training(episodes,step,kind,stage),kind)
    return models


def test():
    assert sum(z[3] for z in groups(2))==50
    assert transition(A,B,.7)>0 and transition(B,A,.7)>0
    assert transition(A,A,.2)<0 and transition(B,B,.2)<0
    assert transition(A,BOTH,.2) is None
    eps = [("a",((0,A),(1,B),(100,A))),("b",((0,A),(100,A),(104,B),(154,BOTH)))]
    q = training(eps,1,"hazard")
    assert tuple(map(sum,zip(*q.values())))==(1+99+100+100+4+50+100,5)
    models = train(eps,1)
    for k in ("enhanced","coarse"):
        x = features([(0,1)],[],k,0)
        assert isfinite(logit(models[k],x))
    print("Exposure, direction and regression checks passed")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:]!=["--test"]:
        raise SystemExit("Require assertions and --test")
    test()
