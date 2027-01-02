import runpy
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

m = runpy.run_path(str(Path(__file__).with_name("stagger.py")))
assert "contrast" in m, "not implemented: contrast"
# Two different errors for a leader flip at exactly the same separation.
contrast = m["contrast"]
assert contrast(1000000, -1000000) == (500000, -500000, 1000000)
assert contrast(1000000, -400000) == (500000, 500000, 0)
assert contrast(1000000, 750000) == (0, 0, 0)
assert contrast(1000001, 0) == (500000.5, 500000.5, 0)
assert contrast(1000000, 2000000) == (-500000, -500000, 0)
assert "collect" in m, "not implemented: collect"
Call = m["api"]["Call"]


def c(i, t, w, gap=200000):
    return Call("sw000x_rec", i, t, w, (gap,), gap)


def pair(d=1000000):
    return [c(1, 0, 1), c(2, d, 2)]


collect = m["collect"]
assert not collect([pair(500000)]) and len(collect([pair(500001)])) == 1
assert len(collect([pair(1500000)])) == 1 and not collect([pair(1500001)])
assert collect([pair()])[0].f is None
used = collect([[*pair(), c(3, 1600001, 2), c(4, 3000000, 2), c(5, 9600000, 1)]])[0]
assert used.f == -7999999 and used.kind == "both" and used.match
assert collect([[*pair(), c(3, 9600001, 1), c(4, 9600000, 2)]])[0].kind == "B"
assert all(r.key[1:] != (1, 2) for r in collect([[*pair(), c(3, 1600000, 1)]]))
assert collect([[*pair(), c(3, 1700000, 1), c(4, 1700000, 2)]])[0].f == 0
assert not collect([pair(510000)], delta=20000)
assert collect([pair(500000)], delta=-20000)[0].d == 520000

assert "mirror" in m, "not implemented: mirror"
mirror = m["mirror"]
mid = pair()
clip = [
    c(10, -8600000, 1),
    c(11, -601000, 2),
    *mid,
    c(12, 1600001, 2),
    c(13, 9600000, 1),
]
assert mirror([clip])[("sw000x_rec", 1, 2)] == (1000000, 7999000, 7999999)
for j, t in [(0, -8600001), (1, -600000), (4, 1600000), (5, 9600001)]:
    alt = clip.copy()
    alt[j] = c(alt[j].i, t, alt[j].who)
    assert ("sw000x_rec", 1, 2) not in mirror([alt])
assert mirror([[*clip, c(19, -600000, 3)]])[("sw000x_rec", 1, 2)] == (
    1000000,
    7999000,
    7999999,
)
assert ("sw000x_rec", 1, 2) not in mirror([[*clip, c(21, 0, 3)]])
assert ("sw000x_rec", 1, 2) not in mirror([[*clip, c(21, 800000, 3)]])

assert "loss" in m, "not implemented: loss"
Entry = m["Entry"]
loss = m["loss"]


def e(day, i, f, lag=1000000, match=True):
    return Entry((day, i, i + 1), (1, 2), lag, match, "both", f, ())


small = [
    e("sw000x", 1, 1000000),
    e("sw001x", 2, -500000),
    e("sw001x", 5, 500000, match=False),
]
assert loss(small, small, True) == (
    750000,
    250000,
    250000,
    500000,
    375000,
    0,
    0,
    0,
    250000,
    125000,
)
assert loss(small, [e("sw100a", 4, 700000)], False)[3:5] == (250000, 300000)
assert m["rotate"](small, 19)[0] == 0
assert m["rotate"]([*small, e("sw001x", 9, 200000, 800000)], 19)[0] == 3
assert m["verify_reverse"]([clip]) == mirror([clip])

assert "array" in m, "not implemented: array"
array = m["array"]


def haw(t, d, flag="", score="0.5"):
    return {
        "encounter": "2017-07-19",
        "start": str(t),
        "delay_ms": str(d),
        "flags": flag,
        "likely": score,
    }


h = [haw(0, 0), haw(1, 5), haw(1.600001, 5.5), haw(9.6, -0.5)]
assert array(h, True) == (4, 1, 1, 1, 1, 1, 1)
assert array([*h, haw(1.6, 0)], True)[-1] == 0
assert array([*h[:1], haw(1, 4), *h[2:]], True)[-1] == 0
assert array([*h[:3], haw(9.600001, 0)], True)[-1] == 0
assert array([*h[:3], haw(9.5, 0, "edge")], True)[-1] == 0
assert array([*h[:3], haw(9.5, 0, "edge")], False)[-1] == 1
assert array([*h[:3], haw(9.5, 0, "double")], False)[-1] == 0

assert "arrow" in m, "not implemented: arrow"
arrow = m["arrow"]
# Cap at 1.5 s; preserve a sign reversal on deletion; equality included in tail.
example = {
    ("sw000x", 1, 2): (600000, 2000000, 200000),
    ("sw001x", 5, 6): (900000, 200000, 2500000),
}
assert arrow(example) == (0, -1300000, 1)
assert arrow(
    {
        ("sw000x", 1, 2): (600000, 2000000, 200000),
        ("sw001x", 5, 6): (900000, 1000000, 300000),
    }
) == (1000000, 700000, 0.5)
assert m["stats"](small) == (3, 1, 2, 0, 2, 0, 2)
assert m["omit"](small, small, True) == (-500000, 0)
assert m["bounds"]([*small, collect([pair()])[0]]) == (2, 3, 4)

assert "report" in m, "not implemented: report"

out = StringIO()
with redirect_stdout(out):
    m["report"]("small", small, small, True, True)
    m["report"]("missing", collect([pair()]), small, False)
assert (
    "small" in out.getvalue()
    and "missing" in out.getvalue()
    and "250.000" in out.getvalue()
)

print("OK")
