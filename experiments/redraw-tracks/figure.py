"""Draw the switched interval from the saved sensitivity numbers."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

here=Path(__file__).resolve().parent
lines=(here/'explain.txt').read_text().splitlines()
start,_,span,*_=next(x for x in lines if x.startswith('fixed ')).split()[1:]
start=float(start)
end=start+float(span)
extra=[tuple(map(float,x.split()[-4:])) for x in lines if x.startswith('relative time,')]
assert len(extra)==2
b,c=sorted(x[0] for x in extra)
ink,muted,teal,red='#152b42','#475b69','#006458','#a94323'
fig,ax=plt.subplots(figsize=(10.8,4.75))
fig.subplots_adjust(left=.242,right=.952,bottom=.277,top=.73)
fig.text(.035,.901,'The same surviving peaks, a different track assignment',size=18,color=ink,weight='bold')
fig.text(.035,.822,'Virginia Canyons   ·   16 April 2019   ·   One artificial deletion   ·   A gap must reach 4 seconds',size=11.3,color=muted)
ax.set_xlim(1.35,7.55)
ax.set_ylim(-.51,1.48)
ax.axvspan(2.125,7.125,color='#f1f4f6',zorder=-2)
for y,values in [(1,[start,end]),(0,[start,b,c,end])]:
    ax.plot([values[0],values[-1]],[y,y],c=muted,lw=1,zorder=1)
    ax.scatter([start,end],[y,y],s=76,color=ink,zorder=3)
    for first,second in zip(values,values[1:]):
        size=second-first
        color=red if size>=4 else teal
        ax.plot([first,second],[y,y],c=color,lw=2.2,zorder=2)
        ax.text((first+second)/2,y+.16,f'{size:.2f} s',ha='center',size=11,weight='bold',color=color)
    if y==0:
        ax.scatter([b,c],[0,0],s=97,marker='D',color=teal,zorder=3)
        for t in (b,c):
            ax.text(t,-.255,f'+{t:.2f}',ha='center',color=teal,weight='bold',size=10.5)
    else:
        ax.scatter([b,c],[1,1],s=88,marker='D',facecolor='white',edgecolor=muted,lw=1.2,zorder=3)
ax.text((2.125+7.125)/2,.51,'11 detections removed within 3°',color=muted,ha='center',size=10.5)
ax.set_yticks([1,0],['Frozen labels  ·  gap','Refit  ·  no gap'])
ax.set_xticks(np.arange(2,8))
ax.tick_params(length=0,pad=6,labelcolor=ink,labelsize=11)
ax.set_xlabel('Seconds after the reference time',color=ink,size=10.5,labelpad=7)
ax.spines[:].set_visible(False)
fig.text(.035,.058,'The diamonds mark two peaks outside 3°. Refitting adds both to the track. The first alone erases the gap.',
         color=ink,size=10.5)
fig.savefig(here/'interval.png',dpi=135)
