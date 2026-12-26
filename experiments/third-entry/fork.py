"""Post hoc inspection of the two strict FORK examples. Relative delays only."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import Archive, FORK, S
from links import views


def run(root):
    d = Archive(root)
    with redirect_stdout(StringIO()):
        idx = views(d)
    for c in d.cases():
        if c.who != FORK or c.arm != "first":
            continue
        rr = d.blocks[c.block]
        t = c.now.start
        before = [r for r in rr if r.start < t]
        if any(r.focal is None for r in before) or len({d.slot(r) for r in before if r.focal == 0}) != 1:
            continue
        until = next(r for r in rr if r.start > t and r.focal == 1)
        intervening = [r for r in rr if t < r.start < until.start]
        assert all(r.focal == 0 for r in intervening)
        print(c.date, "last B remaining ms, next B delay s, intervening slots")
        print(round((c.b.end-t)*1000/S), round((until.start-t)/S, 3),
              ["earlier" if d.slot(r) == d.slot(c.a) else
               "entrant" if d.slot(r) == d.slot(c.now) else "other" for r in intervening])
        close = [(i+1, j+1, round(abs(a-b)*1000000/S, 2))
                 for i, a in enumerate(c.now.clicks) for j, b in enumerate(c.b.clicks)
                 if abs(a-b) <= S//1000]
        delta = abs(d.pulse(c.now)-d.pulse(c.b))
        print("entrant and B click ranks within 1 ms, separation us", close)
        print("absolute median IPI difference to B (ms)", float(delta), d.distance(c))
        for label in ("base", "strict"):
            def matches(r):
                return sorted((tag, d.slot(m)) for tag, m in idx[label][r.line].items())
            print(label, "prior B, returning B", matches(c.b), matches(until))
            if label == "base" and c.now.tag == "sw078a":
                other = [idx[label][r.line]["sw078c"] for r in (c.b, until)]
                assert d.block(other[0]) == d.block(other[1])
                print("same two links as T-158",
                      [(r.line, m.line) for r, m in zip((c.b, until), other)] ==
                      [(1350, 1478), (1353, 1480)])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
