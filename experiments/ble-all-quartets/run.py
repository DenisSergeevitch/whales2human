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


s = module("stable", "4c70ddac0130ae502012e769fa32c54840845d096a062f215543e7d112cfb61d")
labels = index(
    "decisions.csv", "42b62ce693707a4fa57bc169dad157447312f6acb6849683758b0c4390d4bd43"
)
tilts = index(
    "tilts.csv", "0ca596154dc99b459938bbad3167e38e8910067aa5306f90eecb2e97e2b68d02"
)


def rawsets(r):
    b = g.group(mod, g.marks(root, r, "B"))
    for key, orientation in [("raw_old", (18.2, 170)), ("raw_new", (24.2, 178))]:
        a = g.group(mod, g.marks(root, r, "A", orientation))
        q = g.pairs(mod, a, b)
        assert str(min(q, default="")) == tilts[r["start_utc"]][key]
        yield key, a, b, q


from itertools import product

tails = module(
    "tails", "de7bfbfd5d23abf8ed503a5e5636ac3e9a93b6249888496c12a99dc94400fbfa"
)
pre = index(
    "minutes.csv", "9546f68095c0495cad92f721739698684199f4ccd8d9b234bf908ac5b6313dc8"
)
threshold = s.thresholds(pre)
za, zb = [mod.load(root, k)[4] for k in [mod.A, mod.B]]


def depth(r, q):
    i, j, k, l = q
    m = int(r["minute"])
    n = (g.offset(r, "B") // mod.US + 29) // 60
    a, c = [za.get((r["A"], w, m), (None, None)) for w in (i, k)]
    b, d = [zb.get((r["B"], w, n), (None, None))[0] for w in (j, l)]
    if None in (*a, *c, b, d):
        return False
    return (
        max(a[1], c[1]) <= 4000
        and abs(a[0] - c[0]) >= 100
        and (a[0] - c[0]) * (b - d) > 0
        and abs(b - d) >= 50
    )


def sound(stamp):
    f = "AMAR384." + stamp + ".flac"
    p = root / "audio" / f
    g.checked(p, tails.pins[f])
    x, fs = tails.sf.read(p)
    assert fs == 16000
    y = tails.sosfiltfilt(tails.sos, x, axis=0)
    return x, np.einsum("ij,ij->i", y, y)


def clear(r, k, old, audio):
    t = r["start_utc"]
    ratios = [
        tails.score(*audio, np.array([x for x, y in h]) / 1e6 + int(r["minute"]) * 60)[
            -1
        ]
        for h in old[k]
    ]
    if k == min(old):
        assert all(
            str(x) == pre[t][key + "_ratio"]
            or (x != "" and float(pre[t][key + "_ratio"]) == x)
            for x, key in zip(ratios, ["first", "second"])
        )
    return "" not in ratios and max(ratios) <= threshold[t[:10]]


def strict(a, b, q, pairs, early):
    if q not in early or not mod.late(q, early[q], a, b):
        return False
    h, k = map(mod.split_bins, pairs)
    if not (mod.contrast(h, k) and mod.cones(q, h, k, a, b)["cone10"]):
        return False
    return abs(mod.features(h, k, b, q[1], q[3])["d_ms"]) <= 2 * 280 / 1.5 + 10


rows = []
loaded = None
for r in g.cases(root):
    t = r["start_utc"]
    a, b, F = original(r)
    E = mod.quartets(a, b, True)
    O, N = [z[-1] for z in rawsets(r)]
    valid = [key for key, p in F.items() if strict(a, b, key, p, E)]
    votes = []
    passed = {}
    for key, old, new in product(valid, O, N):
        if not s.compare(F[key], O[old], N[new])[4]:
            continue
        if loaded != r["A"]:
            audio = sound(r["A"])
            loaded = r["A"]
        if old not in passed:
            passed[old] = clear(r, old, O, audio)
        if passed[old]:
            votes.append((key, old, new))
    surviving = sorted(set(k for k, _, _ in votes))
    dep = [k for k in surviving if depth(r, k)]
    first = bool(votes and min(F) == min(E) and (min(F), min(O), min(N)) in votes)
    assert first == (t in short)
    if first:
        assert int(depth(r, min(F))) == int(short[t]["depth_order_pass"])
    allpass = len(F) == len(E) == 1 and bool(votes) and len(votes) == len(O) * len(N)
    rows.append(
        dict(
            utc=t,
            full=len(F),
            early=len(E),
            old=len(O),
            new=len(N),
            strict=len(valid),
            votes=len(votes),
            first=int(first),
            any=int(bool(votes)),
            unique=int(len(surviving) == 1),
            multiple=int(len(surviving) > 1),
            invariant=int(allpass),
            depth=int(bool(dep)),
            IDs=str(surviving),
            depthIDs=str(dep),
        )
    )
with (Path(sys.argv[2]) / "choices.csv").open("w") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
keys = (
    "full early old new strict votes first any unique multiple invariant depth".split()
)
print("date minutes", *keys)
for date in [""] + sorted(set(r["utc"][:10] for r in rows)):
    z = [r for r in rows if r["utc"].startswith(date)]
    print(date or "all", len(z), *[sum(r[k] for r in z) for k in keys])
for lab in ["unique", "multiple", "invariant", "depth"]:
    print("of 17", lab, sum(r[lab] for r in rows if r["first"]))
for r in rows:
    if r["depth"] or r["multiple"]:
        print(r["utc"], r["IDs"], "depth", r["depthIDs"], "first", r["first"])
