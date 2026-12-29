"""Descriptive cases chosen after scoring. Show exceptions to the average."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from sensitivity import fitted_counts, supported, test_data
from run import display

cases,v=test_data()
seen=set()
gains=[]
for c in sorted(cases,key=lambda c:(c.name,c.start,float(c.listener))):
    exp=fitted_counts(c.cue[None,:],c.controls.sum(0)[None,:],np.array([len(c.controls)]),v)[0]
    mse=np.mean((c.residuals@v.T)**2,axis=0)
    gains.append(mse[1:]-mse[0])
    for tag,ok in [('negative expected count',exp[0]<0),
                   ('no adjustment gives lower error',mse[0]>mse[3]),
                   ('all fixed rules give higher error',mse[0]<min(mse[1:]))]:
        if tag not in seen and ok:
            seen.add(tag)
            print(tag,c.name,c.start/100,c.listener,'controls',len(c.controls),'in ranges and state',supported(c))
            print('L E Y',*c.cue,'reference means',display(c.controls.mean(0)))
            print('expected counts',display(exp),'control MSE',display(mse))
gains=np.array(gains)
print('fitted weights vs last / earlier / neither, cases',len(cases))
print('less MSE',*(gains>0).sum(0),'equal',*(gains==0).sum(0),'more',*(gains<0).sum(0))
print('median saving',display(np.median(gains,axis=0)))
