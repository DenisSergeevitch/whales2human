"""Post-result training-mode diagnostic. See other-count-frequency.md."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from statistics import fmean
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import other_count as oc


def scores(rows):
    out = {'n': len(rows)}
    for label, key in [('mode','mode'), ('own','p_count'), ('other','a_count')]:
        errors = [abs(r['b_count']-r[key]) for r in rows]
        out[label] = {'hits': errors.count(0), 'accuracy': errors.count(0)/len(rows),
                      'mae': fmean(errors)}
    return out


def describe(rows):
    days = {d: [r for r in rows if r['day'] == d] for d in sorted({r['day'] for r in rows})}
    daily = {d: dict(mode_count=part[0]['mode'], **scores(part)) for d, part in days.items()}
    avg = {m: {k: fmean(v[m][k] for v in daily.values()) for k in ('accuracy','mae')}
           for m in ('mode','own','other')}
    diff = [r for r in rows if r['p_count'] != r['a_count']]
    groups = {}
    for member in ('own','other','neither'):
        part = [r for r in diff if r['typical'] == member]
        correct_p = sum(r['b_count']==r['p_count'] for r in part)
        correct_a = sum(r['b_count']==r['a_count'] for r in part)
        groups[member] = dict(n=len(part), P=correct_p, A=correct_a,
                              neither=len(part)-correct_p-correct_a)
    assert sum(v['n'] for v in groups.values()) == len(diff)
    return dict(pooled=scores(rows), days=daily, equal_date=avg, disagreements=groups)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s01',type=Path)
    parser.add_argument('s19a',type=Path)
    args = parser.parse_args()
    dev,_ = oc.extract(oc.load(args.s01,oc.S01),10)
    extra,_ = oc.extract(oc.load(args.s19a,oc.S19A),10)
    for day in sorted({r['day'] for r in dev+extra}):
        freq = Counter(r['b_count'] for r in dev if r['day'] != day)
        mode = min(freq, key=lambda x: (-freq[x],x))
        for r in dev+extra:
            if r['day'] == day:
                r['mode'] = mode
                r['typical'] = ('own' if mode == r['p_count'] else
                                'other' if mode == r['a_count'] else 'neither')
    print(json.dumps(dict(main=describe(dev), transfer=describe(extra)),indent=2))


if __name__ == '__main__':
    main()
