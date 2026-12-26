"""After the score: how much hangs on minutes of 2019 in which the table lost a buzz mark?
Usage: python3 lost_marks.py $C/minutes.csv $C
The dives with lost marks (start of dive, minutes lost) are read from the output of #2964 by
@sergey-nechaev at 29c6773a7, experiments/buzz-marks/output.txt. Only their start times are quoted here."""
import sys, io, contextlib, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, rdata
with contextlib.redirect_stdout(io.StringIO()): import score
LOST={'sw19_244a':[('09-02 15:20',4),('09-02 15:51',20),('09-02 16:51',18),('09-02 17:45',27),('09-02 18:44',16),('09-02 19:40',23),('09-02 20:41',25),('09-02 21:43',1),('09-02 22:45',4),('09-03 01:53',2)],
      'sw19_255b':[('09-12 11:04',25),('09-12 12:06',1),('09-12 13:06',19),('09-12 15:05',17),('09-12 16:06',25),('09-12 17:09',22),('09-12 18:14',8)]}
m=rdata.conversion.convert(rdata.parser.parse_file(sys.argv[2]+'/s160w/s.Rdata'))['mtab'].sort_values(['ind','datetime'])
T=score.T; hit={}
for tag,L in LOST.items():
    t=m[m.ind==tag].datetime.values
    for dive,g in T[T.tag==tag].groupby('dive'):
        a=int(dive.split('-')[1]); lo,hi=t[a],t[a+len(g)-1]
        for s,n in L:
            q=pd.Timestamp(f'2019-{s}').timestamp()
            if lo-180<=q<hi: hit[dive]=max(hit.get(dive,0),n)
    print(f'{tag}: {T[T.tag==tag].dive.nunique()} dives scored, {sum(d.startswith(tag) for d in hit)} of them with a lost mark, {sum(d.startswith(tag) and n>=5 for d,n in hit.items())} with five or more')
sets=[('as planned',set()),('without dives that lost five marks or more',{d for d,n in hit.items() if n>=5}),('without any dive that lost a mark',set(hit)),('without both tags',set(T.dive[T.tag.isin(LOST)]))]
for lab,out in sets:
    score.T=T[~T.dive.isin(out)]; print(lab)
    for nm,kw in (('all Norwegian dates',{}),('new dates alone',dict(new=1)),('all, no new dives after a sonar experiment',dict(before=True)),('  nor after other sonar or whales',dict(before=True,quiet=True))):
        z=score.load('N',**kw); ok=z['ok']&(z['rc']>0); n=len(z['A']); r=ok[np.arange(n),np.maximum(z['A']-2,0)].sum(); score.show(f'{nm}, {n} dives, {r} climbs at risk',score.fit(z,ok=ok))
        if not kw: score.show('  the same, one minute earlier',score.fit(z,ok=ok,guard=3))
