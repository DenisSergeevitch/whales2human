"""Aggregate co-occurrence under perturbed calibration on frozen centre triples."""
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from pathlib import Path
import csv
import runpy

HERE = Path(__file__).resolve().parent


def triples(a,b):
    common = a.keys() & b.keys()
    good = {t for t in common if 15 <= abs(a[t]-b[t]) % 360 <= 345}
    return {t for t in good if t+30 in good and t+60 in good}


def collect(parent):
    for group,station,prefix in parent['GROUPS']:
        witnesses = parent['audit'](group,station,prefix)[2]
        pairs = defaultdict(Counter)
        for a,b,_ in witnesses:
            assert a.recording == b.recording
            pairs[a.recording][tuple(sorted((int(a.whale),int(b.whale))))] += 1
        if not pairs:
            continue
        tracks = defaultdict(lambda: defaultdict(dict))
        for r in parent['rows'](f'experiments/aeon/{prefix}tracks.csv.gz'):
            rec = r['recording']
            if rec not in pairs or r['station_day'][:-8]!=station:
                continue
            series = tracks[rec,int(r['tilt'])][int(r['whale'])]
            t = int(r['second'])
            assert t not in series
            series[t] = Decimal(r['bearing'])
        for rec, counts in pairs.items():
            baseline = tracks[rec,0]
            original = [(n,triples(baseline[a],baseline[b])) for (a,b),n in counts.items()]
            variants = []
            for tilt in range(1,7):
                group_tracks = tracks[rec,tilt]
                if not group_tracks:
                    variants.append(None)
                    continue
                assert len(group_tracks) >= 2
                variants.append(set().union(*(triples(a,b) for a,b in combinations(group_tracks.values(),2))))
            yield ('development' if group=='2022' else 'test'),original,variants


def summarize(records, panel, rule, unit):
    count = Counter()
    for arm,pairs,variants in records:
        if arm!=panel:
            continue
        checks = [variants[rule-1]] if isinstance(rule,int) else variants
        known = [v for v in checks if v is not None]
        missing = len(known)<len(checks)
        def possible(starts):
            if rule == 'same':
                return bool(starts.intersection(*known))
            return bool(starts) and all(starts & v for v in known)
        groups = [pairs] if unit=='recording' else [[p] for p in pairs]
        for batch in groups:
            weight = batch[0][0] if unit=='case' else 1
            base = any(t for n,t in batch)
            ok = any(possible(t) for n,t in batch)
            status = ('no_base' if not base else 'fail' if not ok else
                      'unknown' if missing else 'pass')
            count[status] += weight
            count['incomplete'] += weight*missing
            count['total'] += weight
    return dict(panel=panel,rule=rule,unit=unit,**{k:count[k] for k in
                ('total','no_base','incomplete','fail','unknown','pass')})


if __name__ == '__main__':
    records = list(collect(runpy.run_path(str(HERE.parent/'recheck-company-identity/score.py'))))
    out = [summarize(records,p,r,u) for p in ('test','development')
           for r in (*range(1,7),'all','same') for u in ('case','pair','recording')]
    with (HERE/'tilt.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
