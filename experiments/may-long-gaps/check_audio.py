"""Check candidate locations with the independent B transitions and exact clocks."""
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import candidates
from check_all import panel


def run(root):
    waits, edges = panel(root, True, False)
    found = candidates(root, {x['unit'] for x in waits})
    for label, rows in [('focus', edges), ('long', [x for x in waits if x['size'] >= 4])]:
        for accepted in (True, False):
            for wide in (False, True):
                hits = []
                for key, items in found.items():
                    for start, ok in items:
                        if accepted and not ok:
                            continue
                        for i, x in enumerate(rows):
                            if x['unit'] != key or x['H']:
                                continue
                            lag = x['key'].end+x['size']-start
                            take = (-Fraction(3, 100) <= lag <= Fraction(103, 100)
                                    if wide else 0 <= lag < 1)
                            if take:
                                hits.append(i)
                print(label, 'accepted-only', accepted, 'wide', wide,
                      'edges, distinct', len(set(hits)), len({rows[i]['key'] for i in hits}))
                assert len(set(hits)) == (0 if label == 'focus' else 1)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
