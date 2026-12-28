"""Plot the primary pair contrasts. Reads the derived window table only."""
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from report import HERE, by_pair, h, load

data = [x for x in load(HERE/'windows.csv') if x['r']==.5 and x['status']=='admit'
        and x['up_listed'] is not None and x['up_changed'] is not None]
pairs = by_pair(data)
values = np.array([np.mean([h(x,'up_listed')-h(x,'up_changed') for x in g])
                   for g in pairs.values()])
site = np.array([g[0]['recorder'][:3] for g in pairs.values()])
sample = np.random.default_rng(271226).integers(len(values),size=(19999,len(values)))
lo,hi = np.percentile(values[sample].mean(axis=1), [2.5,97.5])
avg = values.mean()
ink, muted, teal, rust = '#142c3d','#425869','#006c70','#a24822'
fig, ax = plt.subplots(figsize=(10.1,5.3))
fig.subplots_adjust(left=.248, right=.955, bottom=.238, top=.764)
fig.text(.037,.905,'How much larger was the change on the list?',size=19,weight='bold',color=ink)
fig.text(.037,.837,'Each dot gives one pair of recordings. Both methods applied a 10 dB gain.',size=12,color=muted)
ax.set_xlim(-.42,2.72)
ax.set_ylim(-.46,4.96)
ax.set_xticks([-.25,0,.5,1,1.5,2,2.5],['−0.25','0','0.5','1','1.5','2','2.5'])
ax.axvline(0,color=muted,lw=1)
ax.axvline(1,color=rust,lw=1.4,ls=(0,(3,3)))
ax.text(1.04,4.55,'1 dB criterion',color=rust,fontsize=10)
labels=[]
for y,(key,label) in enumerate([('HAT','Cape Hatteras'),('JAX','Jacksonville'),
                               ('VAC','Virginia Canyons'),('WIL','Wilmington')],1):
    points=np.sort(values[site==key])
    labels.append(f'{label}  ({len(points)})')
    ax.axhline(y,color='#d7e4ea',lw=.8,zorder=0)
    # Vertical separation is only to keep near neighbours readable.
    levels=[]
    for i,v in enumerate(points):
        level=next(k for k in [0,1,-1,2,-2,3,-3] if all(
            abs(v-points[j])>.064 or k!=l for j,l in enumerate(levels)))
        levels.append(level)
        ax.scatter(v,y+.23*level,s=66,color=teal,edgecolor='white',lw=.7,zorder=3)
ax.plot([lo,hi],[0,0],color=ink,lw=2.6,solid_capstyle='round')
ax.scatter(avg,0,marker='D',s=75,color=ink,zorder=4)
ax.text(hi+.09,0,f'{avg:+.2f} dB   ({lo:.2f} to {hi:.2f})',va='center',color=ink,fontsize=10.5,
        weight='bold',bbox=dict(color='white',pad=2))
ax.set_yticks(range(5),[f'All pairs  ({len(pairs)})',*labels])
ax.tick_params(length=0,labelsize=10.5,pad=9,labelcolor=ink)
ax.spines[:].set_visible(False)
ax.set_xlabel('Absolute change on the list minus absolute change in sound (dB)',color=ink,labelpad=10,fontsize=11)
fig.text(.037,.055,f'{len(data)} windows measured both ways at half amplitude. The line shows the 95% interval from resampling pairs.',
         color=muted,size=10)
fig.savefig(HERE/'levels.png',dpi=140,facecolor='white')
