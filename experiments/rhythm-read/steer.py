"""T-4955: a delay correction from the endpoints. See steer-plan.md."""
import hashlib
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timing as t

CAL, TEST, SHIFTS = 29126901, 29126902, 29126903
SLOPES = np.array([0., -.15, .15, -.30, .30])
W = 2*np.pi*3400/16000
A = W*SLOPES[:, None]*(np.arange(4)-1.5)
C, S = np.cos(A), np.sin(A)/(2*np.sin(W))


def beam(raw, picks):
    """Align the channels at a given slope per window."""
    y = np.zeros((len(raw), t.M))
    for k in range(4):
        v = raw[:, k].astype(float)
        # Pad only the unavailable previous sample on channel zero.
        prev = v[:, k-1:k-1+t.M] if k else np.pad(v[:, :t.M-1], ((0, 0), (1, 0)))
        y += C[picks, k, None]*v[:, k:k+t.M] + S[picks, k, None]*(v[:, k+1:k+1+t.M]-prev)
    return y/2


def select(raw):
    scores = []
    for j in range(len(SLOPES)):
        y = beam(raw, j)
        first = t.corr(y[:, 613:858])
        last = t.corr(y[:, 3813:4058])
        scores.append((first+last).max(1)/np.sqrt((y[:, :512]**2).mean(1)))
    assert np.isfinite(scores).all()
    return np.argmax(scores, axis=0)


def batch(job):
    t.CAL, t.TEST, t.SHIFTS = CAL, TEST, SHIFTS
    seed, mode, start = job
    x = np.stack([t.build(mode, i, seed)[:30] for i in range(start, start+4)])
    # Cache identical calls to select: it only uses these outer regions.
    assert (x[:, 1:, :, :862] == x[:, 1:2, :, :862]).all()
    assert (x[:, 1:, :, 3812:] == x[:, 1:2, :, 3812:]).all()
    picks = select(x[:, :2].reshape(-1, 4, 4096)).reshape(4, 2)
    picks = np.repeat(picks, [1, x.shape[1]-1], axis=1).ravel()
    raw = x.reshape(-1, 4, 4096)
    base = t.local(raw)
    other = base.copy()
    # Feed the already aligned beam through the existing sum / 2 interface.
    change = picks != 0
    if change.any():
        z = np.zeros((change.sum(), 4, 4096))
        z[:, 0, :t.M] = 2*beam(raw[change], picks[change])
        other[change] = t.local(z)
    return np.stack((base, other), axis=1).reshape(4, -1, 2, 4)


def panel(pool, seed, n):
    jobs = [(seed, mode, i) for mode in range(4) for i in range(0, n, 4)]
    values = np.concatenate(pool.map(batch, jobs, chunksize=4))
    assert values.shape == (4*n, 2 if seed == CAL else 30, 2, 4)
    assert np.isfinite(values).all()
    return values


def report(cal, test):
    # Four columns from timing.local: gate, label, min winner, largest raw.
    maxima = cal.max(axis=1)
    cuts = np.sort(maxima, axis=0)
    gate, floor = cuts[3919, :, 0], cuts[3799, :, 3]
    accepted = test[..., 0] > gate
    labels = np.where(accepted, np.where(test[..., 2] > floor, test[..., 1], -1), -2)
    print("method gate floor | either control passes labels")
    for j, name in enumerate(("G98", "Steer")):
        print(name, f"{gate[j]:.9f}", f"{floor[j]:.9f}",
              accepted[:, :2, j].any(1).sum(), (labels[:, :2, j] >= 0).any(1).sum())
    checks = []

    def bound(key, estimate, target, n=16000, lower=False, gain=False):
        radius = sqrt(log(260)/(2*n))*(2 if gain else 1)
        limit = estimate - radius if lower else estimate + radius
        ok = limit >= target if lower else limit <= target
        print(key, f"{estimate:.6f}", "lower" if lower else "upper", f"{limit:.6f}", ok)
        checks.append(ok)

    bound("control", accepted[:, :2, 1].any(1).mean(), .05)
    mode = np.arange(16000)//4000
    hard = (mode == 1) | (mode == 2)
    groups = dict(all=mode>=0, difficult=hard)
    for m in range(4):
        groups[str(m)], groups[f"omit{m}"] = mode == m, mode != m
    identical = True
    for f, name in enumerate(t.FAMILY):
        y = labels[:, 2+2*f:4+2*f]
        ok = y == np.arange(2*f, 2*f+2)[:, None]
        hits = ok.all(1)
        print(name, "subset n G98 Steer gain loss | G98 then Steer: gate-switch first-only",
              "second-only neither wrong-pair mixed omitted")
        for key, keep in groups.items():
            a, b = hits[keep].T
            row = [a.sum(), b.sum(), (b & ~a).sum(), (a & ~b).sum()]
            for j in range(2):
                out = y[keep, :, j]
                first, second = (out >= 0).T
                miss = out == -2
                wrong = ((out >= 0) & ~ok[keep, :, j]).any(1).sum()
                mix, omit = [(labels[keep, i+6*f:i+6*f+6, j] >= 0).sum() for i in [6, 18]]
                one = (first ^ second).sum()
                both = hits[keep, j].sum()
                switch = (miss[:, 0] ^ miss[:, 1]).sum()
                row.extend([switch, (first & ~second).sum(), (second & ~first).sum(),
                            (~first & ~second).sum(), wrong, mix, omit])
            print(key, keep.sum(), *row)
            if key == "all":
                identical &= switch == 0
                bound(name+"_both", both/16000, .50, lower=True)
                for tag, count, div in [("one",one,1), ("wrong",wrong,1),
                                        ("mixed",mix,6), ("omitted",omit,6)]:
                    bound(name+"_"+tag, count/(16000*div), .05)
            if key == "difficult":
                bound(name+"_gain", (b.sum()-a.sum())/8000, .02, 8000, True, True)
    assert len(checks)==13
    print("all conditions", all(checks) and identical)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    for fn, digest in [
        ("scenes", "c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98"),
        ("screen", "45c39e0c098d2a641c861ce0b47198d0d2b81e2ff9129a8687d587212fbc197d"),
        ("timing", "2644c78c0b396b5db89f722f204a25d9cf8fbe238e3f7c384608f18af3d0b7fc"),
        ("run", "28ab5bede2de7473b3e88c379325d8a9f70f0690e605cb1f0a6b786856ec777d"),
    ]:
        assert hashlib.sha256((HERE/(fn+".py")).read_bytes()).hexdigest()==digest
    with Pool(3) as pool:
        report(panel(pool, CAL, 1000), panel(pool, TEST, 4000))
