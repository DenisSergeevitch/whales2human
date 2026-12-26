"""Maximum compatible set at each coda onset, using integer microseconds."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, accumulate
from pathlib import Path

E = Path(__file__).absolute().parents[1]
FILES = {
    '': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    '-encounters': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    '-noaa-times': '5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7',
}


def read(suffix):
    path = E/('hawaii-codas'+suffix+'.csv')
    if sha256(path.read_bytes()).hexdigest()!=FILES[suffix]:
        raise ValueError(path.name)
    with path.open() as f:
        yield from csv.DictReader(f)


def us(s,scale=1000):
    x = Decimal(s)*scale
    assert x==int(x)
    return int(x)


def prepare():
    fields = {r['encounter']:r['field_encounter'] for r in read('-encounters')}
    times = defaultdict(list)
    for r in read('-noaa-times'):
        d = r['encounter']
        def relative(key):
            delta = datetime.fromisoformat(r[key])-datetime.fromisoformat(d)
            return round(delta.total_seconds()*1e6)
        times[d].append((relative('start_utc'),relative('end_utc'),r['species']))
    print('fields',[(d,fields[d]) for d in times])
    assert len(set(fields[d] for d in times))==len(times)==5
    keep = {}
    stats = Counter()
    for line,r in enumerate(read(''),2):
        d = r['encounter']
        if d not in times:
            continue
        stats['in five']+=1
        if float(r['likely'])<.5:
            continue
        stats['likely']+=1
        start = us(r['start'],10**6)
        species = {s for l,h,s in times[d] if l<=start<h}
        if 'Sperm whale' not in species:
            continue
        veto = {'echo','loose','endfire','double','turning','edge'}
        strict = not veto.intersection(r['flags'].split())
        ticks = tuple(accumulate(map(us,r['gaps_ms'].split()),initial=start))
        assert len(ticks)==int(r['clicks'])
        keep[line] = (d,start,us(r['end'],10**6),us(r['delay_ms']),ticks,strict,
                      species=={'Sperm whale'})
    print('screen',dict(stats),'broad',len(keep))
    return keep


@lru_cache(None)
def conflict(x,y):
    diffs = {b-a for a in x for b in y}
    if any(abs(v)<=2000 for v in diffs):
        return True
    for lag in diffs:
        n = j = 0
        for a in x:
            while j<len(y) and y[j]<a+lag:
                j+=1
            if j<len(y) and y[j]<=a+lag+2000:
                n+=1
                j+=1
        if n>=3:
            return True
    return False


def largest(data, active, limit, veto):
    def ok(i,j):
        a,b = data[i],data[j]
        return (abs(a[3]-b[3])>=limit and
                (not veto or not conflict(a[4],b[4])))
    for k in range(len(active),0,-1):
        for ids in combinations(active,k):
            if all(ok(i,j) for i,j in combinations(ids,2)):
                return ids
    raise ValueError('No active mark at a start')


def summarize(sizes):
    return [sum(i==1 for i in sizes),sum(i==2 for i in sizes),
            sum(i>=3 for i in sizes),max(sizes,default=0)]


def main():
    data = prepare()
    print('sizes: one, two, three or more, maximum')
    for mode in ['broad','strict','strict solo species']:
        ids = [i for i,r in data.items() if mode=='broad' or
               (r[5] and (mode=='strict' or r[6]))]
        starts = sorted({data[i][:2] for i in ids})
        windows = [(day,[i for i in ids if data[i][0]==day and data[i][1]<=t<data[i][2]])
                   for day,t in starts]
        print(mode,len(ids),'rows',len(starts),'starts, raw',summarize([len(v) for _,v in windows]))
        for limit in [1000,500,2000]:
            for veto in [False,True]:
                events = [(d,largest(data,v,limit,veto)) for d,v in windows]
                print(limit,'veto',veto,summarize([len(s) for _,s in events]))
                print('3+ line sets',[(d,s) for d,s in events if len(s)>=3])
                if limit==1000 and veto:
                    for day in sorted({v[0] for v in data.values()}):
                        sub = [s for d,s in events if d==day]
                        omit = [len(s) for d,s in events if d!=day]
                        witness = next((s for s in sub if len(s)==2),None)
                        print(day,summarize(list(map(len,sub))),'omit',summarize(omit),'pair',witness)


if __name__=='__main__':
    main()
