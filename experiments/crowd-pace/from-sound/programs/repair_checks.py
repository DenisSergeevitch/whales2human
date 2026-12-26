"""repair_checks.py : after the second reviewer. Counts, thresholds and weights that the first two texts left out or named wrongly; nothing here changes a score. Run in the folder with the pickles, like score3.py"""
import csv,os,pickle,sys
from collections import Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=['x']
from score3 import *
i,y,xf,xh,pl=rows(); of,oh=others(); own=np.exp(known); d=y-known[i]
print('1. INTERVAL AGAINST ALONE, tracks of added whales. Median and counts: every track the same. Shares of the tracks: each track has the weight of its mix, 1 / (mixes of that added recording in the group), so an added recording found in more of its mixes counts more. Percent: interval / own - 1. Log: difference of the natural logarithm, as score3.py printed it')
for k,name in enumerate(G):
    j=pl&(g[i]==k); v=w0[i[j]]; e=d[j]; p=np.expm1(e); rec=a[i[j]]; same=np.mean([np.average(abs(p[rec==c])>.02,weights=v[rec==c]) for c in np.unique(rec)]); s=lambda c:f'{np.average(c,weights=v):.1%}'
    print(f'  others {name:4s} {j.sum()} tracks, median {100*np.median(p):+.2f}% | percent: over 2% {s(abs(p)>.02)}, (for comparison, not used: {same:.1%} if each of the {len(np.unique(rec))} added recordings with a track counts the same), over 10% {s(abs(p)>.1)}, {(p<-.1).sum()} shorter {(p>.1).sum()} longer | log: over .02 {s(abs(e)>.02)}, over .10 {s(abs(e)>.1)}, {(e<-.1).sum()} shorter {(e>.1).sum()} longer')
print("2. GROUPS WEIGHTED AS IN THE PAGE'S TABLE (2,442, 1,808, 2,260, 1,650 whales)"); P=np.array([2442,1808,2260,1650]); mixes=(P/np.bincount(g,w0,minlength=4))[g]; tracks=(P/np.bincount(g[i],w0[i],minlength=4))[g[i]]
print('  score3.py, both slopes with the weight of the mixes: %+.2f%%; the first with the weight of the tracks scored (critic): %+.2f%%'%(pct(cov(i,xf,y,mixes[i])-cov(allm,of,known,mixes))[0],pct(cov(i,xf,y,tracks)-cov(allm,of,known,mixes))[0]))
print('3. LEVEL ABOVE THE NOISE of the added whales (snr, median), faster and slower half'); L={r:[U[q][n]['whales'][0] for q,n in lone if q==r] for r in RECS}; al=np.median([w['interval'] for r in RECS for w in L[r]]); f=lambda w:float(w['row'][11])
for r in RECS:
    t=np.array([w['interval'] for w in L[r]]); q=np.array([f(w) for w in L[r]]); print(f'  AMAR{r}, {len(t)} whales:',*(f'split at {name} {c:.5f} s: faster {np.median(q[t<=c]):.2f}, slower {np.median(q[t>c]):.2f} dB;' for name,c in (('the median of both recorders',al),('its own median',np.median(t)))))
print('4. DIRECTIONS'); near=np.array([len(U[m['rec']][m['host']]['whales'])==0 for m in M]); print(f'  {(near&(g>0)).sum()} of {(g>0).sum()} mixes with whales in the published table of the host, but none counted there by my run: no direction, weight left as it is; {len({b[k] for k in np.flatnonzero(near&(g>0))})} hosts')
print('5. CROWDS OF SINGLE RECORDINGS (exactly one whale counted, an even one): how many hold two recordings of one day')
for arm in ('lot','close'):
    C=Counter(); T=Counter()
    for r in RECS:
        for j in csv.DictReader(open(f'crowds-{r}.csv')):
            if j['arm']==arm: z=[day(n) for n in j['members'].split()]; T[j['group']]+=1; C[j['group']]+=len(set(z))<len(z)
    print(f'  {arm}:',', '.join(f'others {q}: {C[q]} of {T[q]}' for q in ('0','1','2-3','4-7')))
print('  days of the',nL,'added recordings:',len(set(zip(sL,dL))))
import pandas as pd
print('6. COUNTED WHALES WITH A NEIGHBOUR UNDER 10 DEGREES AWAY: whales of one real recording (pace-development.csv, both recorders), crowds of single recordings; every counted whale the same'); turn=lambda x:abs((x+180)%360-180); near10=lambda z:[turn(np.delete(z,k)-z[k]).min()<10 for k in range(len(z))]
D=pd.read_csv(os.path.dirname(os.path.abspath(__file__))+'/../../repo/experiments/adeon/pace-development.csv'); D=D[D.recording.str[:7].isin(['AMAR384','AMAR705'])]; S={'2':(2,),'3 to 4':(3,4),'5 to 8':(5,6,7,8)}; J=[(j['arm'],np.array([float(U[r][n]['whales'][0]['row'][6]) for n in j['members'].split()])) for r in RECS for j in csv.DictReader(open(f'crowds-{r}.csv'))]
for name,k in S.items():
    real=[v for _,q in D.groupby('recording') if len(q) in k for v in near10(q.bearing.values)]; print(f'  {name} whales: real {np.mean(real):.1%} of {len(real)}',*(f'| {arm} {np.mean([v for q,z in J if q==arm and len(z) in k for v in near10(z)]):.1%}' for arm in ('lot','close')))
