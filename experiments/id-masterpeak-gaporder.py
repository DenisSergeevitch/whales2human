"""Recompute offline lag verification from pinned S09 derived tables."""
import csv
import gzip
import hashlib
import subprocess
import sys
from collections import defaultdict, Counter
from datetime import datetime, timezone
from statistics import mean

rev = 'a2aac97bdf342700b94b5f4587fc325d2dbad2a6'
local = '134c8a46e5189ab56f957459d065f6b47d9ef5fd'
digests = {
    'decisive-A': 'bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1',
    'decisive-B': '821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33',
    'development': '18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5',
    'arrivals': '5ff4206579f8bde4adb4eb195dbb2568e3b798afc8fd77939c8eb3a8d3de7f57'
}


def read(name):
    if name == 'arrivals':
        url = ('https://raw.githubusercontent.com/DenisSergeevitch/whales2human/'
               + rev + '/experiments/pace-on-new-nights/arrivals.csv')
        raw = subprocess.check_output(['curl','-fsSL','--max-time','30',url])
    else:
        raw = subprocess.check_output(['git','show',local+':experiments/who-clicks/'+name+'.csv.gz'])
    assert hashlib.sha256(raw).hexdigest() == digests[name]
    return csv.DictReader((raw if name == 'arrivals' else gzip.decompress(raw)).decode().splitlines())


def streams(panel):
    data = defaultdict(lambda: defaultdict(set))
    if panel == '2942':
        for s in 'AB':
            for r in read('decisive-'+s):
                assert r['site'] == s
                t = int(r['time'])
                if r['hydrophone'] == s+'1':
                    data[t][s].update(round(float(x)*10) for x in r['clicks'].split())
                else:
                    data[t]
    else:
        rows = dict(enumerate(read('development'),2))
        for r in read('arrivals'):
            row = rows[int(r['line'])]
            s = row['site']
            data[int(row['time'])][s].update(map(int,r[s+'1'].split()))
    return {t:{s:(sorted(x for x in m[s] if 0<=x<250000),
                  sorted(x for x in m[s] if 350000<=x<600000)) for s in 'AB'}
            for t,m in data.items()}


def hits(a,b,lag):
    i = j = n = 0
    while i<len(a) and j<len(b):
        err = b[j]-a[i]-10*lag
        if err>400:
            i += 1
        elif err< -400:
            j += 1
        else:
            i += 1
            j += 1
            n += 1
    return n


def fit(a,b):
    # A maximal interval of feasible matches attains its nearest-to-zero
    # optimum at zero or an integer endpoint of a compatible pair.
    grid = {0, -3000, 3000}
    for x in a:
        for y in b:
            if abs(y-x)<=30400:
                grid.update([(y-x-400+9)//10,(y-x+400)//10])
    return max((hits(a,b,l),-abs(l),-l) for l in grid if abs(l)<=3000)


def assess(a,b):
    early,_,neg = fit(a[0],b[0])
    short = min(len(a[1]),len(b[1]))<5
    frozen = hits(a[1],b[1],-neg)
    refit = fit(a[1],b[1])[0]
    assert refit>=frozen
    return [early>=5, short, early>=5 and frozen>=5, early>=5 and refit>=5]


def evaluate(panel):
    data = streams(panel)
    days = defaultdict(list)
    for t in sorted(data):
        days[datetime.fromtimestamp(t-43200,timezone.utc).date().isoformat()].append(t)
    for day,ts in sorted(days.items()):
        valid = [t for t in ts if len(data[t]['B'][0])>=6]
        concurrent = [t for t in valid if len(data[t]['A'][0])>=6]
        stats = Counter()
        for t in concurrent:
            others = [u for u in valid if abs(u-t)>=120]
            if not others:
                continue
            u = min(others,key=lambda x:(abs(x-t),x))
            stats['n'] += 1
            for k,v in enumerate([t,u]):
                for i,x in enumerate(assess(data[t]['A'],data[v]['B'])):
                    stats[k,i] += int(x)
        yield [panel,day,len(ts),len(valid),len(concurrent),stats['n'],
               *(stats[k,i] for k in range(2) for i in range(4))]


if __name__ == '__main__':
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('panel,evening,minutes,B_eligible,both_eligible,paired,early,short,frozen,refit,decoy_early,decoy_short,decoy_frozen,decoy_refit'.split(','))
    for panel in ['2942','2956']:
        rows = list(evaluate(panel))
        out.writerows(rows)
        print(panel,[sum(c) for c in zip(*(r[2:] for r in rows))],file=sys.stderr)
        active = [r for r in rows if r[5]]
        for omit in [None]+[r[1] for r in active]:
            left = [r for r in active if r[1]!=omit]
            if left:
                print(panel,omit,[round(mean(r[k]/r[5] for r in left),5)
                      for k in (8,9,12,13)],file=sys.stderr)
