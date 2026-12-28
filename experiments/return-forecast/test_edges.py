"""Artificial boundary cases only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import study
from score import Mark, Index


def row(t,i,role=1,g1=100000,g2=100000):
    return Mark(i,'sw061a','r',t,role,g1,g2,-1)


a=row(60000000,1,0,25000,500000)
p=row(0,2)
b=row(a.third+1000000,3)


def issue(*events):
    return study.collect(Index([a,*events]))[a]


assert issue(p,b).y==0
assert issue(row(-1,2),b).history=='no_recent'
assert issue(row(a.t-200000,2),b).history=='ready'
assert issue(row(a.t-199999,2),b).history=='incomplete'
assert issue(p,row(50000000,4,1,2000,90000),b).history=='incomplete'
assert issue(p,row(0,5),b).history=='prior_tie'
assert issue(p,row(a.third,5),b).history=='already_started'
assert issue(p,row(a.third+1,4),b).target.i==4
assert issue(p,row(b.t+1,4)).status=='no_mark'
assert issue(p,row(b.t,4),b).status=='tie'
assert issue(p,row(a.third+1,4,1,2000),b).status=='bad_opening'
assert issue(p,row(b.t,4,1,2001,1000000)).status=='scored'
assert issue(p,b,row(a.third-10000000,5,0),row(a.third,6,0)).x[-1]==1
assert not study.cue(row(0,7,0,24999)) and not study.cue(row(0,8,0,500001))
print('Window, timing, tie, history, and interval boundary tests passed.')
