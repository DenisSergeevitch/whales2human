"""Read the project panel definition and clock guards. Print no source labels."""
from datetime import date
from fractions import Fraction
from pathlib import Path
import csv
import re


HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1] / 'tools'


def table(name):
    with (TOOLS/name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def rules():
    # Select the three paired dates from metadata alone, with no row-level
    # comparisons. All starts on each selected side remain eligible here.
    fault, = [r for r in table('known-faults.csv') if r['id']=='coda-two-wearers']
    panel = {s.rsplit('_', 1)[-1] for s in fault['recordings'].split()}
    days = []
    for r in table('encounters.csv'):
        views = {s.split(':')[1] for s in r['views'].split() if s.startswith('S19A:')}
        if not views & panel:
            continue
        d = date.fromisoformat(r['date'])
        prefix = d.strftime('%j')
        if views & panel != {prefix+'a', prefix+'b'}:
            raise ValueError('incomplete paired date')
        days.append((d, prefix))
    days.sort()
    suffix = [s for _,s in days]
    if (len(days)!=3 or len(panel)!=6 or len(set(suffix))!=3 or
            not days[0][0].year < days[1][0].year == days[2][0].year):
        raise ValueError('paired date definition changed')

    # A ten-second guard before each published exclusion is part of the
    # original plan. Read the guarded closed intervals, never any outcomes.
    plan = (HERE/'plan.md').read_text(encoding='utf-8-sig')
    windows = re.findall(r'\[([\d.]+),\s*([\d.]+)\] seconds on ([AB]) on the (\w+)',plan)
    if [(side, day) for _,_,side,day in windows] != [('B','first'),('A','third')]:
        raise ValueError('clock guards not found')
    guards = {suffix[i]+side.lower():(Fraction(lo),Fraction(hi))
              for (lo,hi,side,_),i in zip(windows,(0,2))}
    if any(a>b for a,b in guards.values()):
        raise ValueError('empty clock guard')

    # In a full checkout also verify the published clock rules of #3207.
    prior = HERE.parent/'recheck-interior-gap-covariance'/'plan.md'
    if prior.is_file():
        pattern = (r'spans touch \[([\d.]+),\s*([\d.]+)\] s on \w*?(\d{3}b) '
                   r'or ([\d.]+) s on \w*?(\d{3}a)')
        lo,hi,b,t,a = re.findall(pattern, prior.read_text(encoding='utf-8-sig'))[0]
        if guards != {b:(Fraction(lo)-10,Fraction(hi)), a:(Fraction(t)-10,Fraction(t))}:
            raise ValueError('clock rules changed')
    return suffix,guards
