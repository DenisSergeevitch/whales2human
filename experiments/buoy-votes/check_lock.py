"""Validate the published forecasts without loading any pressure array. Standard library."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
CLOCK='ABCD'


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def require(test,where):
    if not test:
        raise ValueError('Check '+str(where))


def check():
    for line in (HERE/'predictions.lock').read_text().splitlines():
        pin,name = line.split()
        require(hashlib.sha256((HERE/name).read_bytes()).hexdigest()==pin,name)
    schedule={r['file'][:10]:r['date_group'] for r in read('sections.csv')}
    counts=Counter()
    seen=set()
    groups=defaultdict(Counter)
    for i,r in enumerate(read('predictions.csv'),2):
        t=int(r['anchor'])
        site=r['target']
        clock=(r['file_date'],site,t)
        require(clock not in seen and 8*16000<=t<232*16000 and site in CLOCK,i)
        seen.add(clock)
        require(r['group']==schedule[clock[0]],i)
        label=r['policy'] or 'unpaired'
        counts[clock[:2]+(label,)]+=1
        groups[r['group']][label]+=1
        median=int(r['median'])
        require(5600<=median-t<=19200 and 5600<=int(r['last'])-t<=19200,i)
        if label=='unpaired':
            require(r['state']=='unpaired' and all(int(r[k])==median for k in
                    ('first','second','both','mirror','skip1','skip2')),i)
            continue
        require(r['state']=='pair' and len({site,r['w1'],r['w2']})==3,i)
        yes=[]
        for k,m in [('1','first'),('2','second')]:
            prior=int(r['anchor'+k])
            require(abs(prior-t)<=32000,i)
            if r['next'+k]:
                new=int(r['next'+k])-prior+t
                require(5600<=new-t<=19200,i)
                yes.append(k)
            else:
                new=median
            require(new==int(r[m]),i)
        if label=='agree':
            x,y=int(r['first']),int(r['second'])
            require(len(yes)==2 and abs(x-y)<=128,i)
            expected=round((x+y)/2)
        elif label=='conflict':
            require(len(yes)==2,i)
            expected=median
        else:
            require((yes,label) in [([], 'neither'),(['1'],'first'),(['2'],'second')],i)
            expected=int(r[label]) if yes else median
        require(int(r['both'])==expected and int(r['mirror'])==2*median-expected,i)
    coverage=read('coverage.csv')
    require({(r['file_date'],r['buoy']) for r in coverage}==
            {(day,s) for day in schedule for s in CLOCK} and len(coverage)==44,'coverage')
    states=['unpaired','neither','first','second','conflict','agree']
    for r in coverage:
        k=(r['file_date'],r['buoy'])
        require(all(counts[k+(v,)]==int(r[v]) for v in states),k)
        require(sum(int(r[v]) for v in states)==int(r['anchors']),k)
    print('files / date groups',len(schedule),len(set(schedule.values())))
    print('side marks / anchors / time nominations / geometric vetoes / ties by witness',
          *(sum(int(r[k]) for r in coverage) for k in ('marks','anchors','timing','vetoes','ties')))
    print('date group, anchors, pairs, no offer, first only, second only, conflict, agree')
    for day in sorted(set(schedule.values())):
        r=groups[day]
        print(day,r.total(),r.total()-r['unpaired'],*(r[k] for k in states[1:]))
    overall=sum(groups.values(),Counter())
    print('all',len(seen),len(seen)-overall['unpaired'],*(overall[k] for k in states[1:]))


if __name__=='__main__':
    check()
