"""Write decisions on known synthetic injections and on recycled pulse shapes."""
from collections import Counter
import csv
import hashlib
from pathlib import Path
import sys
import numpy as np
from cases import draw,TYPES,CONFIG
from attribute import review,audio

ROOT=Path(__file__).parent
FILES=['sw140a_Coda_15.flac','sw140b_Coda_19.flac','sw140a_Coda_16.flac','sw140b_Coda_21.flac']


def shapes(folder):
    import soundfile as sf
    hashes={n:h for h,n in (s.split() for s in (ROOT.parent/'clock-step/audio.sha256').read_text().splitlines())}
    for clip,name in enumerate(FILES):
        path=folder/name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=hashes[name]:
            raise ValueError('Input hash failed for '+name)
        with sf.SoundFile(path) as src:
            assert src.samplerate==60000 and src.channels==1
            for second in range(1,13):
                src.seek(second*60000)
                x=src.read(60000)
                assert len(x)==60000
                centre=31+int(np.abs(np.diff(x)[30:-31]).argmax())
                h=x[centre-30:centre+31].copy()
                h-=h.mean()
                if not max(abs(h)):
                    raise ValueError('Flat source')
                yield clip*12+second-1,h*(.4/max(abs(h)))


def row(kind,i,shape=None,jitter=0):
    a,b,marks=draw(kind,i,shape)
    r=review(a,b,[marks[0]+jitter,marks[1]-jitter],CONFIG)
    assert r['caller'] is None
    d=r.get('measured_samples',[None]*3)
    return dict(kind=kind,draw=i,jitter=jitter,delay=r.get('delay_only'),
                geometry=r.get('geometry_only'),screened=r.get('site'),
                reason=r['reason'],inter=d[0],left=d[1],right=d[2],
                cross=round(r.get('match',0),5),
                previous=round(max(v for t,v in r.get('previous',[(0,0)])),5))


def write(rows,dest):
    with dest.open('x') as out:
        w=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(dest.name,len(rows))
    for k in dict.fromkeys(r['kind'] for r in rows):
        sub=[r for r in rows if r['kind']==k]
        print(k,len(sub),*(dict(Counter(r[col] or '-' for r in sub))
                           for col in ['delay','geometry','screened','reason']))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    out=Path(sys.argv[1])
    out.mkdir()
    write([row(k,i) for k in TYPES for i in range(24)],out/'synthetic.csv')
    write([row(k,i,jitter=j) for k in ('A','B') for i in range(24) for j in (-10,10)],
          out/'marks.csv')
    if len(sys.argv)>2:
        source=Path(sys.argv[2])
        write([row(k,i,h) for i,h in shapes(source) for k in ('B','inverted_B')],out/'shapes.csv')
        for pair in (FILES[:2],FILES[2:]):
            print(*pair,audio([source/n for n in pair],{}))
