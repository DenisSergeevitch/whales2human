"""Show both matched coda gaps. Requires the same files as replay.py."""
from argparse import ArgumentParser
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from link import angles, fit, gap, unit, Marks
from replay import duckdb, NEW, OLD, verify, roster, streams


def draw(tables, study):
    verify(tables, study)
    cases = [r for r in roster(study) if r[0]=='coda' and r[4] in (617,637)]
    if len(cases)!=2:
        raise ValueError('Expected both examples')
    with duckdb.connect(config={'threads':1}) as db:
        xs = streams(db,tables,NEW,{v[2] for v in cases})
        ys = streams(db,tables,OLD,{v[3] for v in cases})
    ink,grey,sea,rust = '#173246','#475e70','#006f67','#a74720'
    fig = plt.figure(figsize=(10.7,5.75), facecolor='white')
    fig.text(.033,.91,'The direction matters inside a four-second gap',color=ink,size=19,weight='bold')
    fig.text(.034,.847,'Each stroke marks a detected pulse in a fixed 3° sector. Times use the lag fitted before the coda.',
             color=grey,size=11.3)
    for j,(_,day,new,old,line,dt,a,z,caller,_) in enumerate(cases):
        x, yy = xs[new][0], ys[old][0]
        y = Marks(yy.time+dt,yy.unit)
        g,m,_,(h,d,_,_) = fit(x,y,a,caller)[0]
        s = gap(x,a,z,g,m)
        az,el = angles(h)
        t = x.block(a-15,z+17).cone(g)-s
        ax = fig.add_axes([.214, .545-j*.330,.747,.201])
        ax.set_axisbelow(True)
        ax.set(xlim=(-3.,6.), ylim=(-.56,2.56))
        ax.axvspan(0,4,color='#e6f3f0',zorder=-3)
        for v in [0,4]:
            ax.axvline(v,color=sea,lw=1,ls=(0,(2,2)),alpha=.75)
        lower = s+d
        tracks = [t]
        for direction in (h,unit(az+15,el)):
            # Reset thinning at the exact boundaries of the scored interval.
            chunks = [y.block(lower+lo,lower+hi).cone(direction)-lower
                      for lo,hi in [(-3.,0.),(0.,4.),(4.,6.)]]
            tracks.append([v for chunk in chunks for v in chunk])
        for k,(marks,color) in enumerate(zip(tracks,(ink,sea,rust))):
            ax.axhline(2-k,color='#cfdcdf',lw=.8)
            ax.vlines(marks,2-k-.26,2-k+.26,lw=2.5,color=color)
            ax.text(-.02,2-k,['705','384 matched','384 at +15°'][k],
                    ha='right',va='center',transform=ax.get_yaxis_transform(),size=11,color=color)
        for k,times in enumerate(tracks):
            count = sum(.12<=v<4 for v in times)
            if count != [[0,0,6],[0,1,6]][j][k]:
                raise ValueError((line,k,count))
            ax.text(1.02,2-k,str(count),ha='center',va='center',transform=ax.get_yaxis_transform(),
                    weight='bold',size=11.5,color=[ink,sea,rust][k])
        ax.text(-.237,1.18,f'Row {line}   ·   '+('31 October' if j==0 else '2 November')+' 2019',
                transform=ax.transAxes,ha='left',size=12.3,weight='bold',color=ink)
        ax.text(1.02,1.18,'In gap',transform=ax.transAxes,ha='center',color=grey,size=10.5)
        ax.text(2,2.97,'4 s',va='center',ha='center',color=sea,weight='bold',size=11)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.set_yticks([])
        ax.set_xticks(range(-3,7))
        ax.tick_params(axis='x', length=0, colors=grey, labelsize=10)
        if j==0:
            ax.set_xticklabels([])
    fig.text(.214,.103,'Seconds from the last 705 mark before the gap',size=11,color=ink)
    fig.text(.034,.036,'The count starts 0.12 s after the last mark. The other sector can contain another source or an echo.',
             size=10.5,color=grey)
    fig.savefig(here/'gaps.png',dpi=145)


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('tables',type=Path)
    p.add_argument('study',type=Path)
    a = p.parse_args()
    draw(a.tables,a.study)
