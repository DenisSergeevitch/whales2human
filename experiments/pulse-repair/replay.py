"""T-5018. See README.md for the source versions and invocation."""
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from inputs import inputs, LINES, repaired
from views import evaluate, mapping, recover
from audit import counts, decide, omit, report, pooled, warning, complete
from may import identify, from_sizes


def membership(views):
    calls = Counter(v.flag for v in views)
    print('parts / marks / distinct anchors within parts / clipped marks / duration misses',
          len(views), sum(v.n for v in views), sum(len(v.anchors) for v in views),
          sum(v.clipped for v in views), sum(not v.fits for v in views))
    print('confident / low / abstain', calls['confident'], calls['low'], calls['abstain'])
    for focal in (0, 1):
        role = [v for v in views if v.focal == focal]
        c = Counter((v.flag, v.group) for v in role)
        print('Focal', focal, 'n / confident / low / abstain / paired / small / large',
              len(role), *(sum(k for (x, _), k in c.items() if x == label)
                           for label in ('confident', 'low', 'abstain')),
              sum(v.paired for v in role), sum(v.group == 'small' for v in role),
              sum(v.group == 'large' for v in role))


def change(original, views, affected):
    same = [v for v in views if v.line not in affected]
    assert all(v == original[v.key] for v in same)
    print('identical negative controls', len(same))
    print('line part role / before and after n, distinct peaks, confidence, stratum /',
          'same anchor set, table, audio to .0001 ms')
    def fingerprint(v):
        return (v.n, len(v.anchors), v.flag, v.group)
    def rounded(y):
        return None if y is None else f'{y:.4f}'
    for v in sorted(views, key=lambda w: w.line):
        if v.line in affected:
            u = original[v.key]
            print(v.line, v.part, v.focal, *fingerprint(u), '->', *fingerprint(v),
                  u.anchors == v.anchors, rounded(u.table) == rounded(v.table),
                  rounded(u.audio) == rounded(v.audio))


def compare(left, right):
    for category in ('paired', 'large'):
        def select(views):
            return {(v.clip, v.part) for v in views if v.focal == 0 and
                    (v.paired if category == 'paired' else v.group == category)}
        x, y = select(left), select(right)
        print('channel comparison', category, 'only 1 / both / only 2',
              len(x-y), len(x & y), len(y-x))


def reverse(mapping):
    assert len(mapping) == len(set(mapping.values()))
    return {key: number for number, key in mapping.items()}


def main():
    a = inputs()
    mapper, groups, small = mapping(a)
    original = {i: [a.original[i-2]] for i in LINES}
    base = evaluate(a, mapper, groups, original)
    index = [{v.key: v for v in base[ch]} for ch in (0, 1)]
    assert all(v.fits for v in base[0]) and len(base[0]) == 218
    print('Original, channel 1')
    membership(base[0])
    maps = recover(a, base[0], small)
    assert len(maps) == 3
    print('Cases with different keys', sum(len({m[k] for m in maps}) > 1 for k in maps[0]))
    print('Counts per stratum: paired / archived / decided / table errors / audio errors / halves')
    print('Weighted rates: table / audio / table halves')
    passed = []
    for label, key in zip('ABC', maps, strict=True):
        print('original map', label)
        passed.append(report(decide(a, reverse(key), index[0], base[0])))
    print('All maps reproduce original scores', all(passed))
    if a.may:
        chosen = identify(a, small, base[0], maps)
    else:
        print('Using six published S04 pool sizes. No S04 replay.')
        chosen = from_sizes((61, 90, 33, 121, 17, 39),
                            [v for v in base[0] if v.clip in small], base[0])
        print('Map selected by S04', 'ABC'[maps.index(chosen)])
    if not passed[maps.index(chosen)]:
        raise ValueError('Original replay gate failed with S04. Stop transfer.')
    key = reverse(chosen)
    early_key = {k: n for k, n in key.items() if n < 100}
    first = decide(a, early_key, index[0], [v for v in base[0] if v.clip in small])
    assert f'{float(pooled(first)[0]):.1%}' == '31.6%'
    print('Confirmed-only first sample, before the census', end=' ')
    report(first)
    for name in ('original', 'clicks', 'both', 's01-time'):
        parts = original if name == 'original' else repaired(a, name)
        affected = {i for i in LINES if parts[i] != original[i]}
        panels = base if name == 'original' else evaluate(a, mapper, groups, parts)
        for ch in (0, 1):
            print(f'\n{name} channel {ch+1}')
            membership(panels[ch])
            if affected:
                change(index[ch], panels[ch], affected)
            results = decide(a, key, index[ch], panels[ch])
            if ch == 0:
                report(results, True)
                complete(results)
                omit(results)
                large = [r for r in results if r.view.group == 'large']
                print('Unmapped large parts (line,part)',
                      sorted((r.view.line, r.view.part) for r in large if r.case is None))
                rates = pooled(results)
                stable = (None not in rates and f'{float(rates[2]):.1%}' == '5.6%'
                          and all(r.case is not None for r in large))
                print('Half stable', stable, 'table warning', warning(results))
                if affected:
                    print('Discard all affected readings as a stress test')
                    clean = {k: v for k, v in key.items() if index[0][k].line not in affected}
                    report(decide(a, clean, index[0], panels[ch]))
                print('Other maps, conditional only')
                for label, m in zip('ABC', maps, strict=True):
                    if m != chosen:
                        print(label, end=' ')
                        report(decide(a, reverse(m), index[0], panels[ch]))
            else:
                print('Channel 2 sensitivity only. Sampling weights from channel 1 do not transfer.')
                print('Paired / archived / decided / errors vs archived channel 1 and table halves')
                print(*counts(results))
                agree = [r for r in results if r.view.group == 'agree' and r.result]
                print('Agreement decisions / only table wrong / only audio wrong / both wrong',
                      len(agree), *(sum(r.result[:2] == k for r in agree)
                                    for k in ((1, 0), (0, 1), (1, 1))))
                print('Agreements with any error (clip, case)',
                      sorted((r.view.clip, r.case) for r in agree if any(r.result)))
                print('Large disagreements', *counts([r for r in results if r.view.group == 'large']))
        compare(panels[0], panels[1])


if __name__ == '__main__':
    main()
