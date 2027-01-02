"""Independent checks from the released tables, no score.py or align.py."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm, log, prod
from pathlib import Path
from statistics import mean

root = Path(__file__).resolve().parents[1]/"buzz-ends-in-sound"/"second"


def table(name):
    with (root/name).open() as f:
        return list(csv.reader(f))[1:]


def data():
    programs, plants = defaultdict(list), defaultdict(list)
    for i,what,source,_,val in table("last-clicks.csv"):
        dst = plants if source=="planted" else programs
        field = "real" if not what else "c" if what.endswith("calls") else "b"
        dst[i,field].append(int(F(val)*10**6))
    stream = {key:sorted(group) for key,group in programs.items()}
    known = {key:sorted(group) for key,group in plants.items()}
    label = {i:day for i,day,*_ in table("read.csv")}
    finished = {r[0] for key in ["read.csv","again.csv"] for r in table(key) if r[3]=="1"}
    # All 45 source dates must be tagged sperm for the reported panel.
    kinds = {(r[0][-3:],r[1]):r[-1] for r in table("../../whale-minutes/days.csv")}
    for key in ["../series.csv","series.csv"]:
        for i,_,date,rec,*_ in table(key):
            if (i,"real") in stream:
                assert kinds[rec[4:7],date.replace("-","")]=="sperm"
    return stream,known,label,finished


def ratio(t):
    return F(t[-3]-t[-6],t[-6]-t[-9])


def corner(t,d,maximize):
    # All eight endpoint choices. No formula from the first script.
    q=[t[-9],t[-6],t[-3]]
    candidates=[]
    for ds in product((0,d),repeat=3):
        x,y,z=[u-e for u,e in zip(q,ds)]
        assert x<y<z
        candidates.append((z-y)/(y-x))
    return (max if maximize else min)(candidates)


def paired(known,obs,day,finished):
    by=defaultdict(list)
    for i in sorted(finished & day.keys()):
        by[day[i]].append(i)
    w=lcm(*map(len,by.values()))
    def products(r):
        return [prod(r(i) for i in ids)**(w//len(ids)) for ids in by.values()]
    def effect(r):
        return float(prod(products(r)))**(1/(w*len(by)))
    compare=lambda i:ratio(obs[i,"c"])/ratio(obs[i,"real"])
    v=products(compare)
    # Reversing signs on a subset reaches the observed statistic iff
    # that subset's product is at most one. Compare without logs.
    flips=sum(prod(group)<=1 for k in range(len(v)+1) for group in combinations(v,k))
    print("Primary ratio and exact signs",f"{effect(compare):.7f}",flips,2**len(v))
    print("True call and detected control buzz ratios",*(f"{effect(r):.7f}" for r in [
        lambda i:ratio(known[i,"c"])/ratio(obs[i,"real"]),
        lambda i:ratio(obs[i,"b"])/ratio(obs[i,"real"])]))
    for d in map(F,[1200,2100,8000,12000]):
        def r(i,p=True):
            return corner(obs[i,"c"],d,not p)/corner(obs[i,"real"],d,p)
        print("Both-sides corners us",d,f"{effect(r):.6f}",f"{effect(lambda i:r(i,False)):.6f}")
    for d in [F(1226664,1000),F(1226666,1000)]:
        v=products(lambda i:corner(obs[i,"c"],d,False)/corner(obs[i,"real"],d,True))
        print("Above 1 at",float(d),"us",prod(v)>1)


def chords(seq,idx):
    # A convex witness lies below every chord between two measured
    # upper bounds. Try every triple including non-neighbors.
    return max([0]+[F((seq[b]-seq[a])*(idx[c]-idx[a])-(seq[c]-seq[a])*(idx[b]-idx[a]),
                      idx[c]-idx[a]) for a,b,c in combinations(range(len(seq)),3)])


def correct(t):
    q=chords(t[-6:],range(6))
    omit=min(chords(t[-5:],(0,*cols,5)) for cols in combinations(range(1,5),3))
    extra=min(chords((*cols,t[-1]),range(6)) for cols in combinations(t[-7:-1],5))
    return q,min(q,omit),min(q,extra),min(q,omit,extra)


def mismatch_count(truth,read,early,late):
    # Try all planted subsequences, matching right to left and as
    # late as possible to leave the longest free program prefix.
    best=len(truth)
    for n in range(len(truth),0,-1):
        if len(truth)-n>=best:
            break
        for subset in combinations(truth,n):
            j=len(read)-1
            for u in reversed(subset):
                while j>=0 and read[j]>u+late:
                    j-=1
                if j<0 or read[j]<u-early:
                    break
                j-=1
            else:
                best=min(best,len(truth)-n+len(read)-(j+1)-n)
    return best


def align(obs,known):
    edits=[Counter() for _ in range(3)]
    anchors=Counter()
    all_times=all_ranks=0
    before=after=0.
    for key,a in sorted(known.items()):
        b=obs[key]
        snapped=b.copy()
        flags=[]
        for i,t in enumerate(a):
            k=min(range(len(b)),key=lambda j:abs(b[j]-t))
            good=abs(b[k]-t)<=2100
            if good:
                snapped[k]=t
            if i in (3,6,9):
                flags.append(0 if not good else 2 if k-i==1 else 1)
        anchors.update(flags)
        all_times+=all(flags)
        all_ranks+=all(x==2 for x in flags)
        before+=abs(log(ratio(b)/ratio(a)))
        after+=abs(log(ratio(snapped)/ratio(a)))
        for j,(e,l) in enumerate(((2100,2100),(2100,12000),(12000,12000))):
            edits[j][mismatch_count(a,b,e,l)]+=1
    print("Same rank, shifted, absent",anchors[2],anchors[1],anchors[0],
          "all three times and ranks",all_times,all_ranks)
    print("Snapped/original error",f"{after/before:.7f}")
    for freq in edits:
        print("Edits 0 up",*[freq[k] for k in range(max(freq)+1)])


if __name__=="__main__":
    obs,known,day,finished=data()
    paired(known,obs,day,finished)
    rows=[correct(obs[i,"real"]) for i in finished]
    for d in [0,1200,2100,8000,12000]:
        print(d,"no edit, add, drop, either",*(sum(v<=d for v in col) for col in zip(*rows)))
    align(obs,known)
