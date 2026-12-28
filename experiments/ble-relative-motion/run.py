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


def ray(values):
    az, el = np.radians(np.array(values)).T
    vec = np.array(
        [
            (np.cos(el) * np.cos(az)).sum(),
            (np.cos(el) * np.sin(az)).sum(),
            np.sin(el).sum(),
        ]
    )
    return vec / np.linalg.norm(vec)


def track(r):
    a, b, q = original(r)
    key = min(q)
    for j, (u, v) in enumerate(zip(*map(mod.split_bins, q[key]))):
        if min(len(u), len(v)) < 2:
            continue
        vec = []
        delays = []
        for h, i, k in zip([u, v], key[::2], key[1::2]):
            vec.append(
                [ray([a[0][i][x] for x, y in h]), ray([b[0][k][y] for x, y in h])]
            )
            delays.append(median(x - y for x, y in h) / 1000)
        yield j, np.array(vec), np.array(delays)


def angle(v):
    x, y = v
    dot = np.sum(x * y, axis=1)
    a = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    assert np.allclose(
        a, np.degrees(np.arctan2(np.linalg.norm(np.cross(x, y), axis=1), dot))
    )
    return a


out = []
for r in g.cases(root):
    if not r["group"]:
        continue
    t = r["start_utc"]
    data = [(j, angle(v)) for j, v, d in track(r)]
    chunks = [[v for j, v in data if j // 3 == k] for k in range(2)]
    ok = min(map(len, chunks)) >= 2
    x, y = (
        np.median(chunks[1], axis=0) - np.median(chunks[0], axis=0)
        if ok
        else (None, None)
    )
    out.append(
        dict(
            utc=t,
            short=int(t in short),
            early=len(chunks[0]),
            late=len(chunks[1]),
            A=x,
            B=y,
        )
    )
with (Path(sys.argv[2]) / "motion.csv").open("w") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(
        [
            {k: round(v, 6) if isinstance(v, float) else v for k, v in r.items()}
            for r in out
        ]
    )
assert len(out) == 143
for b in [1, 0]:
    z = [r for r in out if r["short"] == b and r["A"] is not None]
    dates = sorted(set(r["utc"][:10] for r in z))
    print(
        "short",
        b,
        "eligible",
        len(z),
        "of",
        sum(r["short"] == b for r in out),
        "days",
        len(dates),
    )
    print("day n MAE_deg (copy zero reverse) same3 opposite3")
    errors = []
    for day in dates:
        d = [r for r in z if r["utc"].startswith(day)]
        x, y = np.array([[r["A"], r["B"]] for r in d]).T
        err = np.abs([x - y, y, x + y]).mean(axis=1)
        errors.append(err)
        ok = np.minimum(abs(x), abs(y)) >= 3
        print(
            day,
            len(x),
            *["%.4f" % v for v in err],
            (ok & (x * y > 0)).sum(),
            (ok & (x * y < 0)).sum(),
        )
    err = np.array(errors)
    print("equal dates", *["%.4f" % v for v in err.mean(axis=0)])
    v = (err.sum(0) - err) / (len(err) - 1)
    print(
        "omissions beating both",
        np.sum((v[:, 0] < v[:, 1]) & (v[:, 0] < v[:, 2])),
        "of",
        len(v),
    )
    for limit in [1, 3, 5]:
        eligible = [r for r in z if min(abs(r["A"]), abs(r["B"])) >= limit]
        together = [r for r in eligible if r["A"] * r["B"] > 0]
        print(
            "cut",
            limit,
            "same",
            len(together),
            "on",
            len({r["utc"][:10] for r in together}),
            "days opposite",
            len(eligible) - len(together),
        )
    for r in sorted(
        (r for r in z if r["A"] * r["B"] > 0),
        key=lambda r: -min(abs(r["A"]), abs(r["B"])),
    )[:3]:
        print(r["utc"], "%.3f %.3f" % (r["A"], r["B"]))
