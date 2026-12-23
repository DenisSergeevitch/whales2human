"""Pre-score support census for reply timing paired with second interval."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import groupby
from math import ceil, expm1, log
from pathlib import Path
import json
import runpy
import sys

reader = runpy.run_path(str(Path(__file__).with_name("tempo_reader.py")))
S = 10**12
M = S//1000
TRAIN = "106a 114b 119a 061b 078a 085a 090b".split()
TEST = "091a 097a 100a 103a 115b 133a 134a".split()
ALT = ["091b","097a","100b",*TEST[3:]]
END = {tag:(v-30)*S for tag,v in zip(TRAIN,(30655,23390,33470,26830,35600,34260,32485))}


def bound(factor):
    d = log(factor)/2
    c = d/-expm1(-d)
    k = c-1-log(c)
    required = .8*log(.8/.05)+.2*log(.2/.95)
    return dict(odds=factor, maximum=k, need=required, n=ceil(required/k))


def good(r,n):
    return len(r.clicks)>n and all(15*M<=r.clicks[j+1]-r.clicks[j]<=500*M for j in range(n))


def median(rows,role):
    by = defaultdict(list)
    k = role+1
    for r in rows:
        if r.role==role and good(r,k) and r.clicks[k]<=END[r.tag[2:]]:
            by[r.day].append(r.clicks[k]-r.clicks[k-1])
    assert len(by)==7
    pairs = sorted((g,Fraction(1,len(a))) for a in by.values() for g in a)
    mass = Fraction()
    for g,v in pairs:
        mass+=v
        if mass*2>=len(by):
            return g,len(pairs)
    raise ArithmeticError()


def histories(rows,mode,cut,c):
    rows = sorted(rows,key=lambda x:(x.s,x.line))
    blocks = [tuple(g) for _,g in groupby(rows,lambda x:x.s)]
    c["unknown"]+=sum(r.role is None for r in rows)
    c["ties"]+=sum(len(group)>1 for group in blocks)
    c["rows"]+=len(rows)
    c["wearer"]+=sum(r.role==1 for r in rows)
    used = set()
    for i,group in enumerate(blocks):
        if not any(r.role==1 for r in group):
            continue
        p = group[0]
        if len(group)!=1:
            c["p_tied"]+=sum(r.role==1 for r in group)
            continue
        deadline = p.s+12*S
        if deadline>END.get(p.tag[2:],10**30):
            c["release"]+=1
            continue
        if i+1==len(blocks) or blocks[i+1][0].s>p.s+8*S:
            c["no_next_in_eight"]+=1
            continue
        following = blocks[i+1]
        if len(following)>1:
            c["a_tied"]+=1
            continue
        a = following[0]
        if a.role!=0:
            c["next_wearer" if a.role==1 else "uncertain"]+=1
            continue
        if not good(a,1):
            c["a_invalid"]+=1
            continue
        t = a.s+600*M if mode=="fixed" else a.clicks[1]+(100 if mode=="main" else 250)*M
        if i+2<len(blocks) and blocks[i+2][0].s<=t:
            c["intervening"]+=1
            continue
        if not S<=t-p.s<=8*S:
            c["age"]+=1
            continue
        c["issues"]+=1
        c["prefix_flags"]+=int(p.flag or a.flag)
        c["prefix_truncated"]+=int(not p.complete or not a.complete)
        sign = int(a.clicks[1]-a.s<cut)-int(a.clicks[1]-a.s>cut)
        c["nonzero"]+=int(sign!=0)
        outcome = "absent"
        target = None
        for z in blocks[i+2:]:
            if z[0].s>deadline:
                break
            if any(r.role is None for r in z):
                outcome = "unknown_before_b"
                break
            if not any(r.role==1 for r in z):
                continue
            if len(z)>1:
                outcome = "b_tied"
                break
            target = z[0]
            assert target.line not in used
            used.add(target.line)
            outcome = "measurable" if good(target,2) else "b_invalid"
            break
        c[outcome]+=1
        if outcome=="measurable":
            c["truncated_b"]+=int(not target.complete)
            c["b_flags"]+=int(target.flag)
            c["active"]+=int(sign!=0)
            if not (p.flag or a.flag or target.flag):
                c["screen"]+=1
                c["screen_active"]+=int(sign!=0)
        yield p,a,t,sign,target,outcome


def panels(data,extra):
    raw = reader["earlier"](Path(data))
    for label,tags in (("dev",TRAIN),("later",TEST),("alt",ALT)):
        yield label,[r for r in raw if r.tag[2:] in tags]
    if extra is None:
        return
    may = reader["may"](Path(data),Path(extra))
    yield "may",[r for r in may if r.rec not in ("sw140b_Coda_27","sw143a_Coda_8")]
    yield "full",may


def census(rows,mode,cut):
    groups = defaultdict(list)
    for r in rows:
        groups[r.day,r.tag,r.rec].append(r)
    by = defaultdict(Counter)
    for (day,tag,rec),block in sorted(groups.items()):
        list(histories(block,mode,cut,by[day]))
    total = sum(by.values(),Counter())
    assert total["issues"]==sum(total[k] for k in ("absent","unknown_before_b","b_tied","b_invalid","measurable"))
    assert total["wearer"]==sum(total[k] for k in ("issues","p_tied","release","no_next_in_eight",
                                   "a_tied","next_wearer","uncertain","a_invalid","intervening","age"))
    return dict(summary=total, daily=by)


def test():
    def mark(i,role,t):
        return reader["Call"]("test","date","session",i,role,(t,t+100*M,t+230*M),True,False)
    p = mark(1,1,0)
    a = mark(2,0,800*M)
    b = mark(3,1,12*S)
    def check(v):
        return census(v,"main",101*M)["summary"]
    assert check([p,a,b])["active"]==1
    assert check([p,a,mark(4,0,S),b])["issues"]==0
    assert check([p,a,mark(4,0,S+1),b])["active"]==1
    assert check([p,a,mark(4,0,b.s),b])["b_tied"]==1
    assert check([p,a,mark(4,1,b.s+1)])["absent"]==1
    assert check([p,a,mark(4,0,a.s),b])["a_tied"]==1
    assert check([p,a,b._replace(flag=True)])["screen"]==0
    assert check([p,a,b._replace(clicks=(b.s,))])["b_invalid"]==1
    assert bound(2)["n"]==128 and bound(3)["n"]==51
    print("Onset, tie, issue, endpoint and information checks passed")


def run(data,extra=None):
    views = dict(panels(data,extra))
    cuts = [median(views["dev"],r) for r in (0,1)]
    print(json.dumps(dict(cuts=cuts,limits=[bound(f) for f in (2,3)])))
    for mode in ("main","late","fixed"):
        for name,rows in views.items():
            print(json.dumps(dict(name=name,mode=mode,**census(rows,mode,cuts[0][0]))))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Require assertions")
    if sys.argv[1:]==["--test"]:
        test()
    else:
        run(*sys.argv[1:])
