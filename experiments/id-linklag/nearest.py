"""Post-result closest-time choice on the close queries only."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import runpy
import sys

source = runpy.run_path(str(Path(__file__).with_name('near.py')))


def residual(a, b):
    origin, base, ppm = map(Decimal, source['clock'][a.tag[:-1]])
    x, y = map(source['elapsed'], (a, b))
    return abs((x-y)-(base+ppm*(x-origin)/1000000))


def pick(offers):
    return min(offers, key=offers.get) if offers and list(offers.values()).count(min(offers.values())) == 1 else None


def main(path):
    rows, refs = source['catalog'](path)
    print('tag side close nearest_correct other abstain absent_other absent_abstain both nearest_only four_only neither')
    for day in source['clock']:
        tags = [[i for i, r in rows.items() if r.tag == day+s] for s in 'ab']
        for side in (0, 1):
            totals = Counter()
            for e in sorted(refs):
                if e[0] not in tags[0]:
                    continue
                q, owner = e[side], e[1-side]
                offers, four = {}, set()
                for j in tags[1-side]:
                    a, b = (rows[j], rows[q]) if side else (rows[q], rows[j])
                    d = residual(a, b)
                    if d <= Decimal('.100'):
                        offers[j] = d
                        if source['rhythm'](a, b):
                            four.add(j)
                if not set(offers)-{owner}:
                    continue
                answer = pick(offers)
                right, kept = answer == owner, four == {owner}
                offers.pop(owner, None)
                withheld = pick(offers) is None
                totals.update(dict(enumerate((1, right, answer is not None and not right,
                    answer is None, not withheld, withheld, right and kept, right and not kept,
                    kept and not right, not right and not kept))))
            print(day, 'AB'[side], *(totals[i] for i in range(10)))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
