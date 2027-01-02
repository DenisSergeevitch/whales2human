"""Recount links on common file support, control shifts and reversed channels."""
from pathlib import Path
from collections import Counter
import sys
import numpy as np
from gate import links,FS
from packets import packets,join,scan,CONT,COPY
from replay import FIELD,read,write
from trials import make,T


def aliases():
    for i in range(48):
        expected,ds,p = make(i,'internal')
        gen = np.random.default_rng(10620+i)
        shape = gen.normal(size=61)*np.hanning(61)
        h = .35*shape/abs(shape).max()
        raw = gen.normal(0,.0015,expected.shape)
        for t,x,d in zip(T,raw,ds):
            x[t-30:t+31] += h
            for index,lag in enumerate(range(p,d+1,p),1):
                x[t+lag-30:t+lag+31] += (.78**index)*h
        assert np.array_equal(expected,raw)
        found = scan(raw,0)['links']
        assert len(found)==1 and found[0]['state']==CONT
    print('48/48 identical periodic copies read as continuation')


def run(folder,dest):
    aliases()
    shifts,details = [],[]
    for a,b,ms in FIELD:
        raw = [read(folder,'a',a),read(folder,'b',b)]
        offset = ms*60
        (x,y),initial,_ = links(raw,offset)
        aa,bb = packets(raw[0],x),packets(raw[1],y)
        full = join(x,y,aa,bb,offset)['links']
        reverse = join(y,x,bb,aa,-offset)['links']
        def identity(r,step):
            return (r['state'],*(tuple(r[k][::step]) for k in ('centres','delays','periods')))
        match_swap = {identity(r,-1) for r in reverse}
        for idx,r in enumerate(full,1):
            t,u = r['centres']
            d,e = r['delays']
            shared = sum(abs(t-i)<=30 and abs(u-j)<=30 and abs(d-p)<=8 and abs(e-q)<=8
                         for (i,j),(p,q) in initial)
            loose = sum(abs(t-i)<=180 and abs(u-j)<=180 for (i,j),_ in initial)
            details.append(dict(a=a,b=b,ordinal=idx,result=r['state'],period_a=r['periods'][0],
                                period_b=r['periods'][1],delay_a=d,delay_b=e,shared=shared,
                                loose=loose,swap=int(identity(r,1) in match_swap)))
        margin = 10*FS+1200+8
        common = [z for z in aa if margin<=z[0]-offset<len(y)-margin-12000]
        for j in range(-40,41):
            delta = j*FS//4
            report = join(x,y,common,bb,offset+delta)
            counts = Counter(r['state'] for r in report['links'])
            shifts.append(dict(a=a,b=b,shift_ms=j*250,eligible=len(common),
                               continuations=counts[CONT],restarts=counts[COPY]))
        sub = [r for r in shifts if r['a']==a]
        print('A',a,'nominal and reversed',len(full),len(reverse),'identical',
              sum(r['swap'] for r in details if r['a']==a))
        for key in ('continuations','restarts'):
            zero = next(r[key] for r in sub if r['shift_ms']==0)
            controls = [r[key] for r in sub if r['shift_ms']!=0]
            print(key,'nominal',zero,'control histogram',dict(Counter(controls)),
                  'at least nominal',sum(k>=zero for k in controls))
    write(dest/'details.csv',details)
    write(dest/'shifts.csv',shifts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    run(*map(Path,sys.argv[1:]))
