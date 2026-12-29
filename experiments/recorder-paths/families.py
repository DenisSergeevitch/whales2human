"""Draw candidate Hawkes families under #2761's bounded fit.
Run from the repository root. The optional cache contains private data.
"""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

PINS = {
    "rdata.py": "e0a3733372e5ffa61ccff77ffbb4c8246a9187a417712a734b1b289a788b13be",
    "review_check.py": "a8a880d9b7f2818fbf48594d47d7735de92312aedfb13f8d4ab1a4e7d085c9b9",
}
DATA = "2f2b92328cc8224da2acd6e920f9bcb4f1c1ae98fca679f584727bfa6b24ba63"


def check(path, expect):
    if sha256(Path(path).read_bytes()).hexdigest() != expect:
        raise ValueError("Input differs from pinned release")


def readers(path):
    src = Path("experiments/right-whale-replies").resolve()
    check(path, DATA)
    for file, pin in PINS.items():
        check(src / file, pin)
    sys.path.insert(0, str(src))
    import review_check
    return review_check


def fit(v, source, group, reverse):
    kw = dict(back=reverse, group=source[1] if group else None)
    rng = np.random.default_rng(1)
    first = v.Bay(*source, **kw).fit(sd=2)
    attempts = [first]
    for _ in range(8):
        start = first.z * rng.uniform(.3, 1.7, len(first.z))
        attempts.append(v.Bay(*source, **kw).fit(start, sd=2))
    best = max(attempts, key=lambda b: (b.val, b.link.sum()))
    agree = sum(b.val > best.val-.05 for b in attempts)
    print("fit", round(best.val,4), "starts within .05", agree, "links", round(best.link.sum(),4), flush=True)
    if not group and abs(best.link.sum() - (194 if reverse else 268)) > 1:
        raise ValueError("Failed to reproduce common-strength fit")
    return best


def draw(b, D):
    t, m, K = b.t, b.m, b.K
    if not np.all(np.diff(t) > 0):
        raise ValueError("Repeated detection time")
    curve = b.z[9*K+len(b.In):]
    x = np.einsum("kmp,kp->km", b.X, b.b)
    bg = b.W @ np.exp(np.clip(x + .6*curve, -40, 8)).ravel()
    own = b.z[8*K:9*K] * np.bincount(m, minlength=K) / b.Iown
    g = b.link / b.In
    rng = np.random.default_rng(3510)
    u = rng.random((2048,len(m)))
    parents = np.empty(u.shape, np.int32)
    total = 0.
    for i,k in enumerate(m):
        dist = D[k,m[:i]]
        age = t[i] - t[:i] - dist/90
        other = m[:i] != k
        coeff = np.where(other, g[b.g[i]], own[k])
        w = np.where((age>0) & (dist<10), coeff * np.exp(-.151*age), 0.)
        cdf = np.cumsum(np.r_[bg[i], w])
        assert abs(w[other].sum() - g[b.g[i]] * b.xn[i]) < 1e-8
        assert abs(w[~other].sum() - own[k] * b.own[i]) < 1e-8
        total += w[other].sum() / cdf[-1]
        parents[:,i] = np.searchsorted(cdf/cdf[-1], u[:,i], side="right")-1
    print("imputed links in expectation", round(total,5), flush=True)
    assert abs(total-b.link.sum()) < .1
    return parents


def panels(path, cache=None):
    v = readers(path)
    source = v.read(path)
    D = source[2]
    for group in [False,True]:
        for reverse in [False,True]:
            name = ("group" if group else "common") + ("-reverse" if reverse else "-forward")
            print(name, flush=True)
            b = fit(v,source,group,reverse)
            parents = draw(b,D)
            if cache:
                with (Path(cache)/(name+".npz")).open("xb") as f:
                    np.savez_compressed(f,t=b.t,m=b.m,D=D,z=b.z,parents=parents)
            yield name,b.t,b.m,parents


if __name__ == "__main__":
    for case in panels(*sys.argv[1:]):
        pass
