"""Hawaii derived tables. Row numbers are zero-based except where noted."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

HASH = {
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

def pairs(data,limit):
    triples, latest = [], []
    for q in data:
        old = [x for x in data if x['site']==q['site'] and x['end']<q['t']
               and q['t']-x['t']<=600000]
        own = [x for x in old if abs(q['d']-x['d'])<=300]
        far = [x for x in old if abs(q['d']-x['d'])>=1000]
        if own:
            latest.append(abs(q['v']-own[-1]['v']))
        choices = [(abs(a['t']-b['t']),-a['t']-b['t'],a['i'],b['i'],a,b)
                   for a in own for b in far if abs(a['t']-b['t'])<=limit]
        if choices:
            a,b = min(choices)[-2:]
            triples.append((q,a,b,abs(q['v']-a['v']),abs(q['v']-b['v'])))
    return triples,latest


def show(name,g):
    if not g:
        print(name,'none')
        return
    x,y = zip(*[r[-2:] for r in g])
    a,b = [e<=100 for e in x],[e<=100 for e in y]
    print(name,'n',len(g),'hits',sum(a),sum(b),'median us',median(x),median(y),
          'win loss tie',sum(i>j for i,j in zip(a,b)),sum(i<j for i,j in zip(a,b)),
          sum(i==j for i,j in zip(a,b)),'margin pp',round(100*(sum(a)-sum(b))/len(g),2))


if __name__=='__main__':
    rows = load()
    main,latest = pairs(rows,50000)
    print('latest near',sum(x<=100 for x in latest),'of',len(latest),'median us',median(latest))
    print('unmatched',len(rows)-len(main))
    print("unique near/far index pairs",len({(r[1]["i"],r[2]["i"]) for r in main}),
          "outside 1706-58",len({(r[1]["i"],r[2]["i"]) for r in main if r[0]["field"]!="1706-58"}))
    show('primary',main)
    for field in sorted({r['field'] for r in rows}):
        show(field,[r for r in main if r[0]['field']==field])
        show('omit '+field,[r for r in main if r[0]['field']!=field])
    show('near older',[r for r in main if r[1]['t']<r[2]['t']])
    for late in (False,True):
        show('older >10 s '+str(late),[r for r in main
             if (r[0]['t']-min(r[1]['t'],r[2]['t'])>100000)==late])
    show('one second',pairs(rows,10000)[0])
    show('strict',pairs([r for r in rows if not r['bad']],50000)[0])
    print('query near far | errors us')
    for q,a,b,u,v in main:
        print(q['i'],a['i'],b['i'],'|',u,v)
