"""A score from 999 matched comparisons. Counts have final axis y, lost, n, cues."""
from functools import lru_cache
import math
import numpy as np


@lru_cache(None)
def critical(df):
    """Student .975 quantile. Transform x = sqrt(df) tan(angle)."""
    assert df >= 1
    def integral(angle):
        # Integral of cos^(df-1) from zero to angle.
        sn, cs = math.sin(angle), math.cos(angle)
        val = angle if df % 2 else sn
        for k in range(2 if df % 2 else 3, df, 2):
            val = (sn*cs**(k-1) + (k-1)*val)/k
        return val
    lo, hi = 0., math.pi/2
    target = .95*integral(hi)
    for _ in range(72):
        x = (lo+hi)/2
        if integral(x) < target:
            lo = x
        else:
            hi = x
    return math.sqrt(df)*math.tan((lo+hi)/2)


def estimate(panel):
    assert panel.ndim == 3 and panel.shape[::2] == (1000, 4)
    assert np.all(panel >= 0)
    assert np.all(panel[..., 0] + panel[..., 1] <= panel[..., 2])
    assert np.all(panel[..., 3] <= panel[..., 2])
    y = panel[:, :, 0].astype(float)
    n = panel[:, :, 2].astype(float)
    rate = y[1:].sum(0) / np.maximum(n[1:].sum(0), 1)
    part = y - rate*n
    total = part.sum(1)
    denom = n.sum(1)
    xs = total / np.maximum(denom, 1)
    x, moved = float(xs[0]), xs[1:]
    p = (1+int(np.sum(np.abs(moved) >= abs(x)-1e-12)))/1000
    active = n[0] > 0
    k = int(active.sum())
    deleted = (total[0]-part[0, active])/np.maximum(denom[0]-n[0, active], 1)
    jack = math.sqrt((k-1)/k * np.sum((deleted-deleted.mean())**2)) if k > 1 else 0.
    sd = float(moved.std())
    half = critical(max(k-1, 1))*max(jack, sd)
    y0, lost, n0, cues = map(int, panel[0].sum(0))
    return dict(y=y0, lost=lost, n=n0, cues=cues, groups=k, enough=int(np.sum(n[0]>=20)),
                base=float(rate@n[0])/max(1, n0), x=x, p=p, jack=jack,
                sd=sd, half=half, low=x-half, high=x+half, pos=x>0 and p<=.05,
                interval=x>half, both=x>half and p<=.05)


def screen(set4):
    primary, before, ordinary, burst = [estimate(q) for q in set4]
    flags = [b["p"] <= .05 and b["x"] >= primary["x"]/2 for b in (before, ordinary, burst)]
    possible = primary["both"] and primary["enough"] >= 3
    return dict(main=primary, before=before, ordinary=ordinary, burst=burst,
                before_flag=flags[0], ordinary_flag=flags[1], burst_flag=flags[2],
                enough=possible, after_before=possible and not flags[0],
                passed=possible and not any(flags))


def wilson(hits, n):
    z, p = 1.96, hits/n
    center = (p+z*z/(2*n))/(1+z*z/n)
    half = z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/(1+z*z/n)
    return [max(0., center-half), min(1., center+half)]


def test():
    for df, q in [(1, 12.706204736), (2, 4.302652730), (5, 2.570581836), (20, 2.085963447)]:
        assert abs(critical(df)-q) < 1e-8
    empty = np.zeros((1000, 4, 4), np.int32)
    a = estimate(empty)
    assert a["n"] == 0 and a["x"] == 0 and a["p"] == 1 and not a["both"]
    lead = empty.copy()
    lead[:, :3, 2] = 30
    lead[0, :3, 0] = 9
    scores = [lead] + [empty]*3
    assert screen(scores)["passed"]
    for j in (1, 2, 3):
        bad = scores.copy()
        bad[j] = lead
        assert not screen(bad)["passed"]
    two = lead.copy()
    two[:, 2, 2] = 19
    assert not screen([two]+[empty]*3)["passed"]
    assert wilson(1, 2)[0]<.1 and wilson(1, 2)[1]>.9


if __name__ == "__main__":
    test()
    print("Quantiles, zero groups, vetoes, minimum support and Wilson checks passed.")
