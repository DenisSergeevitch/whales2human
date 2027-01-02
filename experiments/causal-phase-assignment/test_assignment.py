from assign import assign
from measure import counts,labeled,grade,thresholds,ticks
import math
T=[.3+i for i in range(150)];C=[.34+i for i in range(24,150)]
p=[{'t':t,'rows':[[u,20.,0.] for u in T if u<t]} for t in [24,*ticks]]
h=assign(p,'phase');assert all(r['u'] is not None for r in h) and len(h)==144
h2=labeled(h,T,[]);assert counts(h2,T,36,84)['unique_T']==48 and grade(h2,T,0,12,.8)['classification']=='no_alarm'
q=[{'t':a['t'],'rows':a['rows']+[[u,21,0.] for u in C if u<a['t']]} for a in p];h3=assign(q,'phase');assert all(r['u'] is not None for r in h3)
q=[{'t':a['t'],'rows':a['rows']+[[.32+i,15,2] for i in range(24,a['t'])]} for a in p];z=assign(q,'phase');assert z[24]['reason']=='ambiguous' and z[-1]['reason']=='expired'
x=assign([{'t':a['t'],'rows':[]} for a in p],'phase');assert not any(r['u'] is not None for r in x)
print('phase, abstention/expiry, no seed, flat readout, unique numerator pass')
