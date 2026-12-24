"""Independent rolling reconstruction for T-1440. Compare sorted case and score lines."""
from collections import Counter, defaultdict
from csv import reader
from fractions import Fraction
from pathlib import Path
import sys
import xlrd


def tick(s):
    return int(round(1e9*float(s)))


def parse(panel, path):
    if panel == 'May':
        names = sorted(Path(s.split()[1]).name for s in open('experiments/inputs.sha256')
                       if ' S04/' in s and s.rstrip().endswith('.xls'))
        assert len(names) == 27
        for f in names:
            sh = xlrd.open_workbook(str(path/f)).sheets()[0]
            for j,line in enumerate(sh.get_rows(),1):
                if j==1:
                    continue
                digits = [tick(c.value) for c in line[4:] if c.value!='']
                if len(digits)>1:
                    yield (Path(f).stem,j,digits[0],str(line[1].value),
                           tuple(b-a for a,b in zip(digits,digits[1:])))
    else:
        with path.open(encoding='utf-8-sig') as fd:
            table = reader(fd)
            hdr = next(table)
            for j,row in enumerate(table,2):
                def field(key):
                    return row[hdr.index(key)]
                if panel=='April' and field('Tag')!='sw103a':
                    continue
                if panel=='Lanes':
                    gaps = []
                    for k in range(1,40):
                        z = field('ICI'+str(k))
                        if z=='' or float(z)<=0:
                            break
                        gaps.append(tick(z))
                    yield field('Recording'),j,tick(field('TfS')),field('SegmentWhale'),tuple(gaps)
                else:
                    g = tuple(tick(field('ICI'+str(k))) for k in range(1,int(field('nClicks'))))
                    yield field('REC'),j,tick(field('TsTo')),field('Whale'),g


def direction(v):
    if abs(v)<=2000000:
        return 0
    return 1 if v>0 else -1


def centre(hist):
    v = sorted(hist)
    return Fraction(v[len(v)//2]+v[(len(v)-1)//2],2)


def tally(label,rows):
    marks = defaultdict(list)
    for d,x,m,l,y in rows:
        marks[d].append(tuple(1 if p*y==0 else 2*int(p==y) for p in (x,m,l)))
    out = []
    if marks:
        for c in range(3):
            out.append(sum(Fraction(sum(r[c] for r in v),2*len(v)) for v in marks.values())/len(marks))
        out.append(out[0]-out[2])
    print('score',panel,label,len(marks),len(rows),*[format(float(v),'.8f') for v in out])


def scan(calls):
    groups = defaultdict(list)
    disputed = set()
    by_tag = defaultdict(list)
    for r in calls:
        groups[r[0]].append(r)
        by_tag[r[0][:6]].append(r)
    if panel in ('May','S01'):
        for tag,track in by_tag.items():
            for t,v in by_tag.items():
                if t>=tag or t[:-1]!=tag[:-1]:
                    continue
                for a in track:
                    for b in v:
                        if len(a[4])==len(b[4]) and not any(direction(i-j) for i,j in zip(a[4],b[4])):
                            disputed.update([a,b])
    folds = [[] for _ in range(6)]
    short = []
    for f,track in groups.items():
        sequence = sorted(track,key=lambda r:r[2])
        day = f[:5] if panel in ('S01','May') else panel
        base = 0
        history = defaultdict(list)
        for k,r in enumerate(sequence):
            if r in disputed:
                history.clear()
                base = k+1
                continue
            _,row,u,A,g = r
            if not A or not g or any(i<=0 for i in g):
                continue
            def previous(role):
                return [length for end,length in history[role,len(g)] if end<=u]
            left = previous(A)
            history[A,len(g)].append((u+sum(g),sum(g)))
            future = []
            for z in sequence[k+1:k+6]:
                if z in disputed:
                    break
                future.append(z)
            if not left or not future:
                continue
            _,_,v,B,h = future[0]
            if B==A or not B or len(g)!=len(h) or min(h)<=0:
                continue
            right = previous(B)
            x = direction(sum(g)-sum(h))
            if not x or not right or (len(future)>1 and future[1][2]<=max(u+sum(g),v+sum(h))):
                continue
            m = direction(centre(left)-centre(right))
            l = direction(left[-1]-right[-1])
            answers = {z[3]:z[4] for z in reversed(future[1:])}
            y = change = None
            if all(answers.get(a) and min(answers[a])>0 for a in (A,B)):
                y = direction(sum(answers[A])-sum(answers[B]))
                change = int({len(answers[A]),len(answers[B])}!={len(g)})
            offset = (k-base)%6
            if len(future)==5:
                print('case',panel,offset,day,f,row,x,m,l,y,change)
            if y is not None:
                item = (day,x,m,l,y)
                short.append(item)
                if len(future)==5:
                    folds[offset].append(item)
    for i,fold in enumerate(folds):
        tally(i,fold)
    tally('pool',sum(folds,[]))
    tally('tails',short)


for panel,src in zip(('S01','May','April','Lanes'),sys.argv[1:]):
    scan(list(parse(panel,Path(src))))
