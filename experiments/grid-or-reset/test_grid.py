import runpy
from pathlib import Path

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name("grid.py")))
Call = m["api"]["Call"]


def call(i, ms, role, intervals=(200000,)):
    return Call("sw000a_one", i, round(ms * 1000), role, intervals, sum(intervals))


def clip():
    return [
        call(1, 0, 1),
        call(2, 1000, 2),
        call(3, 4000, 1),
        call(4, 5000, 2),
        call(5, 8000, 1),
    ]


assert "issue" in m, "missing prefix"
issue = m["issue"]
a = clip()
x = issue(a, 4)
assert x.key == ("sw000a_one", 5, 4) and x.pa == x.pb == 4000000
assert x.a == 4000000 and x.b == 3000000 and x.phase == 0
assert issue([*a, call(6, 8250, 2)], 4) == "restart"
assert issue([*a, call(6, 8250.001, 2)], 4) == x
assert issue([*a, call(6, 8000, 3)], 4) == "tie"
assert issue([*a, call(6, 8450, 1)], 4) == x
assert issue([*a[:2], call(3, 4000, 1, (4250000,)), *a[3:]], 4) == "active"
assert issue([*a[:2], call(3, 4000, 1, (4250001,)), *a[3:]], 4).x[8] == 1
assert issue([*a[:4], call(5, 10000, 1)], 4).phase == -0.5
assert issue([*a[:4], call(5, 12000, 1)], 4).a == 8000000
assert issue([*a[:4], call(5, 12000.001, 1)], 4) == "age"

assert "build" in m, "need first returns and pause"
build = m["build"]
r = build([[*a, call(6, 8250.001, 2), call(7, 8500, 2)]])[0][0]
assert r.wait == 250001 and r.bin == 0 and r.line == 6 and r.tail == 17
assert not r.paused and r.y is not None
assert build([[*a, call(6, 12500, 2)]])[0][0].paused is False
assert build([[*a, call(6, 12500.001, 2)]])[0][0].paused
assert build([[*a, call(6, 16250, 2)]])[0][0].bin == 31
assert build([[*a, call(6, 16250.001, 2)]])[0][0].wait is None
assert build([a])[0][0].paused
assert build([[*a, call(6, 12000, 1), call(7, 14000, 2)]])[0][0].no_a is False
assert not build([[*a, call(6, 12000, 2)]])[0][0].clean
assert len(build([[*a, call(6, 9000, 2), call(7, 12000, 1)]], space=True)[0]) == 1

assert "predict" in m, "need frozen conditional clocks"


# Same history, two outcome locations. New outcomes cannot affect predictions.
def trainrow(ms, gap):
    return build([[*a, call(6, ms, 2, (gap,))]])[0][0]


v = [trainrow(9000, 200000), trainrow(12500, 300000)]
p = m["predict"](v, v)
assert p.shape == (2, 8, 32)
np.testing.assert_allclose(p[0], p[1])
np.testing.assert_allclose(p.sum(2), 1)
np.testing.assert_allclose(p[:, 3], p[:, 4])
assert p[0, 3, 14] / p[0, 3, 6] > p[0, 2, 14] / p[0, 2, 6]
assert p[0, 5, 14] / p[0, 5, 6] < p[0, 2, 14] / p[0, 2, 6]
assert "opening_model" in m
pred = m["opening_model"](v, v)
np.testing.assert_allclose(pred, np.mean([t.y for t in v]))
assert pred.shape == (2, 3)

assert "evaluate" in m, "need normalized tail and per-date scores"
w = [trainrow(14000, 190000)]
f = m["evaluate"](v, w)[0]
ll = m["logscore"](f, True)
np.testing.assert_allclose(ll, np.log2(f.p[:, w[0].bin] / f.p[:, 17:].sum(1)))
assert len(m["daymean"]([f], np.array([ll]))) == 8
assert m["rotate"]([f], 19)[0] == 0
assert m["rotate"]([f], 19)[1] == 1
assert m["flips"]([1.0, -1.0]) == 1.0
print("OK: cutoff, clocks, first returns, post-slot tail, phase and ordering")

assert "report" in m, "missing diagnostics"
assert m["displaced"](x) is False
assert m["displaced"](issue([*a[:4], call(5, 10000, 1)], 4))
assert m["displaced"](issue([*a[:4], call(5, 8000, 1)], 4)) is False
m["report"]("unit", [f], True)

b = runpy.run_path(str(Path(__file__).with_name("bound.py")))
assert "ranks" in b, "missing exact phase ties"
order = b["ranks"]([x], True)
assert order.shape == (1, 32) and order[0, 14] == order[0, 15]
np.testing.assert_array_equal(order, b["ranks"]([x], False))
assert "solve" in b, "need monotone bound"
# 2-bin example: both unordered observations favor the nearer bin.
# A maximum four-bit boost gives 16/17 rather than 1/2.
pr = np.full((2, 2), 0.5)
wts = np.array([0.5, 0.5])
rank = np.array([[0, 1], [0, 1]])
for target, expected in [([0, 0], np.log2(32 / 17)), ([0, 1], 0.0), ([1, 1], 0.0)]:
    ans = b["solve"](pr, np.array(target), wts, [rank, rank])
    np.testing.assert_allclose(ans[:2], [expected, expected], rtol=0, atol=1e-7)
assert b["solve"](pr, np.array([0, 0]), wts, [rank * 0, rank * 0])[1] < 1e-7
print("OK monotone ceiling, ties, no-help and budget saturation")

assert "samples" in b, "missing panel weights"
fs, wt, pri, y = b["samples"]([[f, f], [f]], True)
np.testing.assert_allclose(wt, [0.25, 0.25, 0.5])
np.testing.assert_allclose(pri[0], m["distribution"](f, True))
assert y.tolist() == [f.r.bin] * 3

ck = runpy.run_path(str(Path(__file__).with_name("check.py")))
assert ck["tail_start"](x.a, x.p) == 17
assert ck["tail_start"](3750000, 4000000) == 18
assert ck["tail_start"](4750000, 5000000) is None
np.testing.assert_allclose(ck["rebuild_p"](v, w)[0], f.p, atol=1e-12)

assert "crop" in ck
assert ck["crop"](
    [call(1, 0, 1, (300000, 100000)), call(2, 100, 2, (100000, -1)), call(3, 300, 2)],
    250000,
) == [call(1, 0, 1, ()), call(2, 100, 2, (100000,))]
np.testing.assert_allclose(ck["rebuild_opening"](v, w)[0][0], f.pred, atol=1e-12)

assert "rotations" in ck and "tangent" in ck
ck["rotations"]([f], False)
ck["rotations"]([f], True)
fs, wt, pri, y = b["samples"]([[f]], True)
ck["tangent"](fs, wt, pri[:, 0], y)
print("OK crop, probabilities, phase rotations and envelope replay")

assert "support" in ck
off_wait = m["Row"](
    issue([*a[:4], call(5, 10000, 1)], 4), 6, 7900000, None, True, False
)
assert ck["support"]([off_wait, w[0]]) == (1, 1, 1, 1)

assert "target_count" in ck
assert ck["target_count"]([f, f]) == 1
