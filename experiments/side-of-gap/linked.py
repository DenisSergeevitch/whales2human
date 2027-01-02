"""One-to-one cross-recorder matches selected without the later 705 angles."""
from argparse import ArgumentParser
import csv
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion import C3,C10,heading,readers

COUNTS = 'trials unmatched ambiguous core outside ahead behind neutral left right'.split()


def pair(target,witness):
    """First item is a status. Only a mutually unique time can return an index."""
    near = np.abs(witness[:,None]-target)<=.015
    degree = near.sum(axis=0)
    for indices in near:
        loc = np.flatnonzero(indices)
        if not len(loc):
            yield 'unmatched',None
        elif len(loc)>1 or degree[loc[0]]>1:
            yield 'ambiguous',None
        else:
            yield 'paired',loc[0]


def compare(segment,times,g,basis):
    counts = dict.fromkeys(COUNTS,0)
    counts['trials'] = len(times)
    for status,j in pair(segment.time,times):
        if status!='paired':
            counts[status]+=1
            continue
        # Read a later angle only after the timing decision.
        u = segment.unit[j]
        dot = u@g
        if dot>C3:
            counts['core']+=1
        elif dot<=C10:
            counts['outside']+=1
        else:
            f,l = u@basis
            counts['ahead' if f>0 else 'behind' if f<0 else 'neutral']+=1
            if l:
                counts['left' if l>0 else 'right']+=1
    return list(counts.values())


def times(link,y,start,h,d,angle=0.,offset=0.):
    if angle:
        az,el = link.angles(h)
        h = link.unit(az+angle,el)
    t = y.block(start+d,start+d+15).cone(h)-d
    return link.rotate(t,start,offset)


def generate(args):
    import duckdb
    link,_,r = readers(args.reader)
    r.verify(args.tables,args.parent)
    cases = [s for s in r.roster(args.parent) if s[0]=='minute']
    source = {(x['echoes'],x['file705'],x['file384'],int(x['index']),int(x['slot'])):x
              for x in r.read(args.reader/'links.csv') if x['panel']=='minute'}
    known = {(x['file705'],x['file384']) for x in r.read(args.reader/'cases.csv')}
    if len(known)!=35 or len(cases)!=522:
        raise ValueError('Coverage changed')
    with duckdb.connect(config={'threads':1,'memory_limit':'500MB'}) as db:
        xs = r.streams(db,args.tables,r.NEW,{v[2] for v in cases})
        ys = r.streams(db,args.tables,r.OLD,{v[3] for v in cases})
    rows=[]
    for _,day,new,old,minute,dt,a,z,_,_ in cases:
        for mode in (0,1):
            x = xs[new][mode]
            other = ys[old][mode]
            y = link.Marks(other.time+dt,other.unit)
            prior = x.block(a-15,a)
            candidates = link.fit(x,y,a,None)
            if not candidates:
                orig = source.pop((str(mode),new,old,minute,0))
                if orig['state']!='none':
                    raise ValueError('Unexpected empty window')
            accepted=[]
            for slot,(g,m,state,match) in enumerate(candidates,1):
                orig = source.pop((str(mode),new,old,minute,slot))
                if state!=orig['state'] or [f'{v:.1f}' for v in link.angles(g)]!=[orig['az705'],orig['el705']]:
                    raise ValueError('Unexpected pre-cut direction')
                if not match:
                    continue
                h,d,n,rival=match
                if (abs(d-float(orig['lag']))>5.01e-9 or n!=int(orig['fit']) or rival!=int(orig['rival'])
                        or [f'{v:.4f}' for v in link.angles(h)]!=[orig['az384'],orig['el384']]):
                    raise ValueError('Unexpected pre-cut link')
                basis = heading(prior.time,prior.unit,g)
                accepted.append((slot,g,basis,h,d))
            start = z+1
            unknown = x.block(start,start+15)
            for slot,g,basis,h,d in accepted:
                pre = [mode, day, new, old, minute, slot, int((new,old) in known), int(not basis.any())]
                for name,angle,offset in [('original',0.,0.),('later',0.,4.37),('earlier',0.,-4.37),
                                         ('plus',15.,0.),('minus',-15.,0.)]:
                    query=times(link,y,start,h,d,angle,offset)
                    rows.append(pre+[name,*compare(unknown,query,g,basis)])
                for other_slot,_,_,alt,delay in accepted:
                    if other_slot!=slot:
                        query=times(link,y,start,alt,delay)
                        rows.append(pre+['swap'+str(other_slot),*compare(unknown,query,g,basis)])
    if source:
        raise ValueError('Not all original links were checked')
    if [sum(row[0]==mode and row[8]=='original' for row in rows) for mode in (0,1)]!=[223,166]:
        raise ValueError('Unexpected panel size')
    with args.output.open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('echoes date file705 file384 minute slot waveforms zero kind'.split()+COUNTS)
        out.writerows(rows)
    print('Verified pre-cut sets on 522 minutes with and without labelled echoes')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for s in ('reader','tables','parent','output'):
        p.add_argument(s,type=Path)
    generate(p.parse_args())
