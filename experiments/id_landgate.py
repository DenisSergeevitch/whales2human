"""Simultaneous screen of 705 groups before and after hiding a timing link."""
from collections import Counter
from hashlib import sha256
import csv
import json
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
beam = runpy.run_path(str(HERE / 'id_landbeam.py'))


def key(r):
    return r['a'], r['b'], r['t'], r['i']


def choose(d, indices, limit):
    if not indices:
        return None
    ids = sorted(indices)
    k, angle, _ = beam['nearest'](d[ids])
    return ids[k] if k is not None and angle <= limit else None


def remove(vertices, edges):
    return {v for u, v in edges if u in vertices and v in vertices}


def transitions(d, target, edges, limit):
    full = set(range(len(d)))
    hidden = full - {target}
    assert all(u != v and {u, v} <= full for u, v in edges)
    cut = remove(full, edges)
    cut_hidden = remove(hidden, edges)
    a, b = choose(d, full, limit), choose(d, full-cut, limit)
    c, e = choose(d, hidden, limit), choose(d, hidden-cut_hidden, limit)

    def label(k):
        return 'hold' if k is None else 'correct' if k == target else 'wrong'

    def absent(k):
        return 'reject' if k is None else 'issue'

    return dict(removed=len(cut), target_removed=int(target in cut),
                hidden_removed=len(cut_hidden), lost_evidence=len((cut & hidden)-cut_hidden),
                hidden_winner_spared=int(c in cut and c not in cut_hidden),
                empty=int(cut == full), hidden_empty=int(cut_hidden == hidden),
                before=label(a), after=label(b), hidden_before=absent(c), hidden_after=absent(e),
                wrong_changed=int(a != b and label(a) == label(b) == 'wrong'),
                substitute_changed=int(c != e and c is not None and e is not None))


def score(rows, screen, limits):
    queries = beam['score'](rows)
    original = {key(r): r for r in rows}
    panels = {key(r): r for r in screen}
    assert len(queries) == len(screen) == len(panels) == 102
    assert {key(r) for r in queries} == panels.keys()
    out = []
    for day in sorted({q['day'] for q in queries}):
        held = [r for r in rows if r['day'] == day]
        a, b = ({r[k] for r in held} for k in ('a', 'b'))
        rot = beam['fit']([r for r in rows if r['day'] != day and r['a'] not in a and r['b'] not in b])
        for q in queries:
            if q['day'] != day:
                continue
            r = original[key(q)]
            dot = beam['unit'](r['ys']) @ (rot @ beam['unit'](r['x']))
            d = np.degrees(np.arccos(np.clip(dot, -1, 1)))
            assert np.min(d) == q['min_deg'] and np.min(np.delete(d, q['j'])) == q['backup_deg']
            for rule, limit in [('nested', limits[day]), ('fixed', 15.)]:
                for arm in ('edges', 'plus', 'minus'):
                    counts = transitions(d, q['j'], panels[key(q)][arm], limit)
                    out.append(dict(day=day, rule=rule, arm=arm, **counts))
    return out


def summary(scope, day, rule, arm, rows):
    out = dict(scope=scope, day=day, rule=rule, arm=arm, queries=len(rows))
    for k in ('removed', 'target_removed', 'hidden_removed', 'lost_evidence',
              'hidden_winner_spared', 'empty', 'hidden_empty', 'wrong_changed', 'substitute_changed'):
        out[k] = sum(r[k] for r in rows)
    for prefix, states in [('', ('correct', 'wrong', 'hold')), ('hidden_', ('issue', 'reject'))]:
        counts = Counter((r[prefix+'before'], r[prefix+'after']) for r in rows)
        for a in states:
            out['before_'+a] = sum(counts[a, b] for b in states)
            out['after_'+a] = sum(counts[b, a] for b in states)
            for b in states:
                out[a+'_to_'+b] = counts[a, b]
    out['lost_correct'] = out['before_correct'] - out['correct_to_correct']
    out['avoided'] = out['before_issue'] - out['after_issue']
    return out


def main(folder):
    data = (folder/'roster.json').read_bytes()
    assert beam['check_roster'](data) == beam['DIGEST']
    raw = (folder/"screen.json").read_bytes()
    if sha256(raw).hexdigest() != "2c32f3b9f570cba56b1826ddec85a2e0af39c30dcb25f537031a3b61a309bec8":
        raise ValueError("Check screen.json version")
    screen = json.loads(raw)
    with (HERE/'id-landcal.csv').open() as f:
        cal = {r['day']: r for r in csv.DictReader(f)}
    limits = {k: float(r['cutoff_deg']) for k, r in cal.items() if r['cutoff_deg']}
    rows = score(json.loads(data), screen, limits)
    result = []
    for rule in ('nested', 'fixed'):
        for arm in ('edges', 'plus', 'minus'):
            sample = [r for r in rows if r['rule'] == rule and r['arm'] == arm]
            result.append(summary('all', 'all', rule, arm, sample))
            for day in sorted(limits):
                held = summary('held', day, rule, arm, [r for r in sample if r['day'] == day])
                if rule == 'nested':
                    assert [held['before_'+k] for k in ['correct','wrong','hold','issue']] == [
                        int(cal[day][k]) for k in ['correct','wrong','held','substitute']]
                result.append(held)
                result.append(summary('omit', day, rule, arm, [r for r in sample if r['day'] != day]))
    with (HERE/'id-landgate.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=result[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
