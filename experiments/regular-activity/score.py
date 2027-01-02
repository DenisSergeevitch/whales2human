"""Replay the frozen detector and issue-time forecast, including all clock phases."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
import os
import sys

for env in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[env] = '1'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from inputs import ref, load, labels, OFF, PAIRS, TAGS, NOR
from detector import features, learned, rigid, measure, train
import recount as qr
from diagnostics import errors, influence, gaps


def estimate(model, ts, last):
    if model is None:
        return rigid(ts)
    return learned(model.predict_proba(features(ts, np.arange(last//1000+1)))[:, 1] >= .5)


def placed(ranges, offset):
    return [ref.Span(a+offset, b+offset, i, i) for i, (a, b) in enumerate(ranges)]


def patterns(ts, at, radius):
    lo, hi = np.searchsorted(ts, [at-radius, at+radius+1])
    for i in range(lo, min(hi, len(ts)-4)):
        gaps = np.diff(ts[i:i+5])
        if min(gaps) >= 200 and max(gaps) <= 2000:
            yield ts[i], gaps


def shared(a, b, start):
    for first, gaps in patterns(a, start, 2000):
        for _, other in patterns(b, first, 3000):
            if np.all(np.abs(gaps-other) < 2):
                return True
    return False


def prefix(r, model, clicks, full):
    a, b, t = r['a'], r['b'], r['issue_ms']
    q = t-80000
    times, spans = {}, {}
    for k in (a, b):
        off = NOR[k] if k in NOR else OFF[k]
        ts = clicks[k]
        early = ts[:np.searchsorted(ts, t-off, side='right')]
        times[k] = off+early
        spans[k] = placed(estimate(model, early, t-off), off)
    right = spans[b]
    assert ref.own_rc_context(right, [s.start for s in right], q) == tuple(r['h'][4:])

    def risk(seq, shift):
        # Moving the query in the opposite direction preserves span IDs.
        state, prev, nxt = ref.classify_risk(seq, [s.start for s in seq], q-shift)
        return state, prev, nxt.start if nxt else None

    for dx in (-1000, 0, 1000):
        assert risk(spans[a], dx) == risk(full[a], dx)
    expected = risk(spans[a], 0)
    state, prev, start = expected
    assert state == r['sound'] and (q-prev.end)/1000 == r['c'][10]
    if state == 'continued':
        return 'pause'
    unstable = any(risk(spans[a], dx) != expected for dx in (-1000, 1000))
    copied = shared(times[a], times[b], start)
    return ('use', 'unstable', 'shared', 'both')[int(unstable)+2*int(copied)]


def replay(group, pair, source, check_source, fit, check_fit):
    ref.GROUPS[group] = pair
    rows = ref.collect_group(source, group, 0, True)
    issued, scored, _, _ = qr.scan_collect_group(check_source, group, pair, 0, True)
    for ours, other in [(rows['issued'], issued), (rows['scored'], scored)]:
        assert len(ours) == len(other)
        for r, s in zip(ours, other):
            assert all(r[k] == s[k] for k in ('key', 'issue_ms', 'sound', 'h', 'c', 'y'))
    ev = ref.score_rows(rows['scored'], fit)
    if scored:
        check = qr.eval_with_qr(scored, check_fit)
        for z, w in zip(ev, check, strict=True):
            assert z['key'] == w['key']
            assert all(abs(z['p'][m]-w['p'][m]) < 1e-10 for m in ref.MODELS)
    return rows['issued'], ev


def panel(name, groups, spans, pressure, censored, fit, check_fit, clicks, model):
    total, ev = 0, []
    for group, pair in groups.items():
        marks = {k: placed(spans[k], NOR[k] if k in NOR else OFF[k]) for k in pair}
        raw = {k: [(s.start, s.end, i) for i, s in enumerate(marks[k])] for k in pair}
        depth = {k: [(d.start, d.available, d.metres, d.locator, d.exposure_known)
                     for d in pressure[k]] for k in pair}
        issued, scores = replay(group, pair, (marks, pressure, censored),
                                (raw, depth, censored), fit, check_fit)
        flags = {r['key']: prefix(r, model, clicks, marks) for r in issued}
        total += len(issued)
        for z in scores:
            z['flag'] = flags[z['key']]
            m = 'F' if z['flag'] == 'use' else 'C'
            z['p']['G'] = z['p'][m]
            z['losses']['G'] = z['losses'][m]
            ev.append(z)
    print(name, 'prefix checks, missing outcome', total, total-len(ev))
    return ev


def summary(label, ev):
    if not ev:
        print(label, 'empty')
        return {}
    bydate = defaultdict(lambda: defaultdict(list))
    for z in ev:
        a, b = z['row']['a'], z['b']
        bydate[b[:-1]][(a, b)].append(z)

    def loss(m):
        return mean(mean(mean(z['losses'][m] for z in seq) for seq in day.values())
                    for day in bydate.values())

    flags = Counter(z.get('flag', 'use' if z['sound'] == 'restart' else 'pause') for z in ev)
    flip = sum((z['p']['C'] >= .5) != (z['p'].get('G', z['p']['F']) >= .5) for z in ev)
    metrics = {m: loss(m) for m in ref.MODELS}
    metrics['G'] = loss('G') if 'flag' in ev[0] else metrics['F']
    metrics['gain'] = metrics['C']-metrics['G']
    print(label, 'dates/dirs/B', len(bydate), sum(map(len, bydate.values())),
          len({z['key'][1:] for z in ev}), 'use/pause/unstable/shared/both/flip',
          *(flags[k] for k in ('use', 'pause', 'unstable', 'shared', 'both')), flip,
          ' '.join(f'{k}={v:.8f}' for k, v in metrics.items()))
    return dict(metrics, dates=len(bydate), use=flags['use'], pause=flags['pause'], flip=flip)


def measure_decisions(gold, auto):
    def group(ev):
        return {z['key'][1:]: ('R' if z['sound'] == 'restart' else 'P') for z in ev}
    a, b = group(gold), group(auto)
    counts = Counter((a.get(k, '-'), b.get(k, '-')) for k in a.keys() | b.keys())
    print('241 RC x list R/P/-', ' | '.join(' '.join(str(counts[i, j]) for j in 'RP-')
                                          for i in 'RP-'), 'RC restarts used',
          sum(z['flag'] == 'use' and a.get(z['key'][1:]) == 'R' for z in auto))


def pressures(raw, phase):
    return {k: [ref.DepthRow(OFF[k]+100*j, OFF[k]+100*j, float(x[j]), j, True)
                for j in range(10*phase, len(x), 600)] for k, x in raw.items()}


def evaluate(source, other, raw, clicks, spans, model):
    fit = [r for g in ref.COMP_GROUPS for r in ref.collect_group(source, g, 0, True)['scored']]
    check_fit = [r for g in qr.COMP_IDS
                 for r in qr.scan_collect_group(other, g, dict(qr.PAIRS)[g], 0, True)[1]]
    assert len(fit) == len(check_fit) == 36
    _, gold = replay('241', TAGS, source, other, fit, check_fit)
    base = summary('241 annotated (G=F)', gold)
    assert len(gold) == 11 and round(base['gain'], 6) == .024421 and base['use'] == 7
    panels = {}
    for m, runs in spans.items():
        def collect(name, pairs, depth, cut):
            ev = panel(m+' '+name, pairs, runs, depth, cut, fit, check_fit, clicks,
                       model if m == 'learned' else None)
            panels.setdefault(name, {})[m] = ev
            return ev

        auto = collect('241', {'241': TAGS}, source[1], source[2])
        summary(m+' 241', auto)
        measure_decisions(gold, auto)
        stress = []
        for phase in (0, 15, 30, 45):
            name = 'Dominica'+str(phase)
            ev = collect(name, PAIRS, pressures(raw, phase), {k: [] for k in OFF})
            result = summary(m+' '+name, ev)
            if phase:
                stress.append(result)
                continue
            primary = result
            for day in sorted({k[:-1] for k in OFF}):
                summary(m+' '+day, [z for z in ev if z['b'][:-1] == day])
                stress.append(summary(m+' drop '+day, [z for z in ev if z['b'][:-1] != day]))
            bad = {'sw14_119b', 'sw15_078c'}
            stress.append(summary(m+' omit suspect tags',
                                  [z for z in ev if bad.isdisjoint([z['row']['a'], z['b']])]))
        r = primary
        passed = bool(r and min(r['use'], r['pause']) >= 10 and r['flip'] >= 5 and
                      r['dates'] >= 3 and r['gain'] >= .005 and r['G'] <= r['F'] and
                      all(r['G'] < r[k] for k in ('H', 'U', 'mirror', 'persistence'))
                      and all(s.get('gain', 0) > 0 for s in stress))
        print(m, 'forecast candidate', passed)
    for name, pair in panels.items():
        shared_keys = set.intersection(*({z['key'] for z in v} for v in pair.values()))
        for m, ev in pair.items():
            summary(m+' common '+name, [z for z in ev if z['key'] in shared_keys])


    influence(panels)


def main(folder):
    assert __debug__, 'run without -O'
    rc = labels()
    raw, lists = load(folder, rc)
    clicks = {k: np.asarray(ts, dtype=np.int64) for k, ts in lists.items()}
    tags = sorted(rc.keys() & clicks.keys())
    earlier = [k for k in tags if int(k[2:4]) <= 16]
    later = [k for k in tags if int(k[2:4]) in (17, 19)]
    assert len(tags) == len(earlier)+len(later) and set(TAGS) <= set(later)
    print('no list', *sorted(rc.keys()-clicks.keys()))
    model = train(earlier, rc, clicks)
    source, _ = ref.load_sources(folder/'Supplementary_data.Rdata')
    other, _ = qr.load_all_inputs(folder/'Supplementary_data.Rdata')
    end = {k: len(v)*100 for k, v in raw.items()}
    end.update({k: source[1][k][-1].available-NOR[k] for k in TAGS})
    spans = {'rigid': {}, 'learned': {}}
    for k in later+list(OFF):
        ts = clicks[k]
        spans['rigid'][k] = rigid(ts)
        spans['learned'][k] = estimate(model, ts, max(end.get(k, 0), ts[-1])+21000)
    measure(later, rc, clicks, spans)
    print('Paired forecasts')
    evaluate(source, other, raw, clicks, spans, model)
    errors(later, rc, clicks, spans)
    gaps(later, rc, clicks, spans['learned'])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
