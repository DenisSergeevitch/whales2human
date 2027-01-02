"""Post-score check of return boundaries on T-737 and T-1810 pairs."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from math import log
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import EXP, L, Panel


def cells(events, start_s, start_l, s, length, sec, mode):
    delta = length-s
    assert delta > 0
    if s < delta+sec:
        return None

    def flag(t):
        if mode == '1810':
            return int(bisect_left(events, t) > bisect_left(events, t-sec))
        end = t-sec//5 if mode == 'buffer' else t
        return int(bisect_right(events, end) > bisect_right(events, t-sec))

    a, b = start_s+s, start_l+length
    return flag(a), flag(a-delta), flag(b), flag(b-delta)


def report(name, rows):
    s, earlier_s, long, earlier_l = np.array(rows, int).T
    f, r = s-earlier_l, long-earlier_s
    boundary = (s-earlier_s+long-earlier_l)/2
    side = (s+earlier_s-long-earlier_l)/2
    assert np.array_equal(f, boundary+side) and np.array_equal(r, boundary-side)
    print(name, 'n', len(s), 'both win', sum((f == 1) & (r == 1)),
          'boundary side', f'{boundary.mean():+.7f}', f'{side.mean():+.7f}')
    for tag, v in [('F', f), ('R', r), ('end', s-long), ('earlier', earlier_s-earlier_l)]:
        print(tag, *(int(sum(v == k)) for k in (1, -1, 0)), f'{v.mean():+.7f}')


def bounds(p):
    z = p.x[:, 4]
    diff = z[p.first, None]-z[p.mate]
    wins, losses = ((diff[p.eligible] == k).sum() for k in (1, -1))
    n = wins+losses
    ceiling = (wins*log(2*wins/n)+losses*log(2*losses/n))/p.eligible.sum()
    print('constant multiplier ceiling, all', wins, losses, f'{ceiling:+.8f}')
    edges = {min(p.case[i], p.opp[i, j]): diff[i, j] for i, j in zip(*np.where(p.strict))}
    # Keep all reachable count pairs among maximum-size matchings of each path prefix.
    prior = best = (0, {(0, 0)})
    for i in range(len(p.iv)-1):
        update = best
        if i in edges:
            size = prior[0]+1
            choices = {(a+int(edges[i] > 0), b+int(edges[i] < 0)) for a, b in prior[1]}
            if size >= best[0]:
                update = (size, choices | best[1] if size == best[0] else choices)
        prior, best = best, update
    fractions = [(a/(a+b), a, a+b) for a, b in best[1] if a+b]
    print('disjoint size and raw win bounds', best[0], min(fractions), max(fractions))


def geometry(root, name):
    p = Panel(root, name)
    bounds(p)
    if name == 'home':
        rows = L.load(root)[0]
    else:
        from score import M
        rows = M.load(root)
    by_unit = defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    raw = {u: L.Tag(v).on for u, v in by_unit.items()}
    screen = L.screened(rows, by_unit)
    samples = defaultdict(list)
    for i, j in zip(*np.where(p.strict)):
        a, b = p.iv[p.case[i]], p.iv[p.opp[i, j]]
        unit, start, s = a[:3]
        length = b[2]
        c = cells(raw[unit], start, b[1], s, length, p.sec, 'raw')
        if c is None:
            continue
        assert c[0] == p.x[p.first[i], 4] and c[3] == p.x[p.mate[i, j], 4]
        samples['all'].append(c)
        if length-s >= p.sec:
            samples['disjoint windows'].append(c)
        samples['screen'].append(cells(screen[unit].on, start, b[1], s, length, p.sec, 'screen'))
        samples['buffer'].append(cells(raw[unit], start, b[1], s, length, p.sec, 'buffer'))
        if name == 'may':
            samples[p.date[i]].append(c)
        elif p.date[i] != '02-03-2015':
            samples['without 2 March'].append(c)
    for k, sample in samples.items():
        report(name+' '+k, sample)

def earlier_state(root, observe=cells):
    for fn, digest in [('wearer_join.py', '072d1df5098d46abe1b48eb6a8aeae44e987b2f42b6b4d8d6c8641ea5e41f804'),
                       ('off-beat/score.py', '0f3900ee16adaec02796597ef17388fe23466a6cd9e8baa5efcb3bd47ec049d4'),
                       ('before-joining/score.py', 'f462f7033e5b7e2ebf190e2f317b5db39f1f37b5b7960c83527aa34169bf9b77')]:
        if sha256((EXP/fn).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != digest:
            raise ValueError('Check '+fn)
    spec = spec_from_file_location('state', EXP/'before-joining'/'score.py')
    state = module_from_spec(spec)
    spec.loader.exec_module(state)
    x, first, dates, _, origin, paired, good, _, _ = state.build(root)
    keep = good[first] & (np.add.reduceat(good.astype(int), first) >= 2)
    use = good & np.repeat(keep, np.diff(np.append(first, len(x))))
    first = np.cumsum(use)[first[keep]]-1
    x, dates, origin = x[use], dates[keep], origin[use]
    rival = np.flatnonzero(paired[use])
    case = first[np.searchsorted(first, rival, side='right')-1]
    model = state.sc.Cox(x, first, dates)
    cols = state.OWN+list(range(10, 19))
    eta = np.zeros((len(x), 2))
    for day in sorted(set(dates)):
        test = dates == day
        for k, subset in enumerate((cols, cols+[state.C])):
            _, pred = state.fit(model, subset, ~test, test)
            eta[np.repeat(test, model.size), k] = pred
    a, b = (eta[case]-eta[rival]).T
    diff = a*b < 0
    gate = len(first), len(case), diff.sum(), (diff & (a > 0)).sum()
    print('1810 events pairs disagreements state wins', *gate)
    assert gate == (860, 419, 43, 13)

    rows, dates, flags = state.sc.load(root)
    state.sc.add_roles(root, rows)
    ivs, ctx = state.sc.intervals(rows, dates, flags, state.sc.wearer)
    valid = {v['line'] for v in ivs if v['event']}
    nxt, onset = {}, {}
    for tag, series in ctx.items():
        own = sorted((r for r in series['group'] if r['focal'] == 1),
                     key=lambda r: (r['start'], r['line']))
        for v, w in zip(own, own[1:]):
            if v['line'] in valid:
                nxt[v['line']] = v['end'], w['start']-v['end'], tag
        onset[tag] = state.streams(series['group'])[1]
    samples, strict = [], 0
    for i, j in zip(case, rival):
        if origin[j] not in valid:
            continue
        start, s, tag = nxt[origin[i]]
        other, length, t = nxt[origin[j]]
        assert tag == t and s < length
        strict += 1
        c = observe(onset[tag], start, other, s, length, state.U, '1810')
        if c is not None:
            assert c[0] == (x[i, state.C] > 0) and c[3 if observe == cells else 2] == (x[j, state.C] > 0)
            samples.append(c)
    print('1810 two unequal observed waits', strict)
    if observe == cells:
        report('1810 all', samples)
    return samples


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    geometry(directory, 'home')
    geometry(directory, 'may')
    earlier_state(directory)
