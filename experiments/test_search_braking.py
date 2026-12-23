"""Constructed boundary and forecast checks. Run from the root with python -I."""
import runpy
from pathlib import Path

import numpy as np

mod = runpy.run_path(str(Path(__file__).with_name("search_braking.py")))
ns = mod["NS"]
shared = mod["shared"]


def test_search_braking():
    x = np.arange(12) * ns
    y = 3 * ns + np.arange(5) * (ns + 3_000_000)
    assert shared(x[:5], y).tolist() == [y[-1]]
    assert not len(shared(x, y + np.arange(5)))
    assert not len(shared(x[:5], y+1))
    assert not len(shared(x[:4], y))

    # Unambiguous artificial dive. A continues at a slower click rate.
    def fake(name, gap):
        times = np.arange(0, 130*ns, gap)
        tag = mod["Tag"](name, [(t, 100+t/ns, i) for i, t in enumerate(times)], 0, None)
        tag.p = 100+np.arange(1500)/10
        return tag


    a, b = fake("sw18_140a", ns), fake("sw18_140b", ns//2)
    assert not len(shared(a.time, b.time))
    assert a.depths([55], False)[0] == 154.8
    assert a.depths([55], True)[0] == 155
    assert np.isnan(a.depths([132], True)[0])
    assert a.cue(55) == (0., 0.)
    bad = np.array([55*ns+1])
    trials = mod["trials"]


    def get():
        return {r[2]: r for r in trials("test", (a, b), bad, report=False) if r[1] == "b"}


    case = get()[60]
    assert case[3:5] == (55, 110)
    assert np.isclose(case[-1], 20) and np.isclose(case[-2][19], 1)
    assert 80 not in get() and 100 not in get() and 120 in get()
    # Change future pressure, except for B's issue tick. No feature may change.
    b.p[601:] -= 33
    a.p[551:] += 20
    a.ends = a.ends[a.ends <= 55*ns]
    b.time = b.time[b.time <= 55*ns]
    new = get()[60]
    assert np.array_equal(new[-2], case[-2]) and np.isclose(new[-1], -13)
    assert np.isnan(b.depths([80], True)[0])
    bad[0] = 55*ns
    assert 60 not in get()

    rng = np.random.default_rng(8)
    day = np.repeat(list(mod["DEV"]), [10, 20, 30, 40])
    w = mod["weights"](day)
    assert all(np.isclose(sum(w[day == d]), .25) for d in set(day))
    x = rng.normal(size=(100, 24))
    y = x[:, -1].copy()
    pred = mod["forecast"](x, y, day)
    assert mod["gain"](mod["losses"](y, pred, w)) > 99
    y[:10] += 500
    assert np.array_equal(mod["forecast"](x, y, day)[:10], pred[:10])
    # A shallower reduction at greater shortening violates monotonicity.
    # [4, 2] pools to 3. The lengthened case cannot change.
    cue = np.array([-.1, -.2, .1])
    assert np.isclose(mod["ceiling"](cue, np.array([4., 2., 2.]), np.ones(3)/3), 75.)
    assert mod["ceiling"](cue, np.array([-4., -2., 2.]), np.ones(3)/3) == 0.
    assert mod["possible_copy"](fake("sw18_140a", ns), fake("sw18_140b", ns//2), 55)
    print("Boundary and forecast checks passed")


if __name__ == "__main__":
    test_search_braking()
