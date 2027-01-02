"""Visualize the dated primary comparison and the post hoc decomposition."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from score import load, means, hit

rows=[r for r in load(HERE) if r['state']=='pair']
dates=means(rows)
same=np.stack(list(dates.values()))
baseline = 'second' if same[:,2].mean()>same[:,1].mean() else 'first'
eligible=[sum(r['group']==day for r in rows) for day in dates]
contributions=[]
for group in [('first','second'),('agree',),('conflict',),('neither',)]:
    daily = []
    for day,n in zip(dates,eligible):
        daily.append(sum(hit(r,'both')-hit(r,baseline) for r in rows
                         if r['policy'] in group and r['group']==day)/n)
    contributions.append(100*np.mean(daily))
total=sum(contributions)
ink, grey, teal, rust, grid = '#152e40','#485e70','#006f68','#a4411b','#d5e2e5'
plt.rcParams.update({'font.size':11.4,'text.color':ink,'xtick.color':grey,'ytick.color':ink})
fig=plt.figure(figsize=(11.4,6),facecolor='white')
fig.text(.038,.92,'An extra buoy helped most when one timing estimate was missing',weight='bold',size=16.8)
fig.text(.04,.857,'Next pulse detected within 4 ms of the estimate   ·   452 paired attempts in eight date groups',color=grey)
fig.text(.04,.766,'Hit rate by date group',size=13.4,weight='bold')
fig.text(.55,.766,'Contribution to the overall gain',size=13.4,weight='bold')
fig.text(.04,.705,'Two-buoy rule',color=teal,weight='bold')
fig.text(.194,.705,'Single witness 2',color=ink)
fig.text(.55,.705,'Percentage points against single witness 2',color=grey)
a=fig.add_axes([.122,.245,.316,.394])
b=fig.add_axes([.697,.245,.262,.394])
for ax in (a,b):
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=grid,lw=.82)
    ax.tick_params(length=0,pad=7)
    for spine in ax.spines.values():
        spine.set_visible(False)
a.set(xlim=(0,100),ylim=(7.6,-.63),xticks=[0,25,50,75,100])
a.set_xticklabels(['0','25','50','75','100%'])
a.set_yticks(range(len(dates)),[('Dec ' if s[5:7]=='12' else 'Jan ')+str(int(s[8:])) for s in dates])
for j,(day,values) in enumerate(dates.items()):
    x,z = 100*values[0],100*values[2]
    a.plot([z,x],[j+.11,j-.11],lw=1.75,color=grey,zorder=2)
    a.scatter([z],[j+.11],marker='s',s=36,facecolor='white',edgecolors=ink,linewidths=1.5,zorder=3)
    a.scatter([x],[j-.11],s=48,marker='o',color=teal,zorder=4)
    a.text(110,j,str(eligible[j]),color=grey,ha='right',va='center',size=10.5)
a.text(110,-.98,'Trials',size=10.5,color=grey,ha='right')
b.set(xlim=(-2.6,8.7),ylim=(-.6,4.68),xticks=[-2,0,2,4,6,8])
b.set_yticks([4,3,2,1,0],['One estimate','Two agree','Two conflict','None','Net gain'])
b.axvline(0,color=ink,lw=.95)
b.axhline(.5,color=grid,lw=.88)
for y,g in zip([4,3,2,1,0],contributions+[total]):
    shade = ink if y==0 or g==0 else teal if g>0 else rust
    b.barh(y,g,height=.37,color=shade)
    b.text(max(0,g)+.25,y,(f'{g:+.2f}' if g else '0').replace('-','−'),
           color=shade,va='center',weight='bold',fontsize=10.6)
fig.text(.04,.116,'The planned minimum gain was 5 points. The observed gain was 4.58 points with equal weight per date group.',
         color=ink,size=11.15)
fig.text(.04,.052,'The comparison is retrospective. An arriving pulse on one buoy can already have been heard at another.',size=10.7,color=grey)
fig.savefig(HERE/'votes.png',dpi=140)
