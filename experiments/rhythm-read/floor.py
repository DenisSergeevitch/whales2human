"""T-4955. Reading thresholds on one common screen. See floor-plan.md."""
import hashlib
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import steer
import timing as t

CAL, TEST, SHIFTS = 29127901, 29127902, 29127903
METHODS = ("High", "Low", "Adaptive")


def expand():
    """Add the two margins touched by steering taps."""
    t.CAL, t.TEST, t.SHIFTS = CAL, TEST, SHIFTS
    g = t.GROUP.copy()
    for i in [584, 906]:
        for x, y in zip(t.D[::2].flatten()+i, t.D[1::2].flatten()+i):
            g[g == g[x]] = g[y]
    for i in range(584, 907):
        assert np.array_equal(g[i+t.D[::2]], g[i+t.D[1::2]])
    _, t.GROUP, n = np.unique(g, return_inverse=True, return_counts=True)
    t.SIZE = n[t.GROUP]
    t.NORM = np.sqrt(np.correlate(1/t.SIZE, t.P**2, 'valid'))
    assert len(n) == 2145


def batch(job):
    seed, mode, start = job
    x = np.stack([t.build(mode, i, seed)[:30] for i in range(start, start+4)])
    # Cache only identical outer regions, as in steer.py.
    assert (x[:, 1:, :, :862] == x[:, 1:2, :, :862]).all()
    assert (x[:, 1:, :, 3812:] == x[:, 1:2, :, 3812:]).all()
    pick = steer.select(x[:, :2].reshape(-1, 4, 4096)).reshape(4, 2)
    pick = np.repeat(pick, [1, x.shape[1]-1], axis=1).ravel()
    y = steer.beam(x.reshape(-1, 4, 4096), pick)
    ends = t.corr(y[:, 613:858]) + t.corr(y[:, 3813:4058])
    e = ends.max(1)/(2*t.P_NORM*np.sqrt(np.mean(y[:, :512]**2, axis=1)))
    # Use timing.local's sum / 2 interface on this already formed beam.
    v = np.zeros((len(y), 4, 4096))
    v[:, 0, :t.M] = 2*y
    z = np.column_stack((t.local(v), e))
    assert np.isfinite(z).all()
    return z.reshape(4, -1, 5)


def panel(pool, seed, n):
    jobs = [(seed, m, i) for m in range(4) for i in range(0, n, 4)]
    values = np.concatenate(pool.map(batch, jobs, chunksize=4))
    assert values.shape == (4*n, 2 if seed == CAL else 30, 5)
    return values


def limit(value, n, lower):
    """Bisection with endpoints for zero or full proportions."""
    far, near = float(not lower), value
    if far != value:
        for _ in range(60):
            q = (near+far)/2
            if q == near or q == far:
                break
            d = sum(a*log(a/b) for a, b in [(value, q), (1-value, 1-q)] if a)
            if n*d >= log(380):
                far = q
            else:
                near = q
    return far


def report(cal, test):
    stats = np.sort(cal.max(axis=1), axis=0)
    gate, high, low = stats[3919, 0], stats[3799, 3], stats[799, 3]
    accepted = test[..., 0] > gate
    floors = [high, low, np.clip(test[..., 4]/2, low, high)]
    labels = [np.where(accepted & (test[..., 2] > h), test[..., 1], -1)
              for h in floors]
    a, b, c = labels
    assert np.all((a < 0) | (a == c)) and np.all((c < 0) | (c == b))
    controls = accepted[:, :2]
    print("gate H L", *(f"{v:.9f}" for v in (gate, high, low)))
    print("control bg ends either | either labelled High Low Adaptive")
    print("counts", *controls.sum(0), controls.any(1).sum(),
          *(np.sum((v[:, :2] >= 0).any(1)) for v in labels))
    check = []

    def bound(key, values, goal, lower=False):
        mean = float(values.mean())
        lim = limit(mean, len(values), lower)
        passed = lim >= goal if lower else lim <= goal
        check.append(passed)
        print(key, len(values), f"{mean:.7f}", "lower" if lower else "upper",
              f"{lim:.7f}", f"{goal:.2f}", passed)

    bound("control", controls.any(1), .05)
    mode, parity = np.arange(16000)//4000, np.arange(16000)%2
    hard = (mode == 1) | (mode == 2)
    quiet = hard & (parity == 0)
    groups = dict(all=mode>=0, difficult=hard, quiet=quiet, loud=hard & ~quiet)
    for m in range(4):
        groups[str(m)], groups[f"omit{m}"] = mode == m, mode != m
    same = True
    for f, name in enumerate(t.FAMILY):
        target = slice(2+2*f, 4+2*f)
        mixed = slice(6+6*f, 12+6*f)
        omitted = slice(18+6*f, 24+6*f)
        screen = accepted[:, target]
        switch = screen[:, 0] != screen[:, 1]
        same &= not switch.any()
        print(name, "subset n switches | High Low Adaptive each: both-correct",
              "first-only second-only neither wrong-pair mixed omitted")
        hits, missing, rows = [], [], []
        for y in labels:
            pair = y[:, target].astype(int)
            first, second = (pair >= 0).T
            ok = pair == [2*f, 2*f+1]
            wrong = ((pair >= 0) & ~ok).any(1)
            mix = (y[:, mixed] >= 0).sum(1)
            omit = (y[:, omitted] >= 0).sum(1)
            hits.append(ok.all(1))
            missing.append(omit)
            rows.extend([hits[-1], first & ~second, second & ~first,
                         ~first & ~second, wrong, mix, omit])
        for key, keep in groups.items():
            print(key, keep.sum(), switch[keep].sum(), *(v[keep].sum() for v in rows))
        assert np.all(~hits[0] | hits[2]) and np.all(~hits[2] | hits[1])
        gain, loss = hits[2] & ~hits[0], hits[1] & ~hits[2]
        bound(name+"_both", hits[2], .50, True)
        bound(name+"_one", first ^ second, .05)
        bound(name+"_wrong", wrong, .05)
        bound(name+"_mixed", mix/6, .05)
        bound(name+"_omitted", omit/6, .02)
        bound(name+"_gain", gain[hard], .01, True)
        bound(name+"_quiet", gain[quiet], .01, True)
        bound(name+"_lost", loss[hard], .01)
        bound(name+"_removed", (missing[1]-missing[2])/6, .01, True)
    assert len(check) == 19
    print("bounds passed", sum(check), "of", len(check))
    print("zero switches", same, "all conditions", same and all(check))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for fn, digest in [
        ("scenes", "c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98"),
        ("screen", "45c39e0c098d2a641c861ce0b47198d0d2b81e2ff9129a8687d587212fbc197d"),
        ("timing", "2644c78c0b396b5db89f722f204a25d9cf8fbe238e3f7c384608f18af3d0b7fc"),
        ("run", "28ab5bede2de7473b3e88c379325d8a9f70f0690e605cb1f0a6b786856ec777d"),
        ("steer", "aa857f1c1166db182de6a9a17340677705824b27a5e2ff891171a5a21dd0a72e")
    ]:
        assert hashlib.sha256((HERE/(fn+".py")).read_bytes()).hexdigest() == digest
    with Pool(2, initializer=expand) as pool:
        report(panel(pool, CAL, 1000), panel(pool, TEST, 4000))
