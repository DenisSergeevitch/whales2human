"""Credit and numerical context, not a new experiment.
Reconstruct what subtracting at-most-zero from at-most-two in PR #154 means.
Matched subset differs from an online policy applied to all eligible calls.
"""
import argparse
import hashlib
import importlib.util
import json
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean

def summarise(groups):
    paired = defaultdict(list)
    for date, calls in sorted(groups.items()):
        for gaps, pace in calls:
            where = next((i for i in range(7,len(gaps)) if gaps[i] >= .1), None)
            if where is None:
                continue
            elapsed = sum(gaps[:where+1])
            other = []
            for prefix, refpace in calls:
                if len(prefix) <= where or any(v>=.1 for v in prefix[7:where+1]):
                    continue
                delta = abs(sum(prefix[:where+1])-elapsed)
                difference = abs(refpace-pace)
                if delta <= .1 and difference <= .01:
                    other.append((delta+4*difference,len(prefix)-where-1))
            if not other:
                continue
            # Preserve the original stable ordering for ties, rather than choosing an outcome.
            near = [left for _,left in sorted(other,key=lambda t:t[0])[:3]]
            left = len(gaps)-where-1
            paired[date].append((left,near))
    out = {}
    for key in ('at_most_two','at_most_zero','one_or_two'):
        check = {'at_most_two':lambda x:x<=2,'at_most_zero':lambda x:x==0,'one_or_two':lambda x:1<=x<=2}[key]
        raw = sum(check(left) for d in paired.values() for left,near in d)
        expected = sum(mean(map(lambda y:Fraction(check(y)),near)) for d in paired.values() for left,near in d)
        macro = mean(mean(Fraction(check(left)) for left,near in data) for data in paired.values())
        macro_expected = mean(mean(mean(Fraction(check(y)) for y in near) for left,near in data) for data in paired.values())
        out[key] = [raw,str(expected),float(macro),float(macro_expected)]
    return dict(n=sum(map(len,paired.values())),dates=len(paired),scores=out)

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('closing',type=Path);p.add_argument('source',choices=['dominica','pacific']);p.add_argument('table',type=Path);a=p.parse_args()
    digest = hashlib.sha256(a.closing.read_bytes()).hexdigest()
    if digest != '8af7f86cfe541f129b58dc95b31817b41b35272dd76ddb41cc1083a96227d8c7': raise ValueError('wrong closing.py version')
    spec=importlib.util.spec_from_file_location('upstream',a.closing);up=importlib.util.module_from_spec(spec);spec.loader.exec_module(up)
    g=defaultdict(list)
    for d, intervals, pace in up.calls(a.source,a.table):g[d].append((intervals,pace))
    print(json.dumps(summarise(g),sort_keys=True,indent=2))
