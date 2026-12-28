"""Sensitivity to cross-tag confirmation with the original calibration."""
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PIN = 'c8e9bb21744e0e6a6932679e200ad89ffb41f807820bc0f6eeea29552ce3f5bd'
CUTS = dict(timing=Fraction(63850,138561), pulse=Fraction(12,17), count=10, gap=-37727)


def summarize(rows):
    for date in ['all'] + sorted({r['tag'][:5] for r in rows}):
        day = [r for r in rows if date in ('all', r['tag'][:5])]
        for label,flag in [('all',None), ('confirmed',True), ('unconfirmed',False)]:
            group = [r for r in day if flag is None or r['confirmed']==flag]
            for kind in ('all','single','sequential','overlapping'):
                part = [r for r in group if kind in ('all',r['kind'])]
                for method in CUTS:
                    support, issued, exact = (sum(method in r[k] for r in part)
                                              for k in ('supported','issued','right'))
                    yield (date,label,kind,method,len(part),support,issued,exact,
                           issued-exact,len(part)-issued)


if __name__ == '__main__':
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'blind.py'
    if sha256(helper.read_bytes()).hexdigest()!=PIN:
        raise ValueError('Check blind.py version')
    held = [r for r in run_path(str(helper))['evaluate'](Path(sys.argv[1])) if r['role']=='held']
    assert all(r['cuts']==CUTS for r in held)
    assert sum(r['confirmed'] for r in held)==260
    with (HERE/'ball.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('date selection class method views supported issued exact false withheld'.split())
        out.writerows(summarize(held))
