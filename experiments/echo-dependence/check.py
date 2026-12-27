"""Post-score recount of the cell table and synthetic boundary checks."""
from fractions import Fraction
from pathlib import Path
from statistics import mean
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import simulate as m


def recount(section):
    lines = section.splitlines()
    cells = [line.split() for line in lines[2:18]]
    assert [(r[0], float(r[1]), int(r[2])) for r in cells] == m.CELLS
    contrasts = []
    for regime, miss, speed, x, y, xy, stable, roll, shift, delta in cells:
        x, y, xy, stable, roll, shift = map(int, (x, y, xy, stable, roll, shift))
        assert 0 <= stable <= xy <= min(x, y) <= max(x, y) <= 64
        assert roll == shift == 0
        # Cross product of the 2 x 2 contingency table.
        d = Fraction(xy*(64-x-y+xy) - (x-xy)*(y-xy), 64**2)
        assert "%.6f" % float(d) == delta
        if regime != "two":
            contrasts.append(d)
    assert len(contrasts) == 12
    assert "%.6f" % float(mean(contrasts)) == lines[18].split()[2].rstrip(",")
    return [sum(int(r[6]) for r in cells if r[0] == regime) for regime in m.REGIMES]


def main():
    assert m.hits([(0, 0)], [(2000, -2000)]) == {0}
    assert m.hits([(0, 0)], [(2001, 0)]) == set()
    assert m.hits([(0, 0), (1, 1)], [(1, 1)]) == {0}
    assert m.match([0, 30000], [0, 0], 0, 30000) == [(0, 0)]
    assert m.gap(358, 2) == 4
    assert m.detect([0], [2_000_000], 1) == []
    assert m.detect([0], [1_999_999], 1) == [(0, 1_999_999)]
    assert not m.distinct((0, 89), (180, 0))
    sections = (HERE / "result.txt").read_text().split("seeds ")[1:]
    counts = list(map(recount, sections))
    assert counts == [[0, 0, 174, 255], [0, 0, 184, 256]]
    print("32 cells and boundary checks passed. Stable totals:", *map(sum, zip(*counts)))


if __name__ == "__main__":
    main()
