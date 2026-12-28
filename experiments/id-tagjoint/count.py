"""Recount paired decisions on the frozen #3598 device scores."""
from collections import Counter
from contextlib import redirect_stdout
import csv
from fractions import Fraction as F
import io
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
P = run_path(str(ROOT/'tag-motion-clicks/check.py'))


def credit(z):
    return F(1+int(z>0)-int(z<0),2)


def recount(z):
    c = Counter()
    for left,right in zip(*z.transpose(0,2,1),strict=True):
        a,b = left[0],right[0]
        c['n'] += 1
        for label,x,y in zip(P['METHODS'],left,right,strict=True):
            c[label] += credit(x+y)
        c['separate'] += (credit(a)+credit(b))/2
        c['tie'] += int(a+b==0)
        if a==0 or b==0:
            c['device_tie'] += 1
        elif (a>0)==(b>0):
            c['agree'] += 1
            c['errors'] += int(a<0)
        else:
            c['conflict'] += 1
            c['conflict_wins'] += credit(a+b)
    assert c['fast']==c['agree']-c['errors']+c['conflict_wins'] or c['device_tie']
    return c


def replay(clicks,folder):
    meta = ROOT/'behaviour-labels'
    pins = {s.split()[-1]:s.split()[0] for s in P['lines'](meta/'inputs.sha256',P['PINS'])}
    wear = {r['tag']:(float(r['on_whale_s']),float(r['off_whale_s']))
            for r in csv.DictReader(P['lines'](meta/'deployments.csv',P['WEAR']))}
    results = {}
    with redirect_stdout(io.StringIO()):
        t = P['times'](clicks)
        for day,a,b,shift in P['DATES']:
            groups = P['blocks'](a,b,shift,wear,t)
            streams = [P['sensors'](folder/name,pins[name]) for name in (a+'prh10.mat',b+'prh10.mat')]
            z = P['score'](streams,groups,a,shift,False)
            if z is not None:
                results[day] = recount(z)
    return results


def rates(c):
    return [c['fast']/c['n'],c['separate']/c['n'],c['slow']/c['n'],
            (c['-17']+c['+17'])/(2*c['n']),F(c['agree'],c['n']),F(c['errors'],c['agree'])]


if __name__ == '__main__':
    dates = replay(*map(Path,sys.argv[1:]))
    keys = 'n fast separate slow -17 +17 agree errors conflict conflict_wins tie device_tie'.split()
    print('date',*keys)
    for date,c in [*dates.items(),('pooled',sum(dates.values(),Counter()))]:
        print(date,*(c[k] for k in keys))
    print('omit fast separate slow displaced coverage risk gains_over_separate_slow_displaced')
    for day in ['none',*dates]:
        values = list(map(mean,zip(*(rates(c) for d,c in dates.items() if d!=day))))
        print(day,*(f'{float(v):.9f}' for v in values+[values[0]-x for x in values[1:4]]))
