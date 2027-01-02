"""Chronological predictors and leave-one-deployment-out ridge forecasts."""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from sources import Coverage, DIR, PAIRS, flag, load, shift, spans

# Row: direction, s, y, then intercept, B history, B update, A history,
# depth difference, A update, gap, cue, old, future.
B_UPDATE = [9, 10, 11]
A_LAST, CUE = 22, 24
LABELS = "H P P+buzz C F old future"
H, P, PB, C, F, OLD, FUTURE = range(7)


def erase(rc, starts, length):
    holes = spans((t, t+1000*length) for t in starts)
    if not holes:
        return rc
    pieces = []
    j = 0
    for a,b in rc.edges.reshape(-1,2):
        while j < len(holes) and holes[j][1] <= a:
            j += 1
        k = j
        while k < len(holes) and holes[k][0] < b:
            x,y = holes[k]
            if a < x:
                pieces.append((a,x))
            a = max(a,y)
            k += 1
        if a < b:
            pieces.append((a,b))
    return Coverage(pieces)


def history(tag, rc, s):
    i = tag.t.searchsorted(s, side="right")-1
    assert np.all((i>=2) & (tag.t[i]-tag.t[i-2]==120000))
    k = rc.edges.searchsorted(s)
    age = np.where(k%2, s-rc.edges[k-1], 0)
    return [rc.seconds(s-10000,s)/10, rc.seconds(s-60000,s-10000)/50,
            rc.seconds(s-300000,s-60000)/240, flag(tag.buzz,s-60000,s),
            flag(tag.buzz,s-300000,s-60000), tag.depth[i]/1000,
            (tag.depth[i]-tag.depth[i-2])/100, np.minimum(age,120000)/120000]


def build(tags, clean, mode="main", plant=0, verbose=False):
    chunks = []
    if verbose:
        print("A B grid supported priorB eligible cue breakB breakBcue stoppedA stoppedAcue old future")
    for d,(a,b) in enumerate(DIR):
        if mode=="omit" and d//2 in (4,5):
            continue
        A,B = tags[a], tags[b]
        ar,br = (clean[a],clean[b]) if mode=="clean" else (A.rc,B.rc)
        dt = (shift(a)-shift(b) if mode=="attach" else
              mode*1000 if isinstance(mode,int) else 0)
        grid = np.arange((B.lo+999)//1000*1000,B.hi,1000)
        valid = B.inside(grid-300000,grid+22000) & A.inside(grid-dt-300000,grid-dt+22000)
        if mode=="cut":
            valid &= grid+22000 <= min(A.cut+dt,B.cut)
        g = grid[valid]
        recent = ar.seconds(g-dt-10000,g-dt)>=5
        prior = br.seconds(g-5000,g)==5
        if plant:
            eligible = g[prior & recent]
            hits = flag(A.buzz,eligible-dt,eligible-dt+1000)
            br = erase(br,eligible[hits]+1000,plant)
            prior = br.seconds(g-5000,g)==5
        s = g[prior & recent]
        t, q = s+1000, s-dt
        u = q+1000
        cue = flag(A.buzz,q,u)
        old = flag(A.buzz,q-21000,q-20000)
        future = flag(A.buzz,q+21000,q+22000)
        bc,ac = br.seconds(s,t), ar.seconds(q,u)
        ae = ar.seconds(u-1,u)>0
        if verbose:
            print(a,b,len(grid),len(g),prior.sum(),len(s),cue.sum(),(bc<1).sum(),
                  ((bc<1)&cue).sum(),(~ae).sum(),((~ae)&cue).sum(),old.sum(),future.sum())
        if not len(s):
            continue
        hb,ha = history(B,br,s), history(A,ar,q)
        k = ar.edges.searchsorted(u)
        assert np.all(k>0)
        gap = np.where(ae,0,u-ar.edges[k-1])
        y = (B.any if mode=="union" else br).seconds(t,t+20000)
        chunks.append(np.column_stack([0*s+d,s,y,np.ones(len(y)),*hb,bc,br.seconds(t-1,t)>0,
                       flag(B.buzz,s,t),*ha,abs(hb[5]-ha[5]),ac,ae,np.minimum(gap,10000)/10000,
                       cue,old,future]))
    return np.vstack(chunks) if chunks else np.empty((0,30))


def features(stale):
    def cols(n,extra=()):
        return [i for i in range(n) if not stale or i not in B_UPDATE]+list(extra)
    return [cols(12), cols(21), cols(21,[24]), cols(24), cols(25), cols(24,[25]), cols(24,[26])]


def equal(values):
    return sum(values)/len(values)


class Folds:
    def __init__(self, data, stale=False):
        self.x = data[:,3:]
        self.y = data[:,2]
        self.d = data[:,0].astype(int)
        self.cols = features(stale)
        self.blocks = sorted(set(self.d//2))
        self.gram = {}
        for g in self.blocks:
            z = data[self.d//2==g,2:]
            self.gram[g] = z.T@z

    def score(self, name, omit=None, detail=False, quiet=False):
        rows = []
        for g in self.blocks:
            if g==omit:
                continue
            test = self.d//2==g
            xx, yy, dd = self.x[test], self.y[test], self.d[test]
            cue = xx[:,CUE].astype(bool)
            if cue.all() or not cue.any():
                if not quiet:
                    print(name, PAIRS[g][0], "abstain",len(cue),cue.sum())
                continue
            train = sum(self.gram[h] for h in self.blocks if h not in (g,omit))
            if np.isscalar(train):
                return None
            errors = []
            for j,cols in enumerate(self.cols):
                idx = np.array(cols)+1
                reg = np.eye(len(cols))*10
                reg[0,0] = 0
                beta = np.linalg.solve(train[np.ix_(idx,idx)]+reg,train[idx,0])
                if j==F:
                    slope = beta[-1]
                err = np.clip(xx[:,cols]@beta,0,20)-yy
                errors.append(err**2)
            loss = np.column_stack(errors)
            scores = []
            for label,mask in [("all",np.ones(len(cue),bool)),("cue",cue)]:
                piece = []
                for i in sorted(set(dd[mask])):
                    keep = mask & (dd==i)
                    part = loss[keep].mean(axis=0)
                    piece.append(part)
                    if detail:
                        print(label, ">".join(DIR[i]),keep.sum(),fmt(part))
                scores.append(equal(piece))
            rows.append([slope,*scores[0],*scores[1]])
            if detail:
                print("block", PAIRS[g][0], len(cue),cue.sum(),f"{slope:+.5f}",
                      fmt(scores[0]),"cue",fmt(scores[1]))
        if len(rows)<4:
            if not quiet:
                print(name,"abstain",len(rows))
            return None
        r = np.array(rows)
        if not quiet:
            print(name,len(r),len(self.d),int(self.x[:,CUE].sum()),(r[:,0]<0).sum(),
                  (r[:,1+C]>r[:,1+F]).sum(),fmt(r[:,1:8].mean(axis=0)),"cue",fmt(r[:,8:].mean(axis=0)))
        return r


def fmt(scores):
    return " ".join(f"{e:.6f}" for e in [*scores,scores[C]-scores[F]])


def gain(r, other=C, cue=False):
    k = 8 if cue else 1
    return (r[:,k+other]-r[:,k+F]).mean()


def rule(data,name,detail=False):
    folds = Folds(data)
    r = folds.score(name,detail=detail)
    stopped = data[data[:,3+A_LAST]==0]
    sub = Folds(stopped).score(name+"-stopped",detail=detail)
    removed = []
    for g in folds.blocks:
        leave = folds.score(name,omit=g,quiet=True)
        if leave is not None:
            removed.append(gain(leave))
            print(name,"without",PAIRS[g][0],f"{removed[-1]:+.7f}")
    if removed:
        print(name,"range",f"{min(removed):+.7f}",f"{max(removed):+.7f}")
    ok = (r is not None and sub is not None and len(removed)==len(folds.blocks)
          and min(removed)>0 and all(gain(r,j,c)>0 for j in [H,C] for c in [False,True])
          and min(gain(r,OLD),gain(r,FUTURE),gain(sub),gain(sub,cue=True))>0
          and np.all(r[:,0]<0) and (r[:,1+C]>r[:,1+F]).sum()>len(r)/2)
    print(name,"pass",bool(ok))
    return r


def main(folder):
    tags, clean = load(folder)
    data = build(tags,clean,verbose=True)
    print("summary: name votingBlocks decisions cues negativeSlopes wins",LABELS,"C-F cue",LABELS,"C-F")
    rule(data,"main",True)
    Folds(data,stale=True).score("preB")
    Folds(data[data[:,3+9]==1]).score("continuedB")
    for mode in [-5,5,-20,20,"attach","omit","cut","union","clean"]:
        Folds(build(tags,clean,mode)).score(str(mode))
    for duration in [5,2]:
        print("planted",duration)
        rule(build(tags,clean,plant=duration,verbose=True),"erase"+str(duration))


if __name__=="__main__":
    main(sys.argv[1])
