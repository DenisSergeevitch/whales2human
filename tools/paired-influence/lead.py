"""Reconcile all earlier-motion date omissions without loading animal records."""
from fractions import Fraction as Q
import json
import re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import audit, pair
from compare import display
from w02 import events, verified


def check():
    path = verified('dive-lead-audit/result.txt',
                    '2f9016b86748a4be295c37a12ac64e8e1a37e0a6726dfb2772e4d5f38c35bd29')
    report = path.read_text(encoding='utf-8').split('speed extra seconds')[0]
    misses = {int(k): set(json.loads(v)) for k, v in
              re.findall(r'^lag (\d+) misses (.*)$', report, re.M)}
    reference = dict(re.findall(r'^without (\S+) (\S+) ', report, re.M))
    if set(misses) != {0, 30} or len(reference) != 7:
        raise ValueError('missing checkpoints in lead transcript')
    rows = []
    for r in events():
        key = int(r['dialogue_row'])
        if key in {1532, 3517}:
            continue
        hits = ['0' if key in misses[k] else '1' for k in (30, 0)]
        rows.append(pair(str(key), r['date'], *hits, 'hits'))
    out = audit(rows)
    a, b = out['per_case'], out['per_group']
    if (out['cases'], a['reference'], a['candidate'], b['gain'], out['better'],
            out['worse']) != (43, Q(41, 43), Q(41, 43), Q(5, 84), 1, 1):
        raise ValueError('earlier motion comparison did not reconcile')
    if {g: v['gain'] for g, v in b['omit'].items()} != {g: Q(v) for g, v in reference.items()}:
        raise ValueError('lead date omissions did not reconcile')
    return dict(mode='hits', **out)


if __name__ == '__main__':
    display(check())
