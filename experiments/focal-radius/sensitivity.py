"""Post hoc extension. Try a common translation and real clock deletions."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

from calibrate import deletions
from lower import score
from sample import B, Q, CLOCK, selected
from verify import verify


def run(root, out=None):
    p, positive = selected(root)
    clocks = [(CLOCK[0], (B+F(15, 100), Q))]+list(deletions(root/'clall.txt'))
    print('delete one distinct maps', len(set(clocks[1:])))
    if out:
        from search import propose
        out.mkdir(exist_ok=False)
    found = {}
    for index, clock in enumerate(clocks, -1):
        name = 'shift' if index == -1 else f'block{index}'
        b, q = clock[1]
        changes = [b-B+(q-Q)*m[0] for _, m in p.marks]
        r, ids = score(p, positive, clock=clock)
        print(name, 'rate_ppm', f'{float(q-1)*10**6:.9f}', 'min_max_change_ms',
              *(f'{float(t):.9f}' for t in (min(changes), max(changes))),
              'lower_m', f'{float(r)/1000:.9f}', ids, flush=True)
        if r > 3000:
            print('excluded')
            continue
        if clock in found:
            print('repeat', found[clock])
            continue
        found[clock] = name
        if out:
            w = propose(p, positive, clock=clock)
            (out/(name+'.json')).write_text(json.dumps(w, separators=(',', ':'))+'\n')
        else:
            w = json.loads(Path(__file__).with_name(name+'.json').read_text())
        assert not w['echo']
        limit = verify(p, positive, w, clock=clock)
        print('compatible' if limit <= 3000 else 'unresolved', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
