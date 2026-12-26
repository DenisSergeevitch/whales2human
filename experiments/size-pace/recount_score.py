"""recount.py, written from plan.md without size_pace.py, on the real pace; the same six lines as the plan's scorer."""
import sys, numpy as np; import recount as Q
for k in ('sys','1st'):
    T=Q.trains(Q.load(sys.argv[1],k)); y=[r[6] for r in T]; R=[]
    for lab,lo,ins in (('within date',None,False),('within date, 2.7 ms and up',2.7,False),('within recording',None,True)):
        s=Q.score(T,y,lo=lo,inside=ins); R.append(s)
        print(f"{k}, {lab}: {s['n_trains']} trains, {s['groups2']} groups, {s['cells2']} cells"); print(f"  slope {s['slope']:+.3f} slower {s['p_slower']:.4f} faster {s['p_faster']:.4f} below {s['p_below']:.4f}")
        print('  without',', '.join(f'{u} {v:+.3f}' for u,v in s['loo'].items()))
    if k=='sys': print('  row',Q.row(R[0],R[1]))
