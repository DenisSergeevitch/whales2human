"""written after the scores with two verticals: what the recorder wil532 does to them. Both scores without it, for it alone, and without its recordings before 6 April 2020 or from then on.
usage, in the folder check.py makes: leave.py"""
import sys,os; sys.path.insert(0,'.')
import pandas as pd,score,score2 as S
c=['deployment','file','depth','range','bearing']; smp=pd.read_csv('sample.csv'); P=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); E=pd.read_csv('extras-2.csv'); E['bearing']=E.b; E=E[c]
T=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv')[c]
def both(d,name):
    d=d.reset_index(drop=True); r,_=score.score(d[[k in P for k in zip(d.deployment,d.file)]].reset_index(drop=True),ref=d,verbose=False)
    print(f"{name}\n   plan's frozen score: plain %+.2f (%+.2f to %+.2f), %d pairs, %d days | less strangers %+.2f (%+.2f to %+.2f), %d pairs, %d days"%(*r['res'],*r['less'])); S.show(d,"   page's definitions",only=P)
w=lambda d:d.deployment=='wil532'
both(E[~w(E)],'ours without wil532'); both(T[~w(T)],'the table without wil532')
both(E[E.deployment!='sav509'],'ours without sav509'); both(E[E.deployment!='wil504'],'ours without wil504')
O=pd.read_csv('posted.csv'); O=O[(O.turn==0)&O.enter][c]; O=O[w(O)].reset_index(drop=True); r,_=score.score(O[[k in P for k in zip(O.deployment,O.file)]].reset_index(drop=True),ref=O,verbose=False); print("wil532 alone as posted, one vertical\n   plan's frozen score: plain %+.2f (%+.2f to %+.2f), %d pairs, %d days | less strangers %+.2f (%+.2f to %+.2f), %d pairs, %d days"%(*r['res'],*r['less']))
both(E[w(E)],'ours, wil532 alone'); both(T[w(T)],'the table, wil532 alone')
both(E[~(w(E)&(E.file<'20200406'))],'ours without wil532 before the tilt')
both(E[~(w(E)&(E.file>='20200406'))],'ours without wil532 after the tilt')
