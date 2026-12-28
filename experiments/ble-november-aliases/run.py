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


from itertools import product


def lag(h):
    return median(x - y for x, y in h) / 1000


def peaks(a, b):
    x, y = sorted(a), sorted(b)
    starts = {i - j for i in x for j in y if abs(i - j) < 2000000}
    found = [(s, mod.fixed(x, y, s, s + 30000)) for s in starts]
    kept = {}
    for s, h in sorted(found, key=lambda z: (-len(z[1]), z[0])):
        if len(h) >= 12 and all(abs(s - d) > 100000 for d in kept):
            kept[s] = h
    return kept


def recover(raw, h, shift=0):
    angles = []
    for row in h:
        marks = []
        for t, (times, az, el) in zip(row, raw):
            k = min(
                range(len(times)), key=lambda j: (abs(times[j] - t - shift), times[j])
            )
            if abs(times[k] - t - shift) <= 2000:
                marks.append(float(el[k]))
        if len(marks) == 2:
            angles.append(marks)
    return len(angles), [round(median(v), 2) for v in zip(*angles)]


limit = 2 * 280 / 1.5 + 10
for r in g.cases(root):
    if r["A"] != "20191105T184618Z" or r["minute"] not in ("1", "2"):
        continue
    a, b, q = original(r)
    key = min(q)
    assert key == (0, 10, 1, 2)
    h1, h2 = q[key]
    print(
        r["start_utc"],
        "A B, matches, lag ms, raw hits and elevations A/B, shifted hits, possible peaks n and lag ms",
    )
    raw = [g.marks(root, r, "A", (24.2, 178)), g.marks(root, r, "B")]
    options = []
    for (i, j), h in zip(zip(key[::2], key[1::2]), q[key]):
        assert mod.detect(sorted(a[0][i]), sorted(b[0][j]), 12) == h
        choices = peaks(a[0][i], b[0][j])
        print(
            i,
            j,
            len(h),
            lag(h),
            *recover(raw, h),
            recover(raw, h, 350000)[0],
            [(len(z), lag(z)) for z in choices.values()],
        )
        options.append(choices)
    viable = [
        (-len(u) - len(v), abs(lag(u) - lag(v)), s, t)
        for (s, u), (t, v) in product(*(z.items() for z in options))
        if len(u) >= 0.8 * len(h1)
        and len(v) >= 0.8 * len(h2)
        and mod.shared(u, v) >= 3
        and abs(lag(u) - lag(v)) <= limit
    ]
    print("direct compatible", len(viable), min(viable, default=None))
    gaps = []
    print("bin contrast_ms min_baseline_m nearest_A_pair_ms")
    for j, (u, v) in enumerate(zip(mod.split_bins(h1), mod.split_bins(h2))):
        if min(len(u), len(v)) < 2:
            continue
        d = lag(u) - lag(v)
        gaps.append(d)
        print(
            j,
            round(d, 4),
            round(max(0, abs(d) - 10) * 0.75, 3),
            min(abs(x[0] - y[0]) for x in u for y in v) / 1000,
        )
    assert abs(median(gaps) - float(r["d_ms"])) < 1e-7
    print(
        "over",
        sum(abs(d) > limit for d in gaps),
        "of",
        len(gaps),
        "median ms",
        round(median(gaps), 4),
    )
