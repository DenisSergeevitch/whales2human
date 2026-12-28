"""Draw the central example with the actual catalogue labels."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import test as t

module=t.tracker()
old,new=(t.scene(module,n=n) for n in [0,6])
ink,blue,orange,purple,muted='#152f40','#087574','#c45122','#6a4d96','#445966'
fig=plt.figure(figsize=(11.6,5.8),facecolor='white')
fig.text(.033,.91,'Five missing clicks, two readings of the same pause',size=19,weight='bold',color=ink)
fig.text(.033,.848,'Every source stays at a fixed bearing. Only the six purple arrivals differ between recordings.',
         size=12.2,color=muted)
ax=fig.add_axes([.232,.408,.716,.356])
ax.set_xlim(-5.10,28.15)
ax.set_ylim(-1.5,5.6)
ax.axvspan(18,28,color='#f1edf7',zorder=0)
ax.axvspan(2.125,7.125,color='#e2f0ef',zorder=0)
ax.axvline(18,lw=1.15,c=purple,ls=(0,(4,3)))
for owner,y,color in [(0,0,blue),(1,4,orange),(2,2,purple)]:
    mask=(new.owner==owner)&(new.t>=235.25)&(new.t<268)
    x=new.t[mask]-240
    ax.plot(x,np.full_like(x,y),lw=1.2,c=color,alpha=.38)
    ax.scatter(x,np.full_like(x,y),s=36,color=color,zorder=3)
missing=np.arange(2,7)+.25
ax.scatter(missing,np.zeros(5),facecolor='white',edgecolor=blue,s=39,linewidth=1.5,zorder=4)
ax.text(4.625,.75,'B pauses',color=blue,ha='center',size=11,weight='bold')
ax.text(17.7,4.92,'Window closes',color=muted,ha='right',size=10.5)
ax.text(23,2.81,'Six later clicks',color=purple,ha='center',size=10.5,weight='bold')
ax.set_yticks([4,2,0],['C   ·   neighbour at 4°','Added source at 2°','B   ·   target at 0°'])
ax.set_xticks([-4,0,4,8,12,16,18,22,26])
ax.tick_params(length=0,labelsize=10.6,labelcolor=ink,pad=7)
ax.set_xlabel('Arrival time relative to the reference row (seconds)',size=11,labelpad=9,color=ink)
ax.spines[:].set_visible(False)
fig.text(.034,.187,"How many of C’s five clicks during B’s pause get B’s track label?",size=13.4,weight='bold',color=ink)
for x,record,name,color in [(.034,old,'Without the later clicks',ink),(.515,new,'With the later clicks',purple)]:
    j=(record.owner==1)&t.pause(record.t,5)
    n=int((record.labels[j]==t.modal(record,240)).sum())
    fig.text(x,.075,name,size=11.5,color=color)
    box=fig.add_axes([x+.234,.059,.102,.06])
    box.set(xlim=(-.65,4.65),ylim=(-.65,.65))
    box.axis('off')
    box.scatter(np.arange(5),np.zeros(5),s=65,edgecolor=orange,
                facecolors=[orange if k<n else 'white' for k in range(5)],linewidth=1.45)
    fig.text(x+.345,.074,f'{n} of 5',color=ink,weight='bold',size=12)
fig.savefig(HERE/'later.png',dpi=138)
