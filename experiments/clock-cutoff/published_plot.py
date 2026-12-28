"""Each point is a pair of capped simulation scores under the same draw."""
from pathlib import Path
from collections import defaultdict
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
rows=defaultdict(dict)
with (root/'published.csv').open() as f:
    for r in csv.DictReader(f):
        rows[r['who'],int(r['seed'])][r['mode']]=float(r['E'])
ink='#142a3f'
teal='#006966'
highlight='#b24518'
fig,ax=plt.subplots(1,2,figsize=(11,6.4),facecolor='white')
fig.subplots_adjust(left=.09,right=.96,bottom=.242,top=.755,wspace=.24)
fig.text(.042,.915,'Refitting up to the query lowers most simulated scores',size=18.3,weight='bold',color=ink)
fig.text(.042,.851,'Each dot is one draw, scored with both clocks. Dashed lines mark the low-score cutoffs on each axis.',
         size=11.4,color=ink)
for k,(site,t,heading) in enumerate([('all',.343,'All neighbours   ·   1.4 ms'),('nearest',.303,'Nearest only   ·   1.8 ms')]):
    a=ax[k]
    x,y=np.array([[rows[site,s][mode] for s in range(351600,351664)] for mode in ('kept','prefix')])
    lo,hi=-.26,2.4
    added=(x.round(6)>t)&(y.round(6)<=t)
    assert not ((x.round(6)<=t)&(y.round(6)>t)).any()
    a.axhspan(lo,t,xmin=(t-lo)/(hi-lo),facecolor='#f9eee8',zorder=0)
    a.plot([lo,hi],[lo,hi],color='#8e9da9',lw=1,zorder=1)
    a.axvline(t,ls='--',lw=1.2,c='#6c7781')
    a.axhline(t,ls='--',lw=1.2,c='#6c7781')
    a.scatter(x[~added],y[~added],c=teal,alpha=.73,s=33,edgecolors='none',zorder=2)
    a.scatter(x[added],y[added],c=highlight,s=66,marker='D',lw=.8,edgecolors='white',zorder=3)
    a.set_title(heading,loc='left',size=12.7,color=ink,weight='bold',pad=10)
    a.set_xlim(lo,hi)
    a.set_ylim(lo,hi)
    ticks=[0,.5,1.,1.5,2.]
    a.set_xticks(ticks)
    a.set_yticks(ticks)
    a.tick_params(axis='both',length=0,pad=6,colors=ink,labelsize=10)
    for side in ['top','right']:
        a.spines[side].set_visible(False)
    for side in ['bottom','left']:
        a.spines[side].set_color('#cbd5db')
    a.text(.275,.94,f'{(y<x).sum()} of 64 below the diagonal',color=ink,size=10.8,
           transform=a.transAxes,va='top')
    a.text(.968,.055,f'Low scores   {(x<=t).sum()} → {(y<=t).sum()}',color=highlight,
           transform=a.transAxes,ha='right',size=11.3,weight='bold')
    a.set_xlabel('Full fit K (ms²)',fontsize=11,color=ink,labelpad=9)
    if not k:
        a.set_ylabel('Prefix fit P (ms²)',fontsize=11,color=ink,labelpad=7)
fig.text(.04,.092,'Diamonds mark draws crossing the cutoff only with P. The extra low score for the nearest case is one draw.',
         color=ink,size=10.6)
fig.text(.04,.047,'These are the sets chosen for K in #3811. They share recordings and do not give new biological limits.',
         color=ink,size=10.6)
fig.savefig(root/'published.png',dpi=140)
