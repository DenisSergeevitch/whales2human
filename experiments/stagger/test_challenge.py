import runpy
from fractions import Fraction as F
from pathlib import Path

m = runpy.run_path(str(Path(__file__).with_name("challenge.py")))
E = m["s"]["Entry"]


def e(d, f, day="sw0001"):
    return E((day, 0, 1), (0, 1), d, False, "both", f, (3, 4))


assert "curve" in m, "need MAE envelope"
curve = m["curve"]
# Knots, equal date rather than row weighting; signs must be immaterial.
a = curve([e(10, -5)])
assert a == [(0, 5), (F(1, 2), 0), (1, 5)]
assert m["best"](a) == (F(1, 2), F(1, 2), 0)
assert m["best"](curve([e(10, 11)])) == (1, 1, 1)
assert m["best"](
    curve([e(10, 0), e(10, 5), e(10, 5, "sw0002"), e(10, 0, "sw0002")])
) == (0, F(1, 2), F(5, 2))
assert m["best"](curve([e(10, 0), e(10, 0), e(10, 5, "sw0002")])) == (
    0,
    F(1, 2),
    F(5, 2),
)
assert m["interval"](a, 2) == (F(3, 10), F(7, 10))
assert m["interval"](a, 0) is None
assert m["interval"](a, 0, strict=False) == (F(1, 2), F(1, 2))
assert m["interval"](a, 6) == (0, 1)
assert m["value"](curve([e(10, -6)]), F(1, 3)) == F(8, 3)
print("OK exact loss knots, ties and equal dates")

assert "flank" in m and "split" in m, "need flank and score decomposition"
f = {("sw0001", 1, 2): (1, 700000, 1300000), ("sw0002", 3, 4): (1, 1700000, 800000)}
assert m["flank"](f, 1000000) == -50000
assert m["flank"](f, 1500000) == 50000
assert m["flank"](f, 8000000) == 150000
assert m["split"]([e(10, -9), e(10, 1), e(10, -11, "sw0002")], [1, 2, -3]) == {
    (True, True): (1, 0.25),
    (False, True): (1, 0.5),
    (True, False): (1, -1.5),
}
assert "reserve" in m
spans = {
    ("a", 1, 2): (1, 10),
    ("a", 3, 4): (10, 20),
    ("a", 5, 6): (11, 20),
    ("b", 1, 2): (0, 4),
}
assert list(m["reserve"](spans)) == [("a", 1, 2), ("a", 5, 6), ("b", 1, 2)]
print("OK clipping, stratum contributions and spans")

z = runpy.run_path(str(Path(__file__).with_name("rivals.py")))
assert "constant" in z and "score" in z, "need exact context averaging"
assert z["constant"]([e(20, 8), e(10, 20), e(10, -20), e(10, 9, "sw0002")]) == 9
vals = z["score"]([e(10, 5), e(20, 10), e(10, 0, "sw0002")], {None: (F(1, 2), 10)})
# keep, k, flat, all possible within-block offsets. Second date cannot move.
assert vals == [(5, 0, 5, F(5, 2)), (10, 0, 0, F(5, 2)), (10, 5, 10, 5)]
print("OK equal-date constant and context controls")

h = runpy.run_path(str(Path(__file__).with_name("check.py")))
assert "flanks" in h, "need a separate six-mark reconstruction"


def mark(i, t, w):
    return h["base"]["Mark"]("sw0001", i, t, w, (100000,), t + 100000)


clip = [
    mark(1, 0, 1),
    mark(2, 900000, 2),
    mark(3, 1600000, 2),
    mark(4, 2300000, 1),
    mark(5, 3000000, 2),
    mark(6, 3050000, 1),
]
assert h["flanks"]({("fit", "sw0001"): clip}, "fit") == {
    ("sw0001", 3, 4): (700000, 900000, 50000)
}
print("OK independent mirror")
