"""Draw the two comparisons from the portable tables only."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from recount import summary

dirs, bouts, results = summary()
actual, control = ([0, results[0][j]*100, results[2][j]*100] for j in (0,1))
ink, muted, grid = '#132e41', '#466072', '#d9e2e7'
teal, clay = '#007873', '#ae4a19'
fig = plt.figure(figsize=(11.4,5.7), facecolor='white')
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':11, 'text.color':ink,
                     'axes.labelcolor':ink, 'xtick.color':muted, 'ytick.color':muted})
a = fig.add_axes([.086,.26,.371,.419])
b = fig.add_axes([.636,.26,.328,.419])
fig.text(.042,.915,f'Click intervals at {bouts[3]} matched bout starts',weight='bold',size=20)
fig.text(.043,.853,f'{dirs[2]} directions with a measurement in all three windows   ·   '
         '13 encounters at Blake Escarpment', color=muted,size=12)
for ax in (a,b):
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0,pad=7)
    ax.set_axisbelow(True)
fig.text(.043,.753,'Change from the first window',weight='bold',size=13.2)
fig.text(.537,.753,'Observed change less shifted change',weight='bold',size=13.2)
a.set(ylim=(-3.76,1.03), xlim=(-.19,2.29), yticks=[-3,-2,-1,0,1])
a.set_xticks([0,1,2],['A\nEarlier','B\nJust before','C\nAfter'])
a.grid(axis='y',color=grid,lw=.85)
a.axhline(0,color=muted,lw=.9)
a.plot(control, color=clay, marker='s', ms=7, lw=2.1, dashes=(4,2))
a.plot(actual, color=teal, marker='o', ms=8, lw=2.8)
for j,values in enumerate([actual,control]):
    for i in (1,2):
        a.text(i, values[i] + (.34 if i==2 or j==1 else -.49),
               f'{values[i]:+.2f}'.replace('-','−'),ha='center',
               va='center',weight='bold',color=[teal,clay][j])
a.legend([Line2D([],[],color=teal,lw=2.8,marker='o'),
          Line2D([],[],color=clay,lw=2,ls='--',marker='s')],
         ['At calls','Shifted times'],loc='lower left',ncol=2,frameon=False,
         bbox_to_anchor=(-.105,-.454),borderaxespad=0,handlelength=2.3)
b.set(xlim=(-5.6,8.6), ylim=(-.56,2.55), xticks=[-4,-2,0,2,4,6,8])
b.set_yticks([2,1,0],['A → B','B → C','A → C'])
b.grid(axis='x',color=grid,lw=.83)
b.axvline(0,color=muted,lw=1.1)
for i, r in enumerate(results):
    y = 2-i
    mid,lo,hi = [100*x for x in r[2:5]]
    col = teal if i==2 else ink
    b.hlines(y,lo,hi,color=col,lw=2.7)
    b.vlines([lo,hi], y-.077,y+.077,color=col,lw=1.8)
    b.scatter([mid],[y],c=col,s=88 if i==2 else 59,marker='D' if i==2 else 'o',zorder=4)
    b.text(mid, y+.217,f'{mid:+.2f}'.replace('-','−'),color=col,ha='center',weight='bold')
b.get_yticklabels()[-1].set_color(teal)
b.get_yticklabels()[-1].set_fontweight('bold')
fig.text(.553,.121,'Bars show 95% intervals. The A → C comparison spans zero.',size=10.2,color=muted)
fig.text(.043,.041,'Both panels use 100 × change in log interval. Positive values mean longer gaps between clicks.',size=10.9,color=muted)
fig.savefig(here/'windows.png',dpi=145)
