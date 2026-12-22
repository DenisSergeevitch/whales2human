"""Recount of the skipped-coda analysis. Coordinates are within a single tag/recording."""
import datetime, hashlib, csv, sys
from pathlib import Path
from decimal import Decimal
from collections import defaultdict, Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
import xlrd

LIMIT = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                 [26830,35600,34260,32485,30655,32175,23390,33470,31620]))
TAG_DATA = 'dswp-2014-2016-retagged-maor-2025.csv'
TAG_SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
ROOT = Path(__file__).parent

@dataclass
class Entry:
    src: str
    day: str
    tag: str
    rec: str
    uid: int
    voice: int
    arrival: int
    marks: tuple
    valid: bool
    hz: int
    collision: bool=False
    disputed: bool=False
    @property
    def absolute(self):
        return F(self.arrival,self.hz)
    @property
    def clean(self):
        return self.valid and not self.collision and not self.disputed
    @property
    def block(self):
        return (self.tag,self.rec)
    @property
    def where(self):
        return (self.tag,self.rec,self.uid)
    @property
    def gaps(self):
        return tuple(v-u for u,v in zip(self.marks,self.marks[1:]))

def data(d,m):
    f = d/TAG_DATA
    assert hashlib.sha256(f.read_bytes()).hexdigest()==TAG_SHA
    ns=10**9
    def tick(v):
        return int((Decimal(v)*ns).to_integral_value())
    with f.open(encoding='utf-8-sig') as file:
        for x in csv.DictReader(file):
            day=datetime.datetime.strptime(x['Date'][-4:]+x['Tag'][2:5],'%Y%j').date().isoformat()
            tag=x['Tag'][2:]
            assert datetime.date.fromisoformat(day).strftime('%j')==tag[:3]
            voice=int(x['Whale'])
            n=int(x['nClicks'])
            t=[tick(x['TsTo'])]
            for j in range(1,min(n,41)):
                t.append(t[-1]+tick(x['ICI'+str(j)]))
            valid=(x['Focal']==('1.0' if voice==1 else '0.0'))
            yield Entry('S19A', day, tag,x['REC'],int(x['codaNUM2018']),voice,t[0],tuple(t),valid,ns)
    for line in (ROOT/'may.sha256').read_text().splitlines():
        sha,name=line.split()
        f=m/name
        assert hashlib.sha256(f.read_bytes()).hexdigest()==sha
        day='2018-05-20' if name[2:5]=='140' else '2018-05-23'
        tab=xlrd.open_workbook(str(f)).sheet_by_index(0)
        for i in range(1,tab.nrows):
            k,v,_,_,*marks=tab.row_values(i)
            ticks=tuple(round(y*60000) for y in marks if y!='')
            assert len(ticks)==k
            r=1 if v==1 else 2 if v==0 else None
            yield Entry('S04',day,name[2:6],f.stem,i+1,r,ticks[0],ticks,r is not None,60000)

def prepare(events):
    by_channel=defaultdict(list)
    by_length=defaultdict(list)
    recs=defaultdict(list)
    taglist=defaultdict(set)
    for c in events:
        taglist[c.day].add(c.tag)
        channel=c.tag if c.src=='S19A' else c.rec
        by_channel[channel].append(c)
        if c.valid and c.voice==1 and 4<=len(c.marks)<=41:
            by_length[c.day,len(c.marks)].append(c)
    for voices in by_length.values():
        for u,v in combinations(voices,2):
            if u.tag!=v.tag and all(abs(x-y)*500<=u.hz for x,y in zip(u.gaps,v.gaps)):
                u.disputed=v.disputed=True
    for channel,batch in by_channel.items():
        marks=sorted(t for c in batch for t in c.marks)
        # Match all onsets against monotonically advancing click lists.
        low=high=0
        for c in sorted(batch,key=lambda z:(z.arrival,z.uid)):
            radius=c.hz//500
            while marks[low]<c.arrival-radius:
                low+=1
            while high<len(marks) and marks[high]<=c.arrival+radius:
                high+=1
            c.collision=(high-low)!=1
            c.valid=(c.valid and 2<=len(c.marks)<=41 and min(c.gaps)>0 and
                     c.arrival<(LIMIT.get(c.tag,10**8)-30)*c.hz)
            if c.voice is not None and (c.src=='S04' or c.tag==min(taglist[c.day])):
                recs[c.block].append(c)
    return recs

def slot(value):
    if value<F(4,5): return 'early'
    if value<=F(6,5): return 'on'
    if value<F(33,20): return 'late'
    if value<=F(47,20): return 'skip'
    return 'long'

def period(hist):
    x,y,z=[c.absolute for c in hist]
    p=(z-x)/2
    return p if 1<=z-y<=8 and 1<=y-x<=8 and 4*abs(z-2*y+x)<=p else None

def assess(seq,j):
    b=seq[j]
    before=[x for x in seq[:j] if x.arrival<b.arrival]
    if b.voice==1:
        others=[x.voice for x in before if x.voice!=1]
        if not others: return 'history',{}
        arole=others[-1]
    else: arole=1
    aa=[x for x in before if x.voice==arole][-3:]
    bb=[x for x in before if x.voice==b.voice][-2:]+[b]
    if len(aa)!=3 or len(bb)!=3: return 'history',{}
    pa,pb=period(aa),period(bb)
    if not pa or not pb: return 'pace',{}
    a=aa[-1]
    waitA=a.absolute+pa-b.absolute
    if not F(1,4)<=waitA<=pb-F(1,4): return 'order',{}
    ac=next((x for x in seq[j+1:] if x.voice==arole),None)
    bc=next((x for x in seq[j+1:] if x.voice==b.voice),None)
    history=aa+bb
    strictly=[z.uid for z in seq[j-5:j+1]]==[z.uid for pair in zip(aa,bb) for z in pair]
    props={'a_role':arole,'b_role':b.voice,'a0':aa[0].uid,'a1':aa[1].uid,'a2':a.uid,
           'b0':bb[0].uid,'b1':bb[1].uid,'a3':ac.uid if ac else None,'b3':bc.uid if bc else None,
           'alternating':int(strictly),'pa':pa,'pb':pb,'predicted_lag':pb-waitA,
           'a_expected':a.absolute+pa,'b_expected':b.absolute+pb}
    for stage,group in [('past',history),('future',[q for q in (ac,bc) if q])]:
        props[stage+'_bad']=int(any(not z.valid for z in group))
        props[stage+'_disputed']=int(any(z.disputed for z in group))
        props[stage+'_collision']=int(any(z.collision for z in group))
    if ac:
        ar=(ac.absolute-a.absolute)/pa
        props.update(A=slot(ar),a_ratio=ar,a_after_due=int(ac.absolute>b.absolute+pb))
    if bc:
        br=(bc.absolute-b.absolute)/pb
        props.update(B=slot(br),b_ratio=br,b_error=pb*(br-1))
    if ac and bc:
        post=seq[j+1:]
        third=any(z.voice not in {arole,b.voice} and z.arrival<=max(ac.arrival,bc.arrival)
                  for z in post)
        props.update(third=int(third),B_first=int(bc.arrival<ac.arrival),
                     B_after_slot=int(bc.absolute>a.absolute+pa*F(6,5)),
                     B_after_due=int(bc.absolute>a.absolute+pa))
    if not all(x.clean for x in history): return 'bad history',props
    if not ac or not bc: return 'missing endpoint',props
    if not (ac.clean and bc.clean): return 'bad endpoint',props
    if props['A']=='skip':
        left=a.absolute+pa*F(4,5)
        right=a.absolute+pa*F(6,5)
        props.update(slot_start=left,slot_end=right,forecast=b.absolute,
            anchor_last_click=F(b.marks[-1],b.hz),a_next=ac.absolute,b_next=bc.absolute,
            slot_after_anchor=int(left>b.absolute),
            full_slot_after_train=int(left>F(b.marks[-1],b.hz)),
            any_marks_in_slot=sum(left<=F(t,b.hz)<=right for e in seq for t in e.marks),
            b_count_before_a=sum(e.voice==b.voice and e.arrival<ac.arrival for e in post),
            a_count_before_b=sum(e.voice==a.voice and e.arrival<bc.arrival for e in post))
    return 'scored',props

def save(path,rows):
    with path.open('w') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
                              lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(float(v),10) if isinstance(v,F) else v for k,v in row.items()})

def run(d,m,out):
    out.mkdir(exist_ok=True,parents=True)
    records=list(data(d,m))
    by=prepare(records)
    scores=[]
    print('Input rows, including unselected tags and unassigned May rows',Counter(r.src for r in records))
    print('Blank May roles', sum(r.voice is None for r in records))
    for key in sorted(by):
        seq=by[key]
        for j,c in enumerate(seq):
            status,obs=assess(seq,j)
            scores.append(dict(src=c.src,day=c.day,tag=c.tag,rec=c.rec,direction='in' if c.voice==1 else 'out',
                               b2=c.uid,status=status,**obs))
    save(out/'audit.csv',scores)
    eligible=[r for r in scores if r['status']=='scored']
    save(out/'retained.csv',eligible)
    save(out/'skips.csv',[r for r in eligible if r['A']=='skip'])
    pairs=[]
    for src,di in [('S19A','in'),('S19A','out'),('S04','in'),('S04','out')]:
        group=[r for r in scores if (r['src'],r['direction'])==(src,di)]
        rows=[r for r in group if r['status']=='scored']
        print(src,di,len(group),Counter(r['status'] for r in group))
        print('A classes', Counter(r['A'] for r in rows), 'B classes',Counter(r['B'] for r in rows))
        print('dates', sorted(Counter(r['day'] for r in rows).items()))
        print('strict',sum(r['alternating'] for r in rows))
        print('no quality filter', Counter(r['A'] for r in group if r.get('a3') and r.get('b3')))
        cand=[]
        for s in rows:
            if s['A']!='skip': continue
            print('skip',s['rec'],s['b2'],s['a3'],s['b3'],round(float(s['a_ratio']),3),
                  round(float(s['b_ratio']),3),s['B_first'],s['B_after_slot'])
            for ctrl in rows:
                if ctrl['A']!='on' or (ctrl['tag'],ctrl['rec'])!=(s['tag'],s['rec']): continue
                if s['a3']==ctrl['a3'] or s['b3']==ctrl['b3']: continue
                dm=[abs(s[k]-ctrl[k])/s['pa' if k=='pa' else 'pb'] for k in ('pa','pb','predicted_lag')]
                if max(dm)<=F(1,4): cand.append((sum(dm),s['b2'],ctrl['b2'],s['rec'],s,ctrl))
        used=set()
        for cost,i,j,rec,s,c in sorted(cand):
            targets={(rec,r[x]) for x in ('a3','b3') for r in (s,c)}
            if targets & used: continue
            used|=targets
            contrast=min(2,s['b_ratio'])-min(2,c['b_ratio'])
            # Post-hoc diagnostic. The plan matches on direction, not on A's local ID.
            whence=[other for _,_,_,_,anchor,other in cand if anchor==s and other['a_role']==s['a_role']]
            pairs.append(dict(src=src,direction=di,rec=rec,b2_case=i,b2_ctrl=j,cost=cost,delta=contrast,
                              a_role_case=s['a_role'],a_role_ctrl=c['a_role'],same_role_options=len(whence)))
    daydict={(r['rec'],r['b2']):r['day'] for r in eligible}
    dayvalues=defaultdict(list)
    for pair in pairs:
        day=daydict[pair['rec'],pair['b2_case']]
        pair['day']=day
        dayvalues[pair['src'],pair['direction'],day].append(pair['delta'])
    for k,x in sorted(dayvalues.items()):
        print('matched',k,len(x),float(sum(x)/len(x)))
    if pairs: save(out/'pairs.csv',pairs)

if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
