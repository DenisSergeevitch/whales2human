"""Hawaii derived tables. Row numbers are zero-based except where noted."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
from collections import defaultdict
from datetime import date
from fractions import Fraction
import sys

HASH = {
    'hawaii-codas-minutes.csv':'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'hawaii-codas.csv':'04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-encounters.csv':'5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'who-clicks/codas-voices.csv':'879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
}


def read(name):
    p = Path(sys.argv[1])/name
    if sha256(p.read_bytes()).hexdigest()!=HASH[name]:
        raise ValueError(name)
    with p.open() as f:
        return list(csv.DictReader(f))


def load():
    rows = read('hawaii-codas.csv')
    fields = {x['encounter']:x['field_encounter'] for x in read('hawaii-codas-encounters.csv')}
    aud = Counter()
    kept = []
    for x in read('who-clicks/codas-voices.csv'):
        i = int(x['row'])
        r = rows[i]
        flags = set(r['flags'].split())
        if float(r['likely']) < .5:
            aud['low score'] += 1
        elif flags & {'endfire','double','echo'}:
            aud['flags'] += 1
        elif not (float(x['quality'])>=1.2 and
                  abs(round(float(x['front_ms'])*1000)-round(float(x['rear_ms'])*1000))<=100):
            aud['pulse'] += 1
        else:
            d = r['encounter']
            kept.append(dict(i=i,site=d,field=fields[d],t=round(float(r['start'])*10000),
                             end=round(float(r['end'])*10000),d=round(float(r['delay_ms'])*1000),
                             v=round(float(x['spacing_ms'])*1000),bad=bool(flags & {'turning','loose'})))
    print('screen',dict(aud),'retained',len(kept))
    return sorted(kept,key=lambda u:(u['site'],u['t'],u['i']))


def labels(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!='edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774':
        raise ValueError(path)
    cells = defaultdict(list)
    for line in raw.decode().splitlines()[2:41]:
        sheet, name, day, _, pulse = [x.strip() for x in line.split('|')[1:6]]
        cells[date.fromisoformat(day),sheet,name].append(Fraction(pulse)*1000)
    return {k:median(v) for k,v in cells.items()}


def score(data, skip=None):
    rows = []
    for d,s,q in sorted(data):
        if d==skip:
            continue
        past = defaultdict(dict)
        for (t,ss,n),x in data.items():
            if ss==s and t<d and t!=skip:
                past[n][t] = x
        dist = {n:abs(median(v.values())-data[d,s,q]) for n,v in past.items()}
        last = {n:max(v) for n,v in past.items()}
        gap = (d-last[q]).days if q in last else None
        size = len(dist)
        group = ('empty' if not size else 'single' if size==1 else
                 'new' if gap is None else 'long' if gap>=30 else 'short')
        nearest = [n for n in dist if dist[n]==min(dist.values())]
        recent = [n for n in last if last[n]==max(last.values())]
        def credit(names):
            return Fraction(int(q in names),len(names)) if names else Fraction(0)
        ordered = sorted(dist.values())
        call = 'abstain'
        if size>=2 and ordered[0]<=50 and ordered[1]>=100:
            call = 'right' if q in nearest else 'wrong'
        rows.append((group,d,credit(nearest),credit(recent),call,gap))
        if skip is None:
            print(d,s,q,size,gap,group,','.join(nearest) or '-',','.join(recent) or '-',call)
    return rows


def show(label, rows):
    if not rows:
        print(label,'none')
        return
    days = sorted({r[1] for r in rows})
    def avg(i):
        return mean(mean(r[i] for r in rows if r[1]==d) for d in days)
    print(label,'queries',len(rows),'dates',len(days),'pooled pulse/last',
          *(str(mean(r[i] for r in rows)) for i in (2,3)),
          'date pulse/last',str(avg(2)),str(avg(3)),
          'gated',dict(Counter(r[4] for r in rows)))


def dominica(path):
    data = labels(path)
    print('daily labels',len(data),'date sheet name prior_count gap_days group nearest latest gated')
    rows = score(data)
    for g in ['empty','single','new','short','long']:
        show(g,[r for r in rows if r[0]==g])
    show('90+', [r for r in rows if r[0]=='long' and r[5]>=90])
    show('all new with history',[r for r in rows if r[5] is None and r[0]!='empty'])
    for d in sorted({k[0] for k in data}):
        show('omit '+str(d),[r for r in score(data,d) if r[0]=='long'])


def covered(windows, a, b):
    for lo,hi in sorted(windows):
        if lo>a:
            break
        a = max(a,hi)
        if a>=b:
            return True
    return False


def hawaii(rows, gap):
    span = defaultdict(list)
    for r in read('hawaii-codas-minutes.csv'):
        lo = round(float(r['start'])*10000)
        span[r['encounter']].append((lo,lo+round(float(r['seconds'])*10000)))
    likely = [(r['encounter'],round(float(r['start'])*10000),round(float(r['delay_ms'])*1000))
              for r in read('hawaii-codas.csv') if float(r['likely'])>=.5]
    fields = defaultdict(Counter)
    for q in rows:
        site = q['site']
        out = fields[q['field']]
        t = q['t']
        first,cut = t-3000000,t-gap*10000
        if not covered(span[site],first,t):
            out['coverage gap']+=1
            continue
        if any(s==site and cut<=u<t and abs(d-q['d'])<=300 for s,u,d in likely):
            out['recent']+=1
            continue
        pool = [r for r in rows if site==r['site'] and first<=r['t']<cut]
        if len(pool)<2:
            out['under two']+=1
            continue
        p = min(pool,key=lambda r:(abs(q['v']-r['v']),-r['t'],-r['i']))
        b = pool[-1]
        def hit(r):
            return int(abs(r['d']-q['d'])<=300)
        out.update({'tested':1,'pulse':hit(p),'last':hit(b),'possible':max(map(hit,pool))})
        if gap==60:
            print('row',q['i'],'nearest',p['i'],hit(p),'latest',b['i'],hit(b),'possible',max(map(hit,pool)))
    for field,v in sorted(fields.items()):
        print(gap,field,dict(v))
    print(gap,'total',dict(sum(fields.values(),Counter())))


if __name__=='__main__':
    dominica(Path(sys.argv[2]))
    clear = load()
    for gap in (60,30,120):
        hawaii(clear,gap)
