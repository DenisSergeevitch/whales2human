"""Additional necessary test. Every listed click, no external clock fit."""
from collections import defaultdict
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import clicks
import witness as w


def check(path, tools):
    table = defaultdict(list)
    for r in w.data(path, 'S19A'):
        table[r['Tag']].append(r)

    def resolve(s):
        (tag,) = [t for t in table if t.endswith(s)]
        return tag

    primaries = set()
    for r in w.data(tools / 'encounters.csv', 'encounters.csv'):
        tags = [resolve(x.split(':')[1]) for x in r['views'].split() if x.startswith('S19A:')]
        if tags:
            primaries.add(tags[0])
    cuts = {}
    for r in w.data(tools / 'known-faults.csv', 'known-faults.csv'):
        if r['id'] == 's06-skipped-seconds':
            times = re.findall(r'\bat ([\d,]+) s', r['fault'])
            for k, s in zip(r['recordings'].split(), times, strict=True):
                cuts[resolve(k[-4:])] = D(s.replace(',', ''))
    assert len(cuts) == 2

    panel = w.inputs(path, tools)
    views, _, _ = panel
    for triples, mid, _, _, _, tags in clicks.cases(panel):
        third, = [v for v in views if any(m is mid for m in views[v])]
        roles = {}
        marks = defaultdict(list)
        missing = 0
        for tag in (*tags, third):
            for r in table[tag]:
                start = D(r['TsTo'])
                roles[tag, start] = D(r['Focal']) if r['Focal'] else None
                n = D(r['nClicks'] or '0')
                if n != int(n) or not 1 <= n <= 41:
                    missing += 1
                    continue
                gaps = [r[f'ICI{i}'] for i in range(1, int(n))]
                if not all(gaps):
                    missing += 1
                    continue
                if tag != third or start != mid.start:
                    marks[tag].extend(accumulate(map(D, gaps), initial=start))

        print('Rows with incomplete click count or required ICI', missing)
        assert not missing
        middle = [mid.start+x for x in mid.clicks]
        shared = sum(any(abs(t-x) <= D('.005') for t in marks[third]) for x in middle)
        print('Interior clicks within 5 ms on another C row', shared)
        question, crossing = 0, 0
        needed = []
        compatible = 0
        for tag, left, right in zip((*tags, third), *triples):
            crossing += tag in cuts and left.start <= cuts[tag] <= right.start
            if tag == third:
                continue
            question += (tag in primaries and roles[tag, left.start] in (0, 1)
                         and roles[tag, right.start] in (0, 1))
            shifts = (triples[0][2].start-left.start, triples[1][2].start-right.start)
            for x in middle:
                bound = min(max(abs(x - y - d) for d in shifts) / 2 for y in marks[tag])
                needed.append(bound)
                compatible += bound <= D('.2')
                # Equivalent test through intersection of the three allowed offset ranges.
                assert (bound <= D('.2')) == any(
                    w.spread([*shifts, x-y]) <= D('.4') for y in marks[tag])
        print('Interior-click/recorder tests', len(needed), 'compatible', compatible)
        print('Smallest necessary radius across marks and both lists, ms (floor)',
              int(1000*min(needed)))
        print('First-view adjacent questions', question)
        print('Queried time spans crossing a listed skipped-second boundary', crossing)


if __name__ == '__main__':
    folder = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'tools'
    check(sys.argv[1], folder)
