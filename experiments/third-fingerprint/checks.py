"""Follow-up checks on measured support and within-recorder splits."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

CUT = F('.10')
BAND = F('.05')


def supported(v):
    center = run.median(v)
    return sum(abs(x-center) <= BAND for x in v)


def extra(rows, by_tag, a, b):
    lo = min(rows[i].times[0] for i in (a, b))
    hi = max(rows[i].times[-1] for i in (a, b))
    return [i for i in by_tag[rows[a].tag] if i not in (a, b)
            and max(lo, rows[i].times[0]) < min(hi, rows[i].times[-1])]


def from_one_tag(rows, by_tag, near, v, p):
    def usable(i):
        return [(j, rows[i].times[j], rows[i].pulse[j])
                for j in run.positions(i, rows[i], near, 'main') if rows[i].pulse[j] is not None]

    def clean(i):
        t = rows[i].times
        return (all(near.get((u, i), 2*run.MS) > run.MS for u in t)
                and all(b-a >= 15*run.MS for a, b in zip(t, t[1:])))

    def margin(parts, trim=False):
        if trim:
            parts = [s[1:-1] for s in parts]
        return min(s[-1][1] for s in parts) - max(s[0][1] for s in parts)

    blocks = defaultdict(list)
    for i, r in rows.items():
        blocks[r.block].append(i)
    pairs = measured = 0
    cases = []
    for a, r in rows.items():
        for b in blocks[r.block]:
            if a == b or run.overlap(rows, (a, b)) <= 0 or not p[a] or not p[b]:
                continue
            pairs += 1
            if len(v[a]) < 6:
                continue
            marks = usable(a)
            parts = [[m for m in marks if m[0] % 2 == side] for side in (0, 1)] + [usable(b)]
            if min(map(len, parts)) < 3:
                continue
            measured += 1
            if margin(parts) <= 0:
                continue
            values = [[x for j, t, x in s] for s in parts]
            profiles = [run.profile(s) for s in values]
            full, worst = run.gaps(range(3), profiles)
            strict = clean(a) and clean(b) and not extra(rows, by_tag, a, b)
            counts = list(map(supported, values))
            cases.append((a, b, full, worst, min(counts) >= 3, margin(parts, True) > 0, strict))
            if worst > CUT:
                shared = [sum(near.get((u, i), 2*run.MS) <= run.MS for u in rows[i].times)
                          for i in (a, b)]
                print('split pass', r.tag, a, b, 'shared', shared,
                      'ms', margin(parts)/run.MS, margin(parts, True)/run.MS,
                      'medians', run.fmt(x.value for x in profiles), 'counts', counts, 'strict', strict)
    print('ordered measured pairs, split measurable, triple spans', pairs, measured, len(cases))

    def show(label, subset):
        passed = [c for c in subset if c[3] > CUT]
        best = min(subset, key=lambda x: (-x[3], x[0], x[1]), default=None)
        print('split', label, len(subset), sum(c[2] > CUT for c in subset), len(passed),
              sum(c[4] for c in passed), 'widest', (best[:2], run.fmt(best[2:4])) if best else None)

    show('all', cases)
    show('trimmed', [c for c in cases if c[5]])
    show('isolated', [c for c in cases if c[6]])
    show('both', [c for c in cases if c[5] and c[6]])
    for tag in ('sw061b', 'sw078a'):
        show(tag, [c for c in cases if rows[c[0]].tag == tag])
    def day(c):
        return rows[c[0]].tag[2:5]
    for d, group in groupby(sorted(cases, key=day), day):
        show(d, list(group))


def trace(rows, by_tag, near, rates, p, counts, groups):
    for ids in [*run.TARGETS, (363, 364, 365), (1361, 1363, 1364)]:
        def margin(mode):
            spans = [[rows[i].times[j] for j in run.positions(i, rows[i], near, mode)] for i in ids]
            if min(map(len, spans)) < 2:
                return None
            return (min(s[-1] for s in spans) - max(s[0] for s in spans))/run.MS

        first = min(ids, key=lambda i: rows[i].times[0])
        last = max(ids, key=lambda i: rows[i].times[-1])
        others = sorted(set(extra(rows, by_tag, first, last)) - set(ids))
        shared = [sum(near.get((t, i), 2*run.MS) <= run.MS for t in rows[i].times) for i in ids]
        print('trace', ids, run.overlap(rows, ids)/run.MS, margin('main'), margin('interior'),
              'extra', others, 'shared', shared)
        for mode in run.MODES[:-1]:
            q = {i: run.profile(run.readings(i, rows[i], near, rates, mode)) for i in ids}
            print('profile', ids[0], mode, [float(q[i].value) if q[i] else None for i in ids],
                  run.fmt(run.gaps(ids, q)))
        for i in ids:
            if p[i].value <= F('2.72'):
                dist, j = min((abs(2*p[i].value - p[j].value), j) for j in ids if i != j)
                print('double', i, j, run.fmt([dist]))

    # Require six separate supporting series, including across receivers.
    links = {frozenset((x.a, x.b)) for x in run.links(rows)}
    values = {i: run.readings(i, r, near, rates, 'main') for i, r in rows.items()}

    def choose(sides, picked=()):
        if not sides:
            return picked
        for line in sides[0]:
            if all(j != line and frozenset((line, j)) not in links for j in picked):
                witness = choose(sides[1:], picked + (line,))
                if witness:
                    return witness
        return None

    def test(label, ids, original):
        if min(counts[i] for i in ids) < 3 or run.gaps(ids, p)[1] <= CUT:
            return
        sides = []
        for i in ids:
            block = rows[i].block
            members = [rows[j] for j in original if rows[j].block == block]
            lo, hi = min(r.times[0] for r in members), max(r.times[-1] for r in members)
            left, right = [], []
            for j in by_tag[block[0]]:
                if rows[j].block != block or not p[j] or abs(p[i].value-p[j].value) > BAND:
                    continue
                if sum(abs(x-p[i].value) <= BAND for x in values[j]) < 3:
                    continue
                if 0 < lo-rows[j].times[-1] <= 30*10**7:
                    left.append(j)
                if 0 < rows[j].times[0]-hi <= 30*10**7:
                    right.append(j)
            sides.extend([left, right])
        print('flanks', label, ids, list(map(len, sides)), choose(sides))

    for ids in run.triples(rows):
        test('raw', ids, ids)
    for g in groups:
        for k in range(4):
            test('control', run.omit(g, k), g)


def report(rows, near, rates):
    by_tag = defaultdict(list)
    for i, r in rows.items():
        by_tag[r.tag].append(i)
    v = {i: run.readings(i, r, near, rates, 'main') for i, r in rows.items()}
    p = {i: run.profile(t) for i, t in v.items()}
    counts = {i: supported(v[i]) if p[i] else 0 for i in rows}
    groups = dict(run.controls(rows, run.links(rows)))
    hard = [g for g in groups if groups[g] and all(p[i] and min(v[i]) > F('2.72') for i in g)
            and not any(extra(rows, by_tag, *g[k::2]) for k in (0, 1))]
    passing = [ids for ids in run.TARGETS if run.gaps(ids, p)[1] > CUT]
    threshold = run.gaps(passing[0], p)[1]
    for ids in run.TARGETS:
        print('support', ids, [counts[i] for i in ids], 'nearest ms',
              run.fmt(min(abs(x-p[i].value) for x in v[i]) for i in ids))
    for label, cases in [('targets', run.TARGETS), ('raw', list(run.triples(rows))),
                         ('controls', [run.omit(g, k) for g in groups for k in range(4)]),
                         ('strict', [run.omit(g, k) for g in hard for k in range(4)])]:
        scores = {ids: run.gaps(ids, p)[1] for ids in cases if all(p[i] for i in ids)}
        good = [ids for ids, w in scores.items() if w > CUT]
        supported_passes = [ids for ids in good if min(counts[i] for i in ids) >= 3]
        print('support check', label, len(cases), len(scores), len(good), len(supported_passes),
              'at least target', sum(w >= threshold for w in scores.values()),
              'maximum', run.fmt([max(scores.values())]) if scores else '-')
        if label == 'raw':
            for ids in good:
                print('raw pass', ids, [counts[i] for i in ids], run.repeats(ids, rows, p))
        if label in ('controls', 'strict'):
            print('supported', label, supported_passes)
    for g in ((2168, 2455, 2169, 2456), (2045, 2330, 2046, 2331)):
        print('example', g, groups[g], 'extra rows', [extra(rows, by_tag, *g[k::2]) for k in (0, 1)],
              'medians', run.fmt(p[i].value for i in g), 'support', [counts[i] for i in g])
        for a, b in (g[:2], g[2:]):
            x, y = rows[a].times, rows[b].times
            assert len(x) == len(y)
            delta = max(abs((t-u)-(s-vv)) for t, u, s, vv in zip(x[1:], x, y[1:], y))
            print('pair', a, b, 'clicks', len(x), 'max gap discrepancy ms', delta/run.MS)
    from_one_tag(rows, by_tag, near, v, p)
    trace(rows, by_tag, near, rates, p, counts, groups)


if __name__ == '__main__':
    report(*run.read(Path(sys.argv[1])))
