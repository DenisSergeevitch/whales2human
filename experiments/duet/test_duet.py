import runpy
from dataclasses import replace
from pathlib import Path

import numpy as np

m = runpy.run_path(str(Path(__file__).with_name("duet.py")))
Call, issue, build, strict = [m[k] for k in ("Call", "issue", "build", "strict")]


def c(i, t, w=1, g=(100000, 125000, 125000)):
    return Call("sw106a1", i, t, w, g, sum(g))


a = c(1, 0)
b = c(2, 120000, 2, (120000, 225000))
z = 720000
p = c(3, z + 250000)
q = c(4, z + 8000000, 2, (130000, 245000))


def chosen(v):
    return [r for r in build([v]) if r.a == a and r.b == b]


case = chosen([a, b, p, q])[0]
assert case.ij == (0, 31) and case.same
assert chosen([a, b, p, c(4, q.t + 1, 2)])[0].ij == (0, None)
assert chosen([a, b, p, c(5, p.t + 900000), q])[0].ij == (0, 31)
assert chosen([a, b, c(9, z + 1, 3), q])[0].ij == (None, 31)
assert not chosen([a, b, c(6, z), p, q]) and not chosen([a, b, c(6, b.t), p, q])
assert not chosen([c(9, -100000), a, b, p, q]) and not chosen([c(8, 0, 3), a, b, p, q])
assert case.x == issue([a, b], 0).x == issue([a, b, p, q], 0).x
assert case.x == issue([replace(a, g=(100000, 7500000), dur=7600000), b, p, q], 0).x

# An earlier mark's last visible click precedes A, even if it resumes after z.
check = runpy.run_path(str(Path(__file__).with_name("check.py")))
for current in (a, b):
    prior = c(0, -400000, current.who)
    last = prior.t + prior.dur
    assert last < a.t
    prefix = issue([prior, a, b], 1)
    assert prefix is not None
    extended = c(0, prior.t, prior.who, (*prior.g, z + 1 - last))
    full = issue([extended, a, b], 1)
    assert full is not None
    assert (full.key, full.x, full.same) == (prefix.key, prefix.x, prefix.same)
    clip = [extended, a, b]
    marks = [check["Mark"](e.rec, e.i, e.t, e.who, e.g, e.t + e.dur) for e in clip]
    audit = check["compare"]({("fit", a.rec): marks}, [clip], "fit")
    assert audit[2:] == (1, 2)  # One issue; crop both pairs, including the reject.
    for at in (current.t, z):
        active = c(0, prior.t, prior.who, (*prior.g, at - last))
        assert issue([active, a, b], 1) is None
        later = c(0, prior.t, prior.who, (*active.g, z + 1 - at))
        assert issue([later, a, b], 1) is None
    for bad in (0, -1):
        broken = c(0, prior.t, prior.who, (*prior.g, bad, z - last))
        assert issue([broken, a, b], 1) is not None

assert issue([a, c(2, 20000, 2)], 0) is None and issue([a, c(2, 20001, 2)], 0)
assert issue([a, c(2, 1500000, 2)], 0) and not issue([a, c(2, 1500001, 2)], 0)
assert issue([a, c(2, 100000, 2, (600000,))], 0) and not issue(
    [a, c(2, 100000, 2, (600001,))], 0
)
assert case.x[0][0] == 0.72 and case.x[1][0] == 0.6
assert strict(case)
assert not strict(chosen([a, b, p, c(4, p.t + 10, 2)])[0])
assert chosen([a, b, p, q])[0].a.who != b.who
print("OK: cutoff, first return, ties, strict screen, boundaries and prefix invariance")


# Margins, adjacent bin challenge, first-bin split and optimal mixture.
assert "laws" in m, "joint laws not yet implemented"
laws, clock, parts, opt = [m[k] for k in ("laws", "clock", "parts", "optimum")]
M = clock([case], [case])
assert M.shape == (1, 2, 32) and M[0, 0].argmax() == 0 and M[0, 1].argmax() == 31
u = np.arange(1, 33) / 528
v = u[::-1]
q = laws(u, v, 1000000, True)
assert q.shape == (4, 32, 32) and q.min() > 0
for table in q:
    np.testing.assert_allclose(table.sum(1), u, atol=1e-10, rtol=0)
    np.testing.assert_allclose(table.sum(0), v, atol=1e-10, rtol=0)
assert np.allclose(q[0], np.outer(u, v)) and np.allclose(
    laws(u, v, 1000000, False)[2:], q[2]
)
# IPF preserves the two-by-two odds ratio; a diagonal tilt doubles both diagonal entries.
ratio = q[2] / q[1]
assert abs(ratio[0, 0] * ratio[4, 4] / ratio[0, 4] / ratio[4, 0] - 4) < 1e-9
for i, j in [(3, 3), (3, 4), (8, 2), (31, 1), (0, 31)]:
    first, late = parts(q, i, j)
    assert abs(first + late - np.log2(q[2, i, j] / q[1, i, j])) < 1e-10
    if i == j:
        assert late == 0
assert opt(np.array([0.8, 0.7]), np.ones(2) / 2) == (0, 0)
assert abs(opt(np.array([2.0, 0.5]), np.ones(2) / 2)[0] - 0.5) < 1e-8
print("OK: histograms, fixed margins, odds ratio, first-bin decomposition and mixtures")

assert "run" in m, "missing score and controls"
rr = m["forecast"]([case], [case])
assert len(rr) == 1 and rr[0].r.ij == case.ij
stats = m["scores"](rr)
assert abs(stats["gain"] - sum(parts(rr[0].t, *case.ij))) < 1e-8
assert m["rotate"](rr, 5)[:2] == (0, 1.0)
assert m["scores"](rr + rr)["n"] == 2
print("OK: probability scores, support and singleton rotation")


# At equal periods B returns four bins after A when B started one second later.
pace = laws(u, v, 1000000, False)[1]
odds = (pace[9, 13] * pace[17, 21]) / (pace[9, 21] * pace[17, 13])
assert abs(odds - 4) < 1e-8, odds
print("OK: same-period lag direction")
