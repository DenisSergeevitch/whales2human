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


from itertools import combinations, product
from math import cos, sin, radians, dist
from collections import defaultdict


def edge(x, y):
    # Sorted integer times in microseconds. Keep the legacy greedy alignment.
    z = np.subtract.outer(np.asarray(x, dtype=np.int64), np.asarray(y, dtype=np.int64))
    ds = np.sort(z[np.abs(z) < 2000000])
    if len(ds) < 12:
        return None
    start, pos = np.unique(ds, return_index=True)
    counts = np.searchsorted(ds, start + 30000) - pos
    best = counts.argmax()
    a = int(start[best])
    rival = counts[abs(start - a) > 100000].max(initial=0)
    if 4 * counts[best] < 5 * rival:
        return None
    h = mod.fixed(x, y, a, a + 30000)
    if len(h) < 12:
        return None
    gaps = [i - j for i, j in h]
    m = median(gaps)
    if median(abs(t - m) for t in gaps) > 8000:
        return None
    return h


def bins_for(h):
    bins = defaultdict(list)
    for x, y in h:
        bins[x // 10000000].append((x, y))
    return {b: v for b, v in bins.items() if len(v) >= 2}


def score(pair, n):
    lo, hi = sorted(map(len, pair))
    return (-lo, -n, -lo - hi)


def projection(marks, h):
    xy = [(radians(marks[x][0]), radians(marks[x][1])) for x, y in h]
    return tuple(sum(f(b) * cos(e) for b, e in xy) / len(xy) for f in (cos, sin))


def required(separation, delay_us):
    # Smallest L in metres consistent with this particular upper bound.
    limit = min(2, separation + 4 * sin(radians(5)))
    return max(0, abs(delay_us) - 10000) * 0.0015 / limit


def select(a, b, old):
    out = {}
    if old:
        out["first"] = (min(old), old[min(old)])

        def order(q):
            u, v = map(bins_for, old[q])
            return score(old[q], len(u.keys() & v.keys())), q

        k = min(old, key=order)
        out["ranked"] = (k, old[k])
    links = {}
    for i, j in product(sorted(a[0]), sorted(b[0])):
        h = edge(sorted(a[0][i]), sorted(b[0][j]))
        if h:
            w = {t: (s.lag(z), projection(a[0][i], z)) for t, z in bins_for(h).items()}
            if len(w) >= 3:
                links[i, j] = h, w
    choices = []
    for (i, j), (k, l) in combinations(links, 2):
        if i == k or j == l:
            continue
        if mod.angle(a[1][i], a[1][k]) < 15 or mod.angle(b[1][j], b[1][l]) < 15:
            continue
        (h, u), (f, v) = links[i, j], links[k, l]
        good = u.keys() & v.keys()
        if len(good) < 3:
            continue
        length = max(required(dist(u[t][1], v[t][1]), u[t][0] - v[t][0]) for t in good)
        choices.append((score((h, f), len(good)), (i, j, k, l), length, (h, f)))
    for _, key, length, pair in sorted(choices):
        for tag, L in [("free", float("inf")), ("L280", 280), ("L89", 89.037)]:
            if length <= L:
                out.setdefault(tag, (key, pair))
    return out


methods = ["first", "ranked", "free", "L280", "L89"]


def rotate(b, k):
    return {
        j: {(t + k * mod.US) % mod.MIN: v for t, v in d.items()}
        for j, d in b[0].items()
    }, b[1]


def test(r):
    utc = r["start_utc"]
    decisions = defaultdict(list)
    for tilt, a, b, q in rawsets(r):
        decisions["real"].append(select(a, b, q))
        for name, k in [("plus", 20), ("minus", -20)]:
            z = rotate(b, k)
            decisions[name].append(select(a, z, g.pairs(mod, a, z)))
    target = s.picked(original(r)[2])
    subset = "short" if utc in short else ("primary" if target else "unlabelled")
    row = {"utc": utc, "panel": subset}
    for tag in methods:
        for ctrl, views in decisions.items():
            row[tag + "_" + ctrl] = int(all(tag in v for v in views))
        for name, v in zip(["old", "new"], decisions["real"]):
            row[tag + "_" + name] = (
                "-".join(str(n) for n in v[tag][0]) if tag in v else ""
            )
        chosen = [v[tag][1] if tag in v else None for v in decisions["real"]]
        row[tag] = s.compare(target, *chosen)[4] if target else ""
    assert int(row["first"] or 0) == int(labels[utc]["agreement"])
    return row


def report(rows):
    print("panel n method proposals +20 -20 recovered gain loss")
    total = lambda z, k: sum(r[k] for r in z)
    for name in ["primary", "short", "unlabelled", "all"]:
        z = [r for r in rows if name == "all" or r["panel"] == name]
        good = [r for r in z if r["first"] != ""]
        for tag in methods:
            perf = (
                [
                    total(good, tag),
                    sum(r[tag] > r["first"] for r in good),
                    sum(r[tag] < r["first"] for r in good),
                ]
                if good
                else ["-"] * 3
            )
            print(
                name,
                len(z),
                tag,
                *[total(z, tag + "_" + k) for k in ("real", "plus", "minus")],
                *perf,
            )
    z = [r for r in rows if r["panel"] == "primary"]
    assert len(z) == 126 and sum(r["panel"] == "short" for r in rows) == 17
    delta = total(z, "L280") - total(z, "first")
    sham = [
        total(rows, "L280_" + k) - total(rows, "first_" + k) for k in ("plus", "minus")
    ]
    print("date primary", *methods, "net with date omitted")
    for day in sorted({r["utc"][:10] for r in z}):
        a = [r for r in z if r["utc"].startswith(day)]
        print(
            day,
            len(a),
            *[total(a, k) for k in methods],
            delta - total(a, "L280") + total(a, "first"),
        )
    print(
        "primary net",
        delta,
        "extra shifted",
        *sham,
        "useful",
        delta >= 7 and max(sham) <= 2,
    )
    print(
        "physics vs free on primary: gained lost",
        sum(r["L280"] > r["free"] for r in z),
        sum(r["L280"] < r["free"] for r in z),
    )


if __name__ == "__main__":
    import multiprocessing

    # Opposing rays saturate the factor of two. For a 310 ms
    # difference, subtract 10 ms slack, leaving 225 m minimum.
    assert required(2, 310000) == 225
    assert required(0, 310000) > 280 and required(0, -10000) == 0
    t = [i * 1030000 + 100000 for i in range(48)]
    w = [x + 50000 for x in t]
    assert edge(t, w) is None  # perfectly periodic pulses have strong rivals
    t = [i * 700000 + i * i * 9300 + 100000 for i in range(48)]
    w = [x + 50000 for x in t]
    assert edge(t, w) == list(zip(t, w))
    with multiprocessing.get_context("fork").Pool(4) as pool:
        rows = pool.map(test, g.cases(root))
    assert len(rows) == 228
    with (Path(sys.argv[2]) / "assignments.csv").open("w") as h:
        writer = csv.DictWriter(h, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report(rows)
