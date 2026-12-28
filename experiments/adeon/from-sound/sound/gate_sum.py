import sys,glob; import numpy as np,pandas as pd
for n in sys.argv[1:]:
    A=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'dev/{n}-*.csv'))]); 
    for k,g in A.groupby('kind'):
        print(f'{n} {k}: {len(g)} seasons, recordings {g.recordings.median():.0f}, pair-minutes {g.minutes.median():.0f}, range bias {g.range_bias.mean():+.3f} sd {g.range_sd.mean():.3f} far {g.range_far.mean():.3f}, depth {g.depth_bias.mean():+.0f} sd {g.depth_sd.mean():.0f}, mixed {g["mixed"].mean():.3f} | true {g["true"].mean():+.3f} (sd {g["true"].std():.3f})')
        for c in ('all','others','other_recs','depth'):
            for m in ('real','turned','beyond','strangers','free','less'):
                v=f'{c}_{m}'
                if v not in g: continue
                x=g[v].dropna(); lo,hi=g[v+'_lo'],g[v+'_hi']; L=g[v]-g[v+'_f']*(g[v]-lo); U=g[v]+g[v+'_f']*(hi-g[v]); print(f'   {v:22s} mean {x.mean():+.3f} se {x.std()/len(x)**.5:.3f} sd {x.std():.3f} | below 0 {np.mean(hi<0):.0%} above 0 {np.mean(lo>0):.0%}, widened {np.mean(U<0):.0%} {np.mean(L>0):.0%}' + (f' | holds the true value {np.mean((lo<=g.true)&(hi>=g.true)):.0%}, r with true {np.corrcoef(g[v].fillna(0),g.true)[0,1]:.2f}' if m=='real' and c!='depth' else ''))
