"""Apply a three-dimensional check after each surviving T-4006 assignment."""
from collections import Counter
import csv
from hashlib import sha256
import io
from pathlib import Path
import sys

from direction import direction

PINS = {
    'score.py': '37a902b29d4db1c50b3d9a0389b77afb2663b0ecff7c939511888cbcc1f12090',
    'bound.py': '998466db359618aefa6d9a4fe61f335e1a456dcdc84922a08f1245755104bd10',
    'rays.py': '6889a5bf09f1aecb46a52763aa5c6f4656c0f073ffe79dc9ea7409134af5b33d',
    'sync.py': 'c9b835dc9b1c1e6c45c1bb33850aaac37bc1c462d01e50358360f542d367cebb',
    'clocks.py': 'c62523b1f3a7cb8d8c2fef9d0b83617effd31bb344378ad7d6c942f994509371',
    'proofs.tsv': '11313862d9d42169aff073cbfa9196eaa4ac277dba9b84a397a543c5b5dcb672'
}


def load(old, run):
    src = old/'experiments'/'buoy-pairs'
    for name, pin in PINS.items():
        path = (run if name.endswith('.tsv') else src)/name
        data = path.read_bytes().replace(b'\r\n', b'\n')
        if sha256(data).hexdigest() != pin:
            raise ValueError(f'Check version of {name}')
        if name == 'proofs.tsv':
            previous = list(csv.DictReader(io.StringIO(data.decode()), delimiter='\t'))
    sys.path.insert(0, str(src.resolve()))
    import clocks
    pairs = list(clocks.panel(run))
    assert len(pairs) == len(previous) == 108
    for (p, *_), row in zip(pairs, previous):
        assert (p.group[0], *p.lines) == (row['table'], int(row['first']), int(row['second']))
    return clocks, list(zip(pairs, previous))


def method(clocks, check=direction):
    class Extended(clocks.Test):
        def joint(self, group):
            if not super().joint(group):
                return False
            return check(self.rays, group)
    return Extended


def summary(records):
    old = sum(a != 'open' for day, group, a, b, separate in records)
    veto = sum(b != 'open' for day, group, a, b, separate in records)
    new = [r for r in records if r[2] == 'open' and r[3] != 'open']
    groups = len({r[1] for r in records})
    return (len(records), old, veto, len(new), sum(r[4] for r in new),
            groups, len({r[1] for r in new}))


def run(old, run, controls=True):
    clocks, pairs = load(old, run)
    Test = method(clocks)
    counts = Counter()
    for setting in ('published', 'wide'):
        results = []
        params = clocks.SETTINGS[setting]
        for (pair, marks, _, nominal, motion), previous in pairs:
            test = Test(nominal)
            if setting == 'published' and controls:
                counts.update(clocks.controls(test, nominal, pair.group[-1]))
            before = clocks.Test(nominal).solve(marks, motion, **params)
            if setting == 'published':
                assert before == previous['test']
            after = test.solve(marks, motion, **params)
            if previous['stationary'] != '-':
                assert after == 'open'
            group = (pair.group, tuple(sorted(pair.tracks)))
            results.append((pair.group[2], group, before, after, previous['distinct'] != '-'))
        print(setting, 'n baseline total new new-with-distinct groups affected-groups')
        print('all', *summary(results))
        histogram = Counter(summary([r for r in results if r[1] == key])[:5]
                            for key in {r[1] for r in results})
        print('anonymized track pairs (n,baseline,total,new,new-with-distinct), frequency')
        for values, n in sorted(histogram.items()):
            print(values, n)
        for day in sorted({r[0] for r in results}):
            on_day = summary([r for r in results if r[0] == day])
            rest = summary([r for r in results if r[0] != day])
            print(day, *on_day, 'elsewhere', *rest)
    if controls:
        assert all(counts[k, 'open'] == 108 for k in ('moving', 'image', 'split'))
        print('controls', sorted(counts.items()))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]))
