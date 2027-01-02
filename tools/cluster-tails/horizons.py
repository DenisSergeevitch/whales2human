"""Run the exact margin diagnostic on both T-5591 panels."""
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from screen import evaluate
from weeks import at, panels


def compute():
    results = {}
    for name, weeks in panels().items():
        for k in range(1, 13):
            results[name, 5*k] = evaluate(at(weeks, k), Fraction(1, 25))
    return results


def shortest(results):
    last = None
    for seconds in range(60, 0, -5):
        if not all(results[name, seconds].inside for name in ('entrance', 'interior')):
            break
        last = seconds
    return last


def table(results):
    lines = ['panel s lower upper lower_equal upper_equal both_under_0.025']
    for (name, seconds), r in sorted(results.items()):
        vals = (r.lower.probability, r.upper.probability,
                Fraction(r.lower.equal, r.lower.total), Fraction(r.upper.equal, r.upper.total))
        lines.append(f'{name} {seconds:2} ' + ' '.join(f'{float(v):.10f}' for v in vals)
                     + ' ' + str(int(r.inside)))
    lines.append(f'both through {shortest(results)} s')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    print(table(compute()), end='')
