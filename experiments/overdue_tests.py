"""Boundary cases for the two #394 implementations. Run without -O."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overdue_return import Call, Forecast, predict, S
from overdue_recount import Mark, recount


def probe(due, age=3*S, lag=S, tie=False):
    # A at 0. B last started at -age. Move its previous start by 1 ns.
    rows = [Call(1, 2, -2*age-due, S//2), Call(2, 1, -2*S, S//2),
            Call(3, 2, -age, S//2), Call(4, 1, 0, 9*S//10),
            Call(5, 3, lag, S//2), Call(6, 2, lag if tie else lag+S, S//2)]
    rows.sort(key=lambda x: x.t)
    r = predict("test", rows, 3, Counter(x.t for x in rows))
    other = [Mark(x.t, x.num, x.role, x.t+x.span) for x in rows]
    same = [f for f, _ in recount("test", other) if f[1] == 4]
    if not S <= lag <= 8*S or tie:
        assert not same and not isinstance(r, Forecast)
        return
    assert len(same) == 1 and r.lines[-1] == same[0][4] == 5
    assert r.y == same[0][5] == 0  # third role, never substitute the later B
    assert r.due == same[0][8] == due
    assert r.changed == same[0][9] == (due < 0)
    assert r.band == same[0][-1] == min(2, age//(3*S))
    assert (r.new == r.count) == (due < 0 or due == 2*S)


for delta in (-1, 0, 1, 2*S):
    probe(delta)
for elapsed in (3*S-1, 6*S-1, 6*S):
    probe(-1, age=elapsed)
for gap in (S-1, 8*S, 8*S+1):
    probe(-1, lag=gap)
probe(-1, tie=True)
print("11 boundary cases passed")
