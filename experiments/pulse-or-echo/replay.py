"""Score reference windows and unmarked files separately. No public field timestamps."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
import soundfile as sf
from gate import FS,links,compare,diff
from pulse import classify,period,curve,CONT,COPY,NONE
from trials import ARMS,T,make

HERE = Path(__file__).resolve().parent
FIELD = [(15,19,-1190),(16,21,18277)]


def write(path,rows):
    with path.open('x') as out:
        keys = list(dict.fromkeys(k for r in rows for k in r))
        w = csv.DictWriter(out,keys,lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read(folder,letter,i):
    manifest = HERE.parent/'clock-step/audio.sha256'
    hashes = {f:h for h,f in (s.split() for s in manifest.read_text().splitlines())}
    path = folder/f'sw140{letter}_Coda_{i}.flac'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=hashes[path.name]:
        raise ValueError(path.name)
    raw,fs = sf.read(path)
    assert fs==FS and raw.ndim==1
    return raw


def trial(i,arm,group='synthetic',bg=None):
    raw,expected,p = make(i,arm)
    if bg is not None:
        raw = raw+bg
    signals,selected,_ = links(raw,0)
    refined = [d+compare(x,t,x,t+d)[0] for x,t,d in zip(signals,T,expected)]
    verdict = classify(raw,signals,T,refined)
    eligible = all(verdict[k]['reason'] not in ('coverage','clipped','weak_match') for k in ('a','b'))
    recovered = []
    off_target = extra = 0
    for t,d in selected:
        out = classify(raw,signals,t,d)
        if max(abs(u-v) for u,v in zip(t,T))<=30 and max(abs(u-v) for u,v in zip(d,expected))<=8:
            recovered.append(out['state'])
        else:
            off_target += 1
            extra += int(out['state']==COPY)
    assert len(recovered)<=1
    return dict(group=group,arm=arm,seed=i,period=p,eligible=int(eligible),
                integer_pass=int(eligible and not verdict['integer_veto']),
                period_a=verdict['a']['period'],period_b=verdict['b']['period'],
                reason_a=verdict['a']['reason'],reason_b=verdict['b']['reason'],
                clipped=int(any(verdict[k]['reason']=='clipped' for k in ('a','b'))),
                window=verdict['state'],blind=recovered[0] if recovered else 'miss',
                other_links=off_target,extra_restarts=extra)


def field(folder,dest,rows):
    counts,decisions,short = [],[],[]
    for a,b,ms in FIELD:
        x,y = read(folder,'a',a),read(folder,'b',b)
        raw = [x,y]
        for shift in (0,1000):
            signals,candidates,summary = links(raw,60*(ms+shift))
            counts.append(dict(a=a,b=b,offset_ms=ms+shift,**summary))
            for idx,(t,d) in enumerate(candidates,1):
                verdict = classify(raw,signals,t,d)
                r = dict(a=a,b=b,shift_ms=shift,ordinal=idx,delay_a=d[0],delay_b=d[1],
                         state=verdict['state'],integer_veto=int(verdict['integer_veto']))
                for tag in ('a','b'):
                    for key in ('period','match','reason','index','multiple','preceding','tail'):
                        val = verdict[tag].get(key)
                        if isinstance(val,list):
                            val = ''.join(str(int(v)) for v in val)
                        r[tag+'_'+key] = val
                decisions.append(r)
        if a==16:
            z = diff(x)
            for order,sec in enumerate((111.483,111.613,111.753),1):
                m = round(sec*FS)
                t = m-120+int(abs(z[m-120:m+121]).argmax())
                clipped = bool(max(abs(x[t-30:t+31]))>=.999)
                scores = curve(x,z,t,960)
                short.append(dict(ordinal=order,clipped=int(clipped),
                                  period=None if clipped else period(scores),
                                  score195=round(float(scores[195]),5),
                                  score390=round(float(scores[390]),5)))
        for i in range(24):
            start = (25+3*i)*FS
            j = start-60*ms
            bg = np.array([x[start:start+24000],y[j:j+24000]])
            rows.extend(trial(i,arm,f'A{a}',bg) for arm in ('internal','echo','off_grid'))
    assert [r['isolated'] for r in counts]==[4,1,1,0]
    for name,data in [('counts',counts),('field',decisions),('short',short)]:
        write(dest/(name+'.csv'),data)


def main(folder,dest):
    dest.mkdir()
    rows = []
    for i in range(48):
        assert np.array_equal(make(i,'repeat')[0],make(i,'echo')[0])
        rows.extend(trial(i,arm) for arm in ARMS)
    field(folder,dest,rows)
    write(dest/'trials.csv',rows)
    print('group arm N clipped eligible integer_pass / window C R U / blind C R U missed / other_links extra_restarts')
    for group in ('synthetic','A15','A16'):
        for arm in ARMS:
            sub = [r for r in rows if r['arm']==arm and r['group']==group]
            if not sub:
                continue
            def total(key):
                return sum(r[key] for r in sub)
            def stats(key):
                c = Counter(r[key] for r in sub)
                return [c[v] for v in (CONT,COPY,NONE)]
            print(group,arm,len(sub),total('clipped'),total('eligible'),total('integer_pass'),
                  *stats('window'),*stats('blind'),sum(r['blind']=='miss' for r in sub),
                  total('other_links'),total('extra_restarts'))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main(*map(Path,sys.argv[1:]))
