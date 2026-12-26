import csv, hashlib, sys, importlib.util
from pathlib import Path
from statistics import median
import numpy as np

root = Path(sys.argv[1])


def module(name, pin):
    code = root / (name + ".py")
    if hashlib.sha256(code.read_bytes()).hexdigest() != pin:
        raise ValueError(name)
    spec = importlib.util.spec_from_file_location(name, code)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


g = module(
    "regroup", "1900bd3bd457ba1c9a5522509f9c8f971c9cb1163f115478780929bc6644dd49"
)
mod = g.original(root)


def index(name, pin):
    g.checked(root / name, pin)
    with (root / name).open() as h:
        return {r["utc"]: r for r in csv.DictReader(h)}


short = index(
    "shortlist.csv", "bb655907e3574168c986cba514fe7b448bdf7188d56ed0396ee5dd1a70d290a4"
)
assert len(short) == 17
A, B = [mod.load(root, k)[2] for k in [mod.A, mod.B]]


def original(r):
    a, b = [mod.active(src[r[k]], g.offset(r, k)) for k, src in [("A", A), ("B", B)]]
    q = g.pairs(mod, a, b)
    assert str(min(q, default="")) == r["group"]
    return a, b, q


from datetime import datetime
from scipy.optimize import linprog
import soundfile as sf

data = []
for r in g.cases(root):
    if not r["group"]:
        continue
    a, b, q = original(r)
    delays = sorted(median(x - y for x, y in hits) / 1000 for hits in q[min(q)])
    data.append((r, delays))
assert len(data) == 143


def intersect(v):
    return max(p[1] for p in v), min(p[2] for p in v)


def audit(z, L):
    radius = L / 1.5 + 5
    v = [
        (
            (datetime.fromisoformat(r["start_utc"]).timestamp() + 30) / 86400 - 18200,
            hi - radius,
            lo + radius,
            r,
        )
        for r, (lo, hi) in z
    ]
    feasible = [p for p in v if p[1] <= p[2]]
    print("L", L, "minutes", len(v), "possible", len(feasible))
    for by in ["A", "day"]:
        groups = {p[3][by] for p in v}
        ok = [
            k
            for k in sorted(groups)
            if (lambda a, b: a <= b)(*intersect([p for p in v if p[3][by] == k]))
        ]
        print(by, "constant fits", len(ok), "/", len(groups), ok if by == "day" else "")
    for tag, seq in [("all", v), ("possible", feasible)]:
        if not seq:
            continue
        lo, hi = intersect(seq)
        slopes = [
            (a[1] - b[2]) / (a[0] - b[0]) for a in seq for b in seq if a[0] > b[0]
        ]
        caps = [(a[2] - b[1]) / (a[0] - b[0]) for a in seq for b in seq if a[0] > b[0]]
        if not slopes:
            continue
        small, big = max(slopes), min(caps)
        ok = small <= big and all(p[1] <= p[2] for p in seq)
        for s, edge in [(1, small), (-1, big)]:
            res = linprog(
                [0, s],
                A_ub=[[k, k * p[0]] for p in seq for k in [1, -1]],
                b_ub=[x for p in seq for x in [p[2], -p[1]]],
                bounds=(None, None),
            )
            assert res.success == ok
            if ok:
                assert abs(s * res.fun - edge) < 1e-6
        print(
            tag,
            "constant lower upper %.3f %.3f ms" % (lo, hi),
            "slope ms/day",
            ("%.4f %.4f" % (small, big)) if ok else "empty",
        )


for lab, z in [
    ("linked", data),
    ("shortlist", [x for x in data if x[0]["start_utc"] in short]),
]:
    print(lab)
    for L in [89.037, 250, 280]:
        audit(z, L)
pins = {
    file: sha
    for sha, file in (
        l.split() for l in (root / "noaa.sha256").read_text().splitlines()
    )
}
checked = set()


def spectrum(r, k):
    file = ("AMAR384." if k == "A" else "AMAR705.") + r[k] + ".flac"
    p = root / "audio" / file
    if file not in checked:
        g.checked(p, pins[file])
        checked.add(file)
    samples, rate = sf.read(p, start=g.offset(r, k) * 16000 // 1000000, frames=960000)
    assert rate == 16000 and samples.shape == (960000, 4)
    f = np.fft.rfft(samples[:, 2].reshape(6, -1) * np.hanning(160000))
    f[:, :400] = 0
    f[:, 2501:] = 0
    return f / np.maximum(np.abs(f), 1.0e-30)


def landmarks(a, b, info=None):
    cc = np.abs(np.fft.irfft(a * b.conj()))[:, np.arange(-8000, 8001)]
    hits = []
    for x in cc:
        j = x.argmax()
        if x[j] > 0 and x[j] >= 2 * max(x[np.abs(np.arange(x.size) - j) > 320]):
            hits.append(j - 8000)
    if info and len(hits) >= 4 and max(hits) - min(hits) <= 160:
        t, lower, upper = info
        lag = median(hits) / 16
        limit = 280 / 1.5 + 5
        extra.append((t, lag, max(upper, lag) - min(lower, lag) <= 2 * limit))
    return np.array([len(hits), int(len(hits) >= 4 and max(hits) - min(hits) <= 160)])


out = {}
extra = []
for r, (lo, hi) in data:
    a, b = [spectrum(r, k) for k in "AB"]
    out.setdefault(r["day"], np.zeros(5, int))[:] += np.r_[
        1, landmarks(a, b, (r["start_utc"], lo, hi)), landmarks(a, np.roll(b, 3, 0))
    ]
print("date minutes blocks coherent shifted_blocks shifted_coherent")
for date, v in sorted(out.items()):
    print(date, *v)
print("sum", *sum(out.values()), "files checked", len(checked))

print("Post hoc: coherent UTC median_ms compatible_at_280 shortlisted")
for t, lag, ok in extra:
    print(t, "%.4f" % lag, int(ok), int(t in short))
print(
    "compatible",
    sum(ok for _, _, ok in extra),
    "shortlisted",
    sum(t in short for t, _, _ in extra),
)
