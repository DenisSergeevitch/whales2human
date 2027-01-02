"""Refit with matched support and movement measured before the restart interval."""
from bisect import bisect_right
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from specificity import allocations, compare, parent, show
from check import check_masks, qr


def paired(data, group, shift):
    """Retrofit features for already eligible decisions only."""
    original = parent.collect_group(data, group, shift)['scored']
    tags = parent.GROUPS[group]
    clock = {tags[0]: 0, tags[1]: shift*1000}
    lower = max(data[1][tag][0].start + clock[tag] for tag in tags) + 180000
    current, prior = [], []
    for r in original:
        b = r['b']
        raw = data[1][b]
        q = r['issue_ms'] - clock[b] - 80000
        last = bisect_right([v.available for v in raw], q) - 1
        assert last >= 0 and 0 <= q - raw[last].available < 60000
        hist = parent.build_depth_history(raw[:last+1], last, lower-clock[b])
        if hist is None:
            continue
        assert abs(
            hist[0] - (r['h'][0]-r['h'][1]-r['h'][2])) < 1e-8
        h = hist + r['h'][4:]
        c = h + r['c'][6:11] + [r['c'][6]-hist[0]]
        current.append(r)
        prior.append(dict(r, h=h, c=c))
    print('support', group, 'shift', shift, 'retained', len(current), 'of', len(original))
    return current, prior


def scan(data, group, shift):
    """Independent scan on the second decoder's time line."""
    tags = dict(qr.PAIRS)[group]
    selected = qr.scan_collect_group(data, group, tags, shift, False)[1]
    streams = {}
    for tag, offset in zip(tags, (0, shift*1000)):
        streams[tag] = [(start+offset, end+offset, depth, row, known)
                        for start, end, depth, row, known in data[1][tag]]
    floor = max(s[0][0] for s in streams.values()) + 180000
    same, earlier = [], []
    for r in selected:
        past = qr.scan_past(streams[r['b']], r['issue_ms']-80000, floor)
        if past is None:
            continue
        fields = r['c'].copy()
        fields[:4] = past[0]
        fields[-1] = fields[6] - fields[0]
        same.append(r)
        earlier.append(dict(r, h=fields[:6], c=fields))
    return same, earlier


def cross(fits):
    """Post-score diagnostic. Keep risks fixed while changing allocation strata."""
    current, prior = fits
    signs = {v['key']: (parent.sign(v['row']['h'][1]), parent.sign(w['row']['h'][1]))
             for v, w in zip(current, prior, strict=True) if v['key'] == w['key']}
    assert len(signs) == len(current)
    print('B step sign changes', sum(a != b for a, b in signs.values()))
    for name, ev in zip(('current', 'prior'), fits):
        weights = parent.row_weights(ev)
        for label, ix in [('current', (0,)), ('prior', (1,)), ('joint', (0, 1))]:
            entries = []
            for z in ev:
                key = (z['b'], z['direction'], *(signs[z['key']][i] for i in ix))
                change = weights[z['key']]*(z['losses']['C']-z['losses']['U'])
                entries.append((key, z['sound']=='restart', change))
            show(f'forecast={name} match={label}', allocations(entries))
        blocks = [z['row']['issue_ms']//1800000 for z in ev]
        for j, block in enumerate(sorted(set(blocks)), 1):
            keep = [z for z, k in zip(ev, blocks) if k != block]
            if len({z['b'] for z in keep}) < 2:
                print(name, 'omit', j, 'abstain')
                continue
            show(f'{name} omit={j}', compare(keep, 3))


def trial(path):
    data, _ = parent.load_sources(path)
    other, _ = qr.load_all_inputs(path)

    def inputs(group, shift=0):
        a, b = paired(data, group, shift), scan(other, group, shift)
        for v, w in zip(a, b):
            assert {r['key']: r['c'] for r in v} == {r['key']: r['c'] for r in w}
        return a, b

    sets = [inputs(g) for g in ('182', '186', '259')]
    gains = []
    for shift in (0, -1, 1, -20, 20):
        target = inputs('241', shift)
        fits = []
        for mode, name in enumerate(('current', 'prior')):
            train = [[r for group in sets for r in group[d][mode]] for d in (0, 1)]
            test = target[0][mode]
            restarts = sum(r['sound'] == 'restart' for r in test)
            if not train[0] or len({r['b'] for r in test}) < 2 or not 0 < restarts < len(test):
                print(name, 'abstain')
                continue
            ev = parent.score_rows(test, train[0])
            fits.append(ev)
            ref = qr.eval_with_qr(target[1][mode], train[1])
            probs = {z['key']: z['p'] for z in ref}
            for z in ev:
                for m in ('C', 'F', 'U'):
                    assert abs(z['p'][m] - probs[z['key']][m]) < 1e-10
            loss = parent.weighted_losses(ev)
            conflicts = sum((z['p']['C']>=.5) != (z['p']['F']>=.5) for z in ev)
            print(name, 'restarts', restarts, 'conflicts', conflicts,
                  ' '.join(f'{m}={loss[m]:.9f}' for m in ('C', 'F', 'U')),
                  f"C-U={loss['C']-loss['U']:+.9f}")
            result = compare(ev, 3)
            check_masks(ref, ' '.join(f'{k}={v}' for k, v in result.items()))
            show('  both signs', result)
            if abs(shift) <= 1:
                gains.append(result['actual'])
        if shift == 0 and len(fits) == 2:
            cross(fits)
    print('positive at 0 and +/-1 s', len(gains) == 6 and min(gains) > 0)
    print('Independent feature joins, QR forecasts and allocation counts agree.')


if __name__ == '__main__':
    trial(Path(sys.argv[1]))
