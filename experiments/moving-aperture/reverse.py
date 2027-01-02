"""After review by @crimeacs. Reverse only the radial component of the path."""
from pathlib import Path
from collections import Counter
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from toy import evaluate


def audit(sign):
    group=Counter()
    radii,centre=[],[]
    separate=np.zeros((2,4),int)
    for phase in [.05,.15,.25,.35,.45]:
        e=phase+.5*np.arange(-180,180)
        for r in range(300,701):
            x,y=r+sign*1.5*e,2*e
            t=120+e+(np.hypot(x,y)-r)/1500
            b=np.degrees(np.arctan2(y,x))
            result=evaluate(t,b)
            eligible=np.array([n==1 for n,_,_ in result])
            flags=np.array([f for _,f,_ in result])
            separate[0]+=eligible
            separate[1]+=eligible*flags
            if not eligible.all():
                continue
            group[tuple(int(x) for x in flags)]+=1
            if flags[0]:
                centre.append(r)
            if flags[0] and not flags[1:].any():
                radii.append(r)
    total=sum(group.values())
    counts=np.sum([np.array(key)*cnt for key,cnt in group.items()],axis=0)
    earlier=sum(cnt for key,cnt in group.items() if not key[0] and any(key[1:]))
    print('approaching' if sign<0 else 'receding','all four eligible',total,'of 2005')
    print('flags 120, 103, 87, 71',*counts,'central only',len(radii),'earlier only',earlier)
    if radii:
        print('central-only min and max R (m)',min(radii),max(radii))
    print('max R with central flag',max(centre))
    effect=100*(counts[0]-counts[1:].mean())/total
    rates=separate[1]/separate[0]
    print('central minus earlier mean (pp)',f'{effect:.6f}')
    print('per-look denominators',*separate[0],'per-look contrast (pp)',f'{100*(rates[0]-rates[1:].mean()):.6f}')
    return total,effect


if __name__=='__main__':
    a,u=audit(-1)
    b,v=audit(1)
    print('directions equally weighted (pp)',f'{(u+v)/2:.6f}')
    print('fully eligible paths equally weighted (pp)',f'{(a*u+b*v)/(a+b):.6f}')
