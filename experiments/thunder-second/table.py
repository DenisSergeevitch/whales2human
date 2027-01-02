"""table.py HOURS FLASHES positions.csv > flashes.csv: our own counts for every flash within 15 km"""
import sys,numpy as np
import score as Q
print('recorder,date,km,clicks_before,clicks_after,level_change_low_db,level_change_mid_db,level_change_clickband_db,quiet_two_minutes_before,stretch')
for h in Q.H:
    t=Q.times(h); f=h['fl']; near=f[(f[:,1]<15)]
    if not len(h['c']): continue
    for x in t:
        k=near[near[:,0]==x][0,1]; u=np.array([x]); L=[float((Q.lev(h[b],h['step'],u,0,15)-Q.lev(h[b],h['step'],u,-15,0))[0]) for b in ('low','mid','sperm')]
        quiet=not ((near[:,0]<x)&(near[:,0]>x-120)).any(); print('%s,%s,%.1f,%d,%d,%.2f,%.2f,%.2f,%d,%s'%(h['dep'],h['nm'][:8],k,Q.count(h['c'],u,-20,0)[0],Q.count(h['c'],u,0,20)[0],*L,quiet,h['nm'][9:13]+'-%02d'%(x//300)))
