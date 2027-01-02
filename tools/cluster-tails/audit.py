"""Audit a fixed margin for a resampled ratio of sums."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import load, rational
from screen import evaluate


def report(result, groups):
    print('units', groups, 'observed', result.estimate)
    print('margin', result.margin, 'one-sided budget', result.alpha)
    for name in ('lower', 'upper'):
        tail = getattr(result, name)
        print(name, f'inclusive {float(tail.probability):.10f}',
              f'exactly on boundary {float(tail.equal/tail.total):.10f}')
    print('both tails strictly under budget:', 'yes' if result.inside else 'no')


def machine(result, groups):
    data = {'groups': groups, 'observed': str(result.estimate),
            'margin': str(result.margin), 'alpha': str(result.alpha),
            'inside': result.inside, 'draws': str(result.lower.total)}
    for name in ('lower', 'upper'):
        tail = getattr(result, name)
        data[name] = {'inclusive': str(tail.inclusive), 'equal': str(tail.equal),
                      'probability': str(tail.probability)}
    print(json.dumps(data, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv', type=Path)
    parser.add_argument('--margin', required=True, help='fraction, e.g. 1/25 or 0.04')
    parser.add_argument('--alpha', default='1/40', help='budget per tail')
    parser.add_argument("--json", action="store_true", help="exact counts as strings")
    args = parser.parse_args()
    try:
        rows = load(args.csv)
        result = evaluate(rows, rational(args.margin), rational(args.alpha))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    (machine if args.json else report)(result, len(rows))


if __name__ == '__main__':
    main()
