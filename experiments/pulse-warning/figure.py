"""Static figure for the T-4908 post-score latency calculation."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

sys.path.insert(0,str(Path(__file__).resolve().parent))
from delay import collect, curve

rows,_,_ = collect()
ink,muted,green,red,grid = '#142b3d','#425c71','#006d63','#ad471b','#dae3e8'
fig=plt.figure(figsize=(11.8,6.0),facecolor='white')
fig.text(.04,.917,'The time available to warn another buoy varied across dates',
         size=17,weight='bold',color=ink)
fig.text(.041,.854,'171 linked histories   ·   Arrival within 4 ms of the estimate   ·   At least 50 ms of warning required',
         size=11.6,color=muted)
fig.text(.041,.763,'Gain over the strongest prior estimate',size=13.1,weight='bold',color=ink)
fig.text(.041,.71,'Percentage points with equal weight per date',size=10.7,color=muted)
ax=fig.add_axes([.088,.254,.445,.39])
ax.set(xlim=(8,135),ylim=(-12,41),xticks=[10,30,50,70,90,110,130],yticks=[-10,0,10,20,30,40])
ax.set_xlabel('Processing and relay delay (ms)',color=muted,size=10.3,labelpad=6)
ax.tick_params(colors=muted,labelsize=10,length=0,pad=6)
ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: ('+' if v>0 else '')+str(int(v)).replace('-','−')))
for sp in ax.spines.values():
    sp.set_visible(False)
ax.grid(axis='y',color=grid,lw=.8)
ax.axhline(0,color=ink,lw=.9)
for data,color,style in [(rows,green,'-'),({k:v for k,v in rows.items() if k!='2023-12-15'},red,'--')]:
    _,base,steps=curve(data)
    x,y=zip(*[(s/16,float(z-base)*100) for s,z in steps])
    ax.step((*x,450),(*y,y[-1]),where='post',color=color,lw=2,ls=style)
    for t in [10,50,100]:
        v=next(b for a,b in reversed(list(zip(x,y))) if a<=t)
        ax.scatter(t,v,s=29,zorder=6,color=color,marker='o' if color==green else 's')
ax.text(51,27,'All three dates',size=10.8,color=green,weight='bold')
ax.text(50,-10.5,'Without Dec 15',size=10.5,color=red,weight='bold')
fig.text(.591,.763,'Timely hits at three delays',size=13.1,weight='bold',color=ink)
xs=[.796,.873,.947]
for x,t in zip(xs,(10,50,100)):
    fig.text(x,.672,str(t)+' ms',ha='right',size=10.4,color=muted)
fig.text(.591,.672,'Date   /   attempts',size=10.4,color=muted)
for y,(date,group) in zip((.586,.504,.422,.302),list(rows.items())+[('All',sum(rows.values(),[]))]):
    total = date=='All'
    name = ('All' if total else 'Dec '+str(int(date[-2:])))+'   /   '+str(len(group))
    style=dict(size=11.7,weight='bold' if total else 'normal',color=ink)
    fig.text(.591,y,name,**style)
    for x,t in zip(xs,(10,50,100)):
        value=sum(r.timely(16*t) for r in group)
        fig.text(x,y,str(value),ha='right',**style)
for y in [.641,.386]:
    fig.add_artist(plt.Line2D([.59,.948],[y,y],color=grid,lw=1))
fig.text(.041,.095,'The earlier estimates keep a 10 ms delay. Only the delay of the new warning changes.',size=10.7,color=ink)
fig.text(.041,.039,'Only three of eight dates provided links. The planned comparison required five dates.',size=10.7,color=muted)
fig.savefig(Path(__file__).with_name('delay.png'),dpi=145)
