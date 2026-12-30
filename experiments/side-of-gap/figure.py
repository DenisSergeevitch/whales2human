"""T-4687: display every date and the full widening cross-tabulation."""
from pathlib import Path
import sys
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from score import bydate, net, read

links = {k:r['original'] for k,r in read(here/'linked.csv').items() if k[0]==0}
daily = bydate({k:net(row) for k,row in links.items()})
with (here/'call-flags.csv').open() as f:
    calls = list(csv.DictReader(f))
removed = [r for r in calls if r['core']=='1' and r['wide']=='0']
four = [sum(r['ahead']+r['behind']==mask for r in removed) for mask in ['01','10','00','11']]
ink, muted, line = '#142f41','#475e6e','#dbe4e8'
teal, ochre = '#006f65','#aa481f'
plt.rcParams.update({'font.size':11,'text.color':ink,'xtick.color':muted,'ytick.color':muted})
fig = plt.figure(figsize=(11.2,6.35),facecolor='white')
fig.text(.035,.925,'Did the next clicks come from the side predicted by drift?',size=18,weight='bold')
fig.text(.035,.866,'Prediction from 15 seconds of earlier directions. Results from two separate checks at Blake Escarpment.',
         color=muted,size=11)
fig.text(.035,.776,'Timing matches across recorders',weight='bold',size=13.2)
fig.text(.035,.722,'Net forward matches per 100 predictions',color=muted)
fig.text(.564,.776,'Gaps lost in the wider sector',weight='bold',size=13.2)
fig.text(.564,.722,'Which half erased the gap at the call?',color=muted)
left=fig.add_axes([.112,.212,.334,.45])
left.set_axisbelow(True)
left.grid(axis='x',color=line,lw=.8)
left.set(xlim=(-20,12),xticks=[-20,-15,-10,-5,0,5,10],ylim=(10.6,-.7))
left.axvline(0,color=ink,lw=1.)
left.tick_params(axis='both',length=0,pad=7)
for s in left.spines.values():
    s.set_visible(False)
left.set_yticks(range(len(daily)),[('Oct ' if d[4:6]=='10' else 'Nov ')+str(int(d[-2:])) for d in daily])
for y,(day,avg) in enumerate(daily.items()):
    color=teal if avg>0 else ochre
    left.hlines(y,0,100*avg,color=color,linewidth=2.6)
    left.scatter([100*avg],[y],s=38,color=color,marker='o' if avg>0 else 's',zorder=3)
    left.text(13.4,y,str(sum(k[1]==day for k in links)),ha='right',va='center',color=muted,size=10.5)
left.text(13.4,-1.04,'Links',ha='right',size=10,color=muted)
right=fig.add_axes([.765,.348,.168,.298])
right.set(xlim=(0,15),ylim=(-.55,3.55))
right.axis('off')
for row,(name,n,color) in enumerate(zip(['Forward only','Backward only','Either half alone','Both required'],
                                         four,[teal,ochre,ink,muted])):
    y=3-row
    right.text(-.95,y,name,ha='right',va='center',size=11.25)
    right.barh(y,n,height=.49,color=color)
    right.text(n+.52,y,str(n),ha='left',va='center',color=color,weight='bold',size=12)
fig.text(.564,.255,'72 gaps at 3°  →  39 gaps at 10°',weight='bold',size=12)
fig.text(.564,.194,'The two halves were often interchangeable.',size=10.8,color=muted)
fig.text(.035,.096,'The date average was −2.29. The strongest control gave +0.28. Positive values favour the predicted side.',
         color=ink,size=11.1)
fig.text(.035,.043,'Left panel uses 223 links in other files. Right panel counts all 33 removed flags among 402 listening directions.',
         color=muted,size=10.6)
fig.savefig(here/'sides.png',dpi=140)
