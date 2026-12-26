"""Audit support for timing-matched, different-click retrieval on paired May tags."""
from collections import Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import sys
import soundfile as sf
import xlrd

here = Path(__file__).parent
manifest = dict(reversed(s.split()) for s in (here/'third-pulse-views.sha256').read_text().splitlines())
root = Path(sys.argv[1])


def load(stem):
    paths = []
    for ext in ('.xls','.flac'):
        key = 'S04/sw140'+stem+ext
        path = root/key
        assert sha256(path.read_bytes()).hexdigest()==manifest[key]
        paths.append(path)
    sheet = xlrd.open_workbook(str(paths[0])).sheet_by_index(0)
    pcm,rate = sf.read(paths[1],dtype='int16')
    assert rate==60000 and pcm.ndim==1
    rows,flags,valid = {},{},{}
    for j in range(1,sheet.nrows):
        v = sheet.row_values(j)
        flags[j+1] = int(v[1])
        marks = [D(str(t)) for t in v[4:] if t!='']
        assert len(marks)==int(v[0]) and all(x<y for x,y in zip(marks,marks[1:]))
        rows[j+1] = marks
    allmarks = [t for row in rows.values() for t in row]
    for t in allmarks:
        pos = round(t*rate)
        x = pcm[pos-60:pos+60]
        valid[t] = (sum(abs(t-s)<=D('.018') for s in allmarks)==1 and
                    len(x)==120 and min(x)>-32768 and max(x)<32767)
    return rows,flags,valid


def match(a,b,offset):
    out = {}
    for i,x in a.items():
        for j,y in b.items():
            if len(x)<4 or len(x)!=len(y):
                continue
            lags = [u-v for u,v in zip(x,y)]
            if abs(lags[0]-offset)<=D('.010') and max(abs(r-s) for r,s in zip(lags,lags[1:]))<=D('.002'):
                out[i,j] = max(lags)-min(lags)
    return out


def write(key,rows):
    with (here/f'id-bandnull-may-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


summary,events = [],[]
for u,v,offset in [(15,19,D('-1.19')),(16,21,D('18.275'))]:
    a,fa,va = load(f'a_Coda_{u}')
    b,fb,vb = load(f'b_Coda_{v}')
    links = match(a,b,offset)
    assert all(len({p[idx] for p in links})==len(links) for idx in (0,1))
    shifts = [len(match(a,b,offset+s)) for s in [-1,1]]
    for strict in (0,1):
        pool = [(i,j) for (i,j),span in links.items() if not strict or span<=D('.001')]
        c = Counter()
        ratios = set()
        for i,j in pool:
            c['focal'+str(fa[i]+fb[j])]+=1
            for tag,x,y,others,ok1,ok2,axis in [('a',a[i],b[j],b,va,vb,1),('b',b[j],a[i],a,vb,va,0)]:
                ref = (i,j)[axis]
                for r,z in others.items():
                    if r==ref or len(z)!=len(y):
                        continue
                    c['equal']+=1
                    durations = [row[-1]-row[0] for row in (y,z)]
                    if max(durations)>D('1.10')*min(durations):
                        continue
                    c['duration']+=1
                    ratios.add((i,j))
                    for h,t in enumerate(y):
                        for k,target in enumerate(y):
                            if k==h:
                                continue
                            c['opportunities']+=1
                            for l,rival in enumerate(z):
                                if abs(abs(target-t)-abs(rival-t))>D('.010'):
                                    continue
                                ok = all([ok1[x[h]],ok2[t],ok2[target],ok2[rival]])
                                linked = any(s[axis]==r for s in pool)
                                c['any']+=1
                                c['same']+=int(k==l)
                                c['usable_any']+=int(ok)
                                c['usable']+=int(ok and k==l)
                                c['linked']+=int(ok and k==l and linked)
                                events.append(dict(block=u,strict=strict,a=i,b=j,query_tag=tag,rival=r,
                                                   query=h+1,target=k+1,alternative=l+1,usable=int(ok),
                                                   linked=int(linked)))
        summary.append(dict(block=u,strict=strict,links=len(pool),clicks=sum(len(a[i]) for i,j in pool),
                            shifted_minus=shifts[0],shifted_plus=shifts[1],with_rivals=len(ratios),
                            **{k:c[k] for k in ('focal0','focal1','focal2','equal','duration',
                                                'opportunities','any','same','usable_any','usable','linked')}))
write('summary',summary)
if events:
    write('events',events)
