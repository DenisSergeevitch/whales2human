"""Recover the previous local comparison with the S19A vocabulary and literal REC."""
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import fmean
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze
import screen


def recover(root):
    with TemporaryDirectory() as tmp:
        marks, pairs, _ = screen.load(root, Path(tmp), expand=False)
    runs, _ = screen.segments(marks, pairs, False)
    priors, blocks, _ = analyze.arrange(runs, {})
    edges = analyze.events(blocks, [[m.kind for m in r] for r in blocks])
    scored = analyze.score(edges, priors, sorted(screen.ALPHABET), detail=True)
    assert sum(map(len, runs)) == 489 and len(edges) == 40
    assert sum(x != y for _, _, x, y, *_ in edges) == 6
    assert len(scored) == 13 and all(r['old'] == r['observed'] == '1+1+3' for r in scored)
    # Every turn of these two wearers is uniform, so all within-turn shuffles tie.
    names = {r['wearer'] for r in scored}
    assert all(len({m.kind for m in block}) == 1 for block in blocks if block[0].name in names)
    # Earlier ordinal used G again as prior. Rebuild its saving directly.
    days = {}
    for r in scored:
        same = Counter(y for _, b, x, y, band, later in edges
                       if b.name == r['wearer'] and b.day < r['date'] and x == r['old']
                       and band == (r['gap'] > 1) + (r['gap'] > 2) and later == r['later'])
        q = (same[r['observed']] + 4 * 2**-r['G']) / (4 + same.total())
        days.setdefault(r['date'], []).append(r['G'] + math.log2(q))
    order = analyze.contrasts(scored)['AB']
    pos = fmean(fmean(v) for v in days.values())
    assert abs(order - .4182078860722166) < 1e-12 and abs(pos - .04800509452377434) < 1e-12
    print('Earlier benchmark: 489 calls, 40 pairs, 13 scored, zero changes.', order, pos)


if __name__ == '__main__':
    recover(Path(sys.argv[1]))
