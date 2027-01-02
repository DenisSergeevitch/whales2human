"""Diagnostic of energy and shape at expected and halfway pulse positions."""
from math import sqrt
import numpy as np
from gate import corr
from pulse import COPY


def contrast(raw,x,t,p):
    centres = [t+round(p*n/2) for n in (2,4,1,3,5)]
    if (t<36 or max(centres)+36>=len(x) or
            any(np.max(abs(raw[j-36:j+37]))>=.999 for j in [t]+centres)):
        return None
    h = x[t-30:t+31]
    scores = [float(corr(x[j-36:j+37],h).max()) for j in centres]
    rms = [sqrt(float(np.mean(x[j-30:j+31]**2))) for j in centres]
    delta = min(scores[:2])-max(scores[2:])
    peak = min(rms[:2])
    quiet = max(rms[2:])
    return dict(shape_margin=delta,energy_pass=peak>0 and peak>=2*quiet,
                distinct=delta>0 and peak>0 and peak>=2*quiet)


def diagnose(raw,signals,item):
    checks = []
    for v,x,t,d,p in zip(raw,signals,item['centres'],item['delays'],item['periods'],strict=True):
        checks.append(contrast(v,x,t,p))
        if item['state']==COPY:
            checks.append(contrast(v,x,t+d,p))
    if any(v is None for v in checks):
        return dict(distinct=False,energy_pass=False,shape_margin=None)
    return dict(distinct=all(v['distinct'] for v in checks),
                energy_pass=all(v['energy_pass'] for v in checks),
                shape_margin=round(min(v['shape_margin'] for v in checks),6))
