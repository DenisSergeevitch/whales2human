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

from fractions import Fraction


def line(x,y,t):
    return x['d']+Fraction((y['d']-x['d'])*(t-x['t']),y['t']-x['t'])


def table(rows,rad):
    out = []
    drop = Counter()
    for q in rows:
        pool = [r for r in rows if q['site']==r['site'] and
                abs(r['t']-q['t'])<=600000 and abs(q['v']-r['v'])<=rad]
        b = next((r for r in reversed(pool) if r['end']<q['t']),None)
        if not b:
            drop['no B']+=1
            continue
        a = next((r for r in reversed(pool) if r['end']<b['t'] and b['t']-r['t']>=10000),None)
        if not a:
            drop['no A']+=1
            continue
        c = next((r for r in pool if r['t']>q['end']),None)
        out.append((q,a,b,c,line(a,b,q['t']),line(b,c,q['t']) if c else None))
    print('radius us',rad,'rows',len(rows),'excluded',dict(drop))
    return out


def show(label,rows,limits):
    for pos,name in [(4,'extrapolate'),(5,'interpolate')]:
        sel = [r for r in rows if r[pos] is not None]
        if not sel:
            print(label,name,'n 0')
            continue
        print(label,name,'n',len(sel))
        for method in ('line','hold'):
            pred = [r[pos] if method=='line' else r[2]['d'] for r in sel]
            err = [abs(p-r[0]['d']) for p,r in zip(pred,sel)]
            print(method,'median us',round(float(median(err)),3),'hits',sum(v<=300 for v in err),
                  'over ms',sum(v>1000 for v in err),'outside',
                  sum(abs(p)>limits[r[0]['site']] for p,r in zip(pred,sel)))


if __name__=='__main__':
    limits = {r['encounter']:round(abs(float(r['delay_full_ms']))*1000)
              for r in read('hawaii-codas-encounters.csv')}
    data = load()
    rows = table(data,50)
    show('all',rows,limits)
    for f in sorted({r[0]['field'] for r in rows}):
        show(f,[r for r in rows if r[0]['field']==f],limits)
        show('omit '+f,[r for r in rows if r[0]['field']!=f],limits)
    for late in (False,True):
        show('over 5s '+str(late),[r for r in rows if (r[0]['t']-r[2]['t']>50000)==late],limits)
    show('strict',table([r for r in data if not r['bad']],50),limits)
    show('wider',table(data,100),limits)
    print('query A B C | absolute errors in us: extrapolate hold interpolate')
    for q,a,b,c,p,s in rows:
        print(q['i'],a['i'],b['i'],c['i'] if c else '-', '|',
              round(float(abs(q['d']-p)),3),abs(q['d']-b['d']),
              round(float(abs(q['d']-s)),3) if c else '-')
