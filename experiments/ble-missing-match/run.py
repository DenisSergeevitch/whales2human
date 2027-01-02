"""Leave-day-out missing-track diagnostic on the T-3512 reduction."""

from collections import defaultdict, Counter
import cmath, csv, datetime, gzip, hashlib, math, sys
from pathlib import Path
from statistics import mean
from functools import lru_cache
from typing import NamedTuple

root = Path(sys.argv[1])
src = root / "table.csv.gz"
if (
    hashlib.sha256(src.read_bytes()).hexdigest()
    != "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
):
    raise ValueError(src)


def direction(z):
    return z / abs(z)


def split(d):
    return d >= "20191105"


class Row(NamedTuple):
    stamp: int
    index: int
    a: complex
    b: complex
    za: float
    zb: float


tracks = defaultdict(list)
with gzip.open(src, "rt") as h:
    for idx, r in enumerate(csv.DictReader(h)):
        d = r["recording_384"].split(".")[1][:8]
        stamp = round(float(r["time"]) * 10)
        assert (
            datetime.datetime.fromtimestamp(stamp / 10, datetime.timezone.utc).strftime(
                "%Y%m%d"
            )
            == d
        )
        key = (d, r["recording_384"], r["recording_705"], r["whale"])
        a, b = [
            cmath.rect(
                float(r["distance_" + k]), math.radians(float(r["bearing_" + k]))
            )
            for k in ["384", "705"]
        ]
        assert abs(a) > 0 and abs(b) > 0
        tracks[key].append(
            Row(stamp, idx, a, b, float(r["depth_384"]), float(r["depth_705"]))
        )
days = sorted({k[0] for k in tracks})
files = {d: {f for k in tracks if k[0] == d for f in k[1:3]} for d in days}
assert sum(map(len, files.values())) == len(set().union(*files.values()))
queries = defaultdict(list)
for key, items in tracks.items():
    for q in sorted(items):
        candidates = {}
        for k, v in tracks.items():
            if k[:3] != key[:3]:
                continue
            p = min(v, key=lambda r: (abs(q.stamp - r.stamp), r.index))
            if abs(q.stamp - p.stamp) <= 300:
                candidates[k] = p
        if len(candidates) > 1:
            assert q == candidates[key]
            queries[key[0]].append((key, q, candidates))
            break


@lru_cache(None)
def model(train):
    # Equal track mass, equal rows within track.
    group = [v for k, v in tracks.items() if k[0] in train]
    offset = direction(
        sum(direction(sum(direction(r.b / r.a) for r in v)) for v in group)
    )
    w = [(r, 1 / len(v) / len(group)) for v in group for r in v]
    x, y = [sum(getattr(r, k) * p for r, p in w) for k in ["a", "b"]]
    u = direction(sum((r.a - x).conjugate() * (r.b - y) * p for r, p in w))
    return u, y - u * x, offset


def distance(f, q, r, mode):
    u, v, offset = f
    if mode == "angle":
        return abs(math.degrees(cmath.phase(r.b / (q.a * offset))))
    pred = u * q.a + v
    return math.hypot(
        math.degrees(cmath.phase(r.b / pred)) / 2.5,
        math.log(abs(r.b) / abs(pred)) / 0.12,
        (q.za - r.zb) / 100 if mode == "full" else 0.0,
    )


@lru_cache(None)
def score(day, train, mode):
    assert day not in train and train
    f = model(train)
    results = []
    for key, q, candidates in queries[day]:
        # No feature of a deleted candidate enters the remaining scores.
        intact = sorted((distance(f, q, r, mode), k) for k, r in candidates.items())
        masked = sorted(
            (distance(f, q, r, mode), k) for k, r in candidates.items() if k != key
        )
        assert masked == [z for z in intact if z[1] != key]
        results.append((key, intact, masked))
    return results


def select(options, cut, inclusive):
    if not options:
        return None
    d, k = options[0]
    if len(options) > 1 and options[1][0] - d <= 1e-10:
        return None
    return k if d < cut or (inclusive and d == cut) else None


def evaluate(panel, mode, constant=None, show=False):
    out = []
    for d in sorted(queries):
        if d not in panel:
            continue
        train = tuple(t for t in panel if t != d)
        cut = constant
        if cut is None:
            impostors = []
            for t in train:
                rest = tuple(x for x in train if x != t)
                if queries.get(t) and rest:
                    impostors.extend(m[0][0] for _, _, m in score(t, rest, mode))
            cut = (
                sorted(impostors)[len(impostors) // 20]
                if len(train) >= 2 and impostors
                else -1.0
            )
        rows = []
        for key, intact, masked in score(d, train, mode):
            choice = select(intact, cut, constant is not None)
            sub = select(masked, cut, constant is not None)
            rows.append(
                (
                    key,
                    choice == key,
                    choice is not None and choice != key,
                    choice is None,
                    sub is not None,
                    1 / len(intact),
                )
            )
        if show:
            print(d, mode, f"{cut:.6f}", *counts(rows))
        out.extend(rows)
    return out


def counts(rows):
    return [len(rows)] + [sum(z[i] for z in rows) for i in range(1, 5)]


def rates(rows):
    n, c, w, h, m = counts(rows)
    return [c / n, m / n, c / (c + w) if c + w else 0.0]


def ok(rows):
    n, c, w, h, m = counts(rows)
    return 2 * c >= n and 10 * m <= n and 10 * c >= 9 * (c + w)


def fmt(a):
    return " ".join(f"{v:.4f}" for v in a)


def summary(tag, rows):
    print(tag, *counts(rows), "rates correct substitute precision", fmt(rates(rows)))
    for j, unit in [(1, "date"), (3, "file_pair")]:
        groups = defaultdict(list)
        for r in rows:
            groups[r[0][:j]].append(r)
        print(
            unit,
            len(groups),
            "equal unit means of correct wrong hold substitute chance",
            fmt(
                [
                    mean(mean(float(z[i]) for z in group) for group in groups.values())
                    for i in range(1, 6)
                ]
            ),
        )


if __name__ == "__main__":
    assert (
        select([(1, 0), (1, 1)], 2, False) is None
        and select([(1, 0)], 1, False) is None
    )
    assert select([], 2, False) is None
    print(
        "rows tracks pairs dates queries query_dates",
        sum(map(len, tracks.values())),
        len(tracks),
        len({k[1:3] for k in tracks}),
        len(days),
        sum(map(len, queries.values())),
        len(queries),
    )
    early, late = ([d for d in days if split(d) == k] for k in [False, True])
    print("ordering n correct wrong held substitutes")
    for panel, name, reference in [
        (days, "pooled", [178, 25, 58, 95, 60]),
        (early, "early", [145, 125, 17, 3, 68]),
    ]:
        result = evaluate(panel, "angle", 15.0)
        print("T3536", name, *counts(result))
        assert counts(result) == reference
    ranks = Counter()
    probabilities = []
    for d in sorted(queries):
        train = tuple(z for z in days if z != d and split(z) == split(d))
        for key, intact, masked in score(d, train, "full"):
            ranks[[k for v, k in intact].index(key) + 1] += 1
            probabilities.append(1 / len(intact))
    print(
        "ranks",
        sorted(ranks.items()),
        "query-weighted uniform chance",
        fmt([mean(probabilities)]),
    )
    for mode, cut, tag in [
        ("angle", 15.0, "epoch15"),
        ("full", math.inf, "nearest"),
        ("angle", None, "calibrated_angle"),
        ("flat", None, "no_depth"),
        ("full", None, "primary"),
    ]:
        out = []
        for panel, epoch in [(early, "early"), (late, "late")]:
            z = evaluate(panel, mode, cut, cut is None)
            print(tag, epoch, *counts(z))
            out += z
        summary(tag, out)
        if tag == "primary":
            verdict = ok(out) and len(out) >= 20 and len(queries) >= 5
            for d in sorted(queries):
                remain = [r for r in out if r[0][0] != d]
                print("omit", d, *counts(remain), fmt(rates(remain)), ok(remain))
                verdict = verdict and ok(remain)
            print("stable", verdict)
