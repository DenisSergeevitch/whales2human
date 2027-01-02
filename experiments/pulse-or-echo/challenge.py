"""Measure full-file recovery and count ambiguous controls separately."""
from collections import Counter
import math
from pathlib import Path
import sys
import numpy as np
from gate import FS
from packets import scan,CONT,COPY
from replay import write,read,FIELD
from trials import ARMS,make,T


def score(raw,expected,group,arm,i,swap=False):
    found = scan(raw,0)['links']
    if swap:
        flipped = scan(raw[::-1],0)['links']
        assert found==[dict(state=r['state'],contrast=r['contrast'],**{k:r[k][::-1] for k in ('centres','delays','periods')}) for r in flipped]
    intended = []
    extra = []
    for r in found:
        if (max(abs(u-v) for u,v in zip(r['centres'],T))<=30 and
                max(abs(u-v) for u,v in zip(r['delays'],expected))<=8):
            intended.append(r['state'])
        else:
            extra.append(r['state'])
    assert len(intended)<=1
    return dict(group=group,arm=arm,seed=i,state=intended[0] if intended else 'miss',
                other_C=extra.count(CONT),other_R=extra.count(COPY))


def harder(i,arm):
    raw,d,p = make(i+48,arm)
    if arm=='off_grid':
        # Move the planted tail. Leave the background noise in place.
        rng = np.random.default_rng(10620+i+48)
        h = rng.normal(size=61)*np.hanning(61)
        h = .35*h/abs(h).max()
        for j in range(3):
            m = T[1]+d[1]+j*p
            shape = -.30*.78**j*h
            raw[1,m-30:m+31] -= shape
            raw[1,m+41-30:m+41+31] += shape
        d[1] += 41
    raw[1] *= .7
    raw += np.random.default_rng(20000+i).normal(0,.003,raw.shape)
    return raw,d


def indistinguishable(i):
    raw,d,p = make(i,'missing')
    k = d[0]//p
    gen = np.random.default_rng(10620+i)
    h = gen.normal(size=61)*np.hanning(61)
    h = .35*h/abs(h).max()
    alternate = gen.normal(0,.0015,raw.shape)
    for t,x in zip(T,alternate):
        for j in range(k-2):
            x[t+j*p-30:t+j*p+31] += .78**j*h
        # A separate three-pulse packet. Add exponents before evaluating
        # the gain to avoid floating-point regrouping differences.
        m = t+k*p
        for j in range(3):
            x[m+j*p-30:m+j*p+31] += .78**(k+j)*h
    assert np.array_equal(raw,alternate)


def main(folder,dest):
    rows = []
    for i in range(48):
        indistinguishable(i)
        for arm in ARMS:
            raw,d,_ = make(i,arm)
            rows.append(score(raw,d,'synthetic',arm,i))
        for arm in ('internal','off_grid'):
            raw,d = harder(i,arm)
            rows.append(score(raw,d,'challenge',arm,i,True))
            raw[1] = harder(i+1,arm)[0][1]
            rows.append(score(raw,d,'foil',arm,i,True))
    fields = []
    for a,b,ms in FIELD:
        x,y = read(folder,'a',a),read(folder,'b',b)
        for shift in (0,1000):
            report = scan([x,y],(ms+shift)*60)
            found = report.pop('links')
            counts = Counter(r['state'] for r in found)
            fields.append(dict(a=a,b=b,offset_ms=ms+shift,**report,
                               continuations=counts[CONT],restarts=counts[COPY]))
        for i in range(24):
            t = (25+3*i)*FS
            u = t-60*ms
            bg = np.array([x[t:t+24000],y[u:u+24000]])
            for arm in ('internal','echo','off_grid'):
                raw,d,_ = make(i,arm)
                rows.append(score(raw+bg,d,f'A{a}',arm,i))
    write(dest/'packet_trials.csv',rows)
    write(dest/'packet_field.csv',fields)
    print('group arm N C R miss other_C other_R')
    for group in ('synthetic','challenge','foil','A15','A16'):
        for arm in ARMS:
            sub = [r for r in rows if r['arm']==arm and r['group']==group]
            if sub:
                c = Counter(r['state'] for r in sub)
                print(group,arm,len(sub),c[CONT],c[COPY],c['miss'],
                      sum(r['other_C'] for r in sub),sum(r['other_R'] for r in sub))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main(*map(Path,sys.argv[1:]))
