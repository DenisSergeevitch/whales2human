"""The four planned models, then two comparisons suggested after review."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

HERE=Path(__file__).resolve().parent
text=(HERE/'output.txt').read_text().split('\ncombined ')[1]


def numbers(label):
    line=text.split('\n'+label,1)[1].splitlines()[0]
    return np.array([float(x) for x in line.split() if x not in ('/','per','second')])


mse=numbers('control MSE ')
point=numbers('onset ratio (%) ')[:4]
lo,hi=numbers('change in % 95% lower / upper ').reshape(2,4)
extra=(HERE/'one_count.txt').read_text()
def values(key,number):
    return [float(x) for x in extra.split(key,1)[1].split()[:number]]


mse=np.r_[mse,values('pooled MSE ',4)[1:3]]
point=np.r_[point,values('onset % ',4)[1:3]]
for key in ['last alone','earlier alone']:
    left_end,right_end=values(key+', onset interval (%) ',2)
    lo=np.r_[lo,left_end]
    hi=np.r_[hi,right_end]
names=['Two fitted weights','Full recent excess','Full earlier excess','No adjustment',
       'Recent only, fitted*','Earlier only, fitted*']
color=['#006964','#45627b','#45627b','#45627b','#884e23','#884e23']
ink='#182e40'
fig=plt.figure(figsize=(11.8,6.85),facecolor='white')
fig.text(.034,.926,'A better baseline still leaves the change after a bout uncertain',
         fontsize=17.4,weight='bold',color=ink)
fig.text(.034,.87,'906 onset–direction pairs across 53 test weeks. Weights were fitted on a different season.',
         fontsize=12,color=ink)
left=fig.add_axes([.224,.237,.29,.532])
right=fig.add_axes([.60,.237,.366,.532])
fig.text(.224,.798,'Times away from bouts',color=ink,weight='bold',size=13)
fig.text(.60,.798,'After slow clicks begin',color=ink,weight='bold',size=13)
for ax in (left,right):
    ax.set_ylim(5.52,-.52)
    ax.spines[:].set_visible(False)
    ax.axhline(3.5,color='#b3c6ce',lw=.85)
    ax.tick_params(length=0,pad=8,colors=ink,labelsize=11)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dfe7eb',lw=.9)
left.set_yticks(range(6),names)
left.set_xlim(0,590)
left.set_xticks([0,150,300,450])
left.set_xlabel('Mean squared error (clicks²)',color=ink,labelpad=9,size=11)
right.set_yticks([])
right.set_xlim(-22.5,10.7)
right.set_xticks([-20,-10,0,10])
right.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{int(x)}%'.replace('-','−')))
right.axvline(0,c=ink,lw=1.25)
right.set_xlabel('Count relative to expected',color=ink,labelpad=9,size=11)
for i,c in enumerate(color):
    left.barh(i,mse[i],color=c,height=.42)
    left.text(mse[i]+9,i,f'{mse[i]:.1f}',color=c,ha='left',va='center',size=11,weight='bold')
    right.plot([lo[i],hi[i]],[i,i],lw=2.4,color=c,solid_capstyle='round')
    right.scatter(point[i],i,color=c,s=61,zorder=3)
    right.text(point[i],i-.205,f'{point[i]:+.1f}%'.replace('-','−'),color=c,ha='center',
               va='bottom',size=10.5,weight='bold')
fig.text(.034,.088,'* The last two models were added after review. Each estimates just one weight using 2023 controls.',
         color=ink,size=10.7)
fig.text(.034,.046,'Lines show the middle 95% of 9,999 week resamples. All six intervals include zero.',
         color=ink,size=11)
fig.savefig(HERE/'counts.png',dpi=134)
