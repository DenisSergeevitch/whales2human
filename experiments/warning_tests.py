"""Synthetic clock boundaries and abstentions. Run without -O."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import warning_clock as clock
import warning_expiry as primary
import warning_recount as audit

S, MS = 10**9, 10**6


def probe(d, expected, wait=250*MS, gap=300*MS, unclear=False, extra=False, age=3*S):
    now = 10*MS
    last = -age
    period = now+d-last
    points = [(last-period, 1), (last, 1), (0, 2), (now+wait, 1)]
    if unclear:
        points.extend([(now+wait+2*MS, 3), (now+wait+S, 1)])
    if extra:
        points.append((-10*MS, 2))
    data = []
    other = []
    for line, (t, role) in enumerate(points, 2):
        marks = (t, t+gap) if t == 0 else (t,)
        data.append(primary.Call("test", "r", line, line, role == 1, True, marks))
        other.append(audit.Series(line, line, role, True, t, marks))
    a = [r for _, r in primary.select("test", data, Counter()) if r.a.line == 4]
    b = [r for _, _, r in audit.trials("test", {"r": other}, Counter()) if r[1] == 4]
    assert len(a) == len(b) == int(bool(expected))
    if expected:
        assert a[0].group == b[0][7] == expected and a[0].due == b[0][5] == d
        assert a[0].early == b[0][8] == int(now+wait < gap)
        assert a[0].soon == b[0][9] == int(wait <= 250*MS)


probe(-1, "E")
probe(0, "U")
probe(250*MS, "U", wait=250*MS+1)
probe(250*MS+1, "L")
probe(0, "U", wait=6*S)
probe(0, "", wait=6*S+1)
probe(-1, "", gap=260*MS)  # target tied with click two
probe(-1, "E", gap=258*MS-1)
probe(-1, "", gap=10*MS)
probe(0, "", extra=True)
probe(0, "", unclear=True)  # no substitution of the later wearer
probe(-10*MS, "E", age=8*S)  # eight seconds at onset, ten ms older at decision
probe(-10*MS-1, "", age=8*S+1)
probe(0, "U", gap=10*MS+1)
assert clock.support([-1, 0, 1, 250*MS, 250*MS+1, 6*S, 6*S+1], 250*MS) == (4, 2, 1)
assert clock.support([0, 6*S+1], 100*MS) == (0, 0, 0)
series = [primary.Call("test", "r", i, i, True, True, (t,))
          for i, t in enumerate((0, S, 9*S, 10*S))]
assert list(clock.intervals("test", series, set())) == [(S, 8*S), (8*S, S)]
assert not list(clock.intervals("test", series, {1}))  # no bridging
mark = primary.Call("test", "other", 4, 4, False, True, (S+2*MS,))
assert not list(clock.intervals("test", series+[mark], set()))
print("19 synthetic cases passed")
