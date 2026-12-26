"""Decompose original #1570 gate count changes by exact ordered query."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
prior = runpy.run_path(str(HERE/'id_bandcopy_adeondays.py'))
names = ('recent', 'older', 'neither')
actions = ('recent', 'older', 'hold')


def decisions(rows, data, study):
    out = {}
    for site in ('BLE', 'SAV'):
        train = [data[r['day']] for r in rows if r['site'] != site]
        models = {k:study.fit(train, cols) for k, cols in study.columns.items()}
        for r in rows:
            if r['site'] != site:
                continue
            d = data[r['day']]
            probs = study.predict(d['x'][:,:,:,study.columns['TAS']], models['TAS']).mean(axis=2)
            gate = np.where((probs.max(1)>=.8) & (probs.min(1)<=.2), probs.argmax(1), 2)
            counts = Counter()
            for ids, y, a, p in zip(d['q'], d['y'], gate, probs, strict=True):
                key = (r['day'], r['recorder'], *ids)
                assert key not in out
                out[key] = (names[y], actions[a], tuple(p))
                counts[category(names[y], actions[a])] += 1
            assert np.array_equal([counts[k] for k in categories], study.evaluate(d, models)[3])
    return out


categories = ['hit','wrong','held','outside','outside_hold']


def category(y, a):
    if y == 'neither':
        return 'outside_hold' if a == 'hold' else 'outside'
    return 'held' if a == 'hold' else 'hit' if a == y else 'wrong'


def explain(a, p, b, q):
    if 'hold' not in (a, b) or a == b:
        return '', ''
    held = p if a == 'hold' else q
    issued = b if a == 'hold' else a
    fails = [k for k, fail in [('high', max(held)<.8), ('low', min(held)>.2)] if fail]
    assert fails
    return '+'.join(fails), ('tie' if held[0]==held[1] else str(int(actions[np.argmax(held)] != issued)))


def main(root, folder):
    repeat, check = prior['scorer'](folder)
    inventory, cache, data = prior['datasets'](repeat, check, root)
    with (HERE/'id-bandcopy-adeondays-cache.csv').open() as f:
        assert cache == list(csv.DictReader(f))
    rows = [r for r in inventory if r['panel']=='main' and r['eligible']]
    before = decisions(rows, data, repeat.study)
    after = decisions([r for r in rows if not r['other']], data, repeat.study)
    omitted = {r['day'] for r in rows if r['other']}
    assert after.keys() == {k for k in before if k[0] not in omitted}
    transitions = Counter()
    daily = []
    for r in rows:
        day = r['day']
        old, new, moves = Counter(), Counter(), Counter()
        for key,(y,a,p) in before.items():
            if key[0]!=day:
                continue
            old[category(y,a)] += 1
            if key not in after:
                b, why, flip = 'removed', '', ''
            else:
                z,b,q = after[key]
                assert y==z
                if r['site']=='SAV':
                    assert p==q and a==b
                new[category(y,b)] += 1
                why, flip = explain(a,p,b,q)
                if a!=b:
                    moves[('outside' if y=='neither' else 'represented'),
                          'added' if a=='hold' else 'withdrawn' if b=='hold' else 'flip'] += 1
            transitions[day,r['site'],y,a,b,why,flip] += 1
        entry = dict(day=day, site=r['site'], removed=r['other'])
        for stage, c in [('before',old),('after',new)]:
            entry.update({stage+'_'+k:c[k] for k in categories})
        for label in ('outside','represented'):
            for event in ('added','withdrawn','flip'):
                entry[label+'_'+event] = moves[label,event]
        daily.append(entry)
    totals = []
    for stage, panel in [('full',before),('drop_only',{k:before[k] for k in after}),('refit',after)]:
        c = Counter(category(y,a) for y,a,_ in panel.values())
        totals.append(dict(stage=stage,n=len(panel),**{k:c[k] for k in categories}))
    assert list(totals[0].values())[2:] == [2806,5,10021,141,9341]
    assert list(totals[-1].values())[2:] == [2330,8,9154,166,8034]
    diff = totals[-1]['outside']-totals[1]['outside']
    for d in daily:
        d['refit_delta_without_day'] = '' if d['removed'] else diff-d['outside_added']+d['outside_withdrawn']
    write = prior['write']
    write('changes-stages',totals)
    write('changes-days',daily)
    write('changes-transitions',[dict(zip(('day','site','truth','before','after','held_failed','winner_changed','count'),
                                          (*k,n),strict=True)) for k,n in sorted(transitions.items())])


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        main(Path(sys.argv[1]), Path(tmp))
