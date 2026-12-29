"""Keep the first and last surviving marks themselves fixed in time."""
from dataclasses import replace
from fractions import Fraction as Q
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tiny
from combine import Panel, critical
from roster import Roster


def run(blocks):
    panel = Panel(blocks, Q(1, 5))
    k = panel.threshold(panel.e)
    assert 0 < k <= panel.m
    print('N E M threshold', sum(map(len, blocks)), panel.e, panel.m, k)
    for m in (k-1, k, panel.m):
        z = panel.attain(panel.e, m)
        print('Witness E m S U excess', z.errors, z.misses, z.s,
              f'{float(z.u):.7f}', f'{float(z.excess):.7f}')
    edge, at, above = critical(blocks)
    print('Delay boundary in seconds', edge, f'{float(edge):.7f}',
          'minimum at and immediately above', f'{float(at.excess):.7f}',
          f'{float(above.excess):.7f}')


def main(source, tools='tools'):
    tiny.test(fixed=True)
    r = Roster(source, tools)
    full = [replace(b, fixed=True) for b in r.panel()]
    run(full)
    run([b for b in full if b.rank != r.days.index(r.largest)+1])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with checks enabled')
    main(*sys.argv[1:])
