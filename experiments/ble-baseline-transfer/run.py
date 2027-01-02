import csv, gzip, hashlib, sys, importlib.util
from pathlib import Path
from collections import Counter
import numpy as np

root = Path(sys.argv[1])


def pinned(name, digest):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


def records(name, digest):
    with pinned(name, digest).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


src = pinned(
    "other/scale.py", "964d68c158a923fba39af2071a5202150657cb5eec7db319f847347da54e71cc"
)
tab = pinned(
    "other/table.csv.gz",
    "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee",
)
spec = importlib.util.spec_from_file_location("scale", src)
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
T = A.Table(tab)
with gzip.open(tab, "rt") as h:
    keys = [
        tuple(row["recording_" + z].split(".")[1] for z in ("384", "705"))
        for row in csv.DictReader(h)
    ]
day = np.array([p[0][:8] for p in keys])
assert len(keys) == len(T.w) and np.array_equal(day >= "20191105", T.late)
panel = records(
    "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
)
assert len(panel) == 570

from datetime import datetime, timedelta

rows = sorted(
    (r for r in panel if r["d_ms"]), key=lambda r: (r["A"], r["B"], int(r["minute"]))
)
for r in rows:
    dt = datetime.strptime(r["A"], "%Y%m%dT%H%M%SZ") + timedelta(
        seconds=int(r["minute"]) * 60 - 51
    )
    assert dt.strftime("%Y%m%d") == r["day"]
pairs = [(r["A"], r["B"]) for r in rows]
pairs_unique = sorted(set(pairs))
pday = np.array([a[:8] for a, b in pairs_unique])
n = Counter(pairs)
P = np.array([pairs_unique.index(k) for k in pairs])
dates = np.array([r["day"] for r in rows])
uniq = np.unique(dates)
same = np.array([k in set(keys) for k in pairs_unique])
print(
    "pairs, days, rows: timing",
    len(n),
    len(uniq),
    len(rows),
    "parallax",
    len(set(keys)),
    len(set(day)),
    len(keys),
)
print("shared pairs/days", sum(same), len(set(uniq) & set(day)))
for name, a, b in [("timing", pairs, keys), ("parallax", keys, pairs)]:
    print(
        name,
        "rows in shared pairs",
        sum(k in set(b) for k in a),
        "rows outside",
        sum(k not in set(b) for k in a),
    )
# A given day, file pair and within-pair minute receive nested equal weights.
weights = np.array([1 / (n[k] * sum(pday == k[0][:8])) for k in pairs])
assert all(abs(weights[dates == d].sum() - 1) < 1e-10 for d in uniq)
X = np.array([[float(r[k]) for k in ("local_x", "local_y")] for r in rows])
y = np.array([1.5 * float(r["d_ms"]) for r in rows])
rad = np.radians(np.arange(3600) / 10)
U = np.stack([np.cos(rad), np.sin(rad)])
project = X @ U
start = np.flatnonzero(np.r_[True, np.diff(P) > 0])
assert np.array_equal(P[start], np.arange(len(start)))


def lengths(mask):
    u = A.some(T, mask)
    assert u.late.any() and (~u.late).any()
    A.sense(u)
    f = A.fit(u, u.w, A.HOW)
    if not f.success:
        raise ValueError("fit did not converge")
    return float(np.linalg.norm(f.x[:2]))


def whole(err):
    return np.maximum.reduceat(err, start, axis=0) <= 43.0 + 1e-9


def profiles():
    for L in [89.037, 250, 273, 280, 281, 296]:
        ok = whole(abs(project * L - y[:, None])).sum(0)
        print("profile", L, "best", int(ok.max()), "first heading", ok.argmax() / 10)
    print("pooled length %.3f" % lengths(np.ones(len(day), bool)))


def test():
    names = ["transfer", "archive", "250", "280", "reversed"]
    print("day n L heading_deg | hits and MAE_ms in order:", *names)
    results = []
    losses = []
    checks = []
    for d in uniq:
        train = dates != d
        hold = pday == d
        # Remove full IDs as well as the calendar day in both tables.
        assert not (
            set(np.array(keys, dtype="U")[day != d, 0])
            & {k[0] for i, k in enumerate(pairs_unique) if hold[i]}
        )
        L = lengths(day != d)
        chosen = []
        for m in [L, 89.037, 250, 280]:
            costs = weights[train] @ abs(project[train] * m - y[train, None])
            k = int(costs.argmin())
            if not chosen:
                heading = k / 10
            chosen.append(m * U[:, k])
        v = np.array(chosen + [-chosen[0]])
        errors = abs(X @ v.T - y[:, None])
        hits = whole(errors)
        loss = weights[~train] @ errors[~train] / 1.5
        losses.append(loss)
        for i in np.flatnonzero(hold):
            assert np.array_equal(hits[i], np.all(errors[P == i] <= 43 + 1e-9, axis=0))
            # Recompute each projection via polar coordinates, including sign.
            for j, b in enumerate(v):
                a = X[P == i]
                p = (
                    np.linalg.norm(a, axis=1)
                    * np.linalg.norm(b)
                    * np.cos(np.arctan2(a[:, 1], a[:, 0]) - np.arctan2(b[1], b[0]))
                )
                assert np.allclose(
                    abs(p - y[P == i]), errors[P == i, j], atol=1e-9, rtol=0
                )
            checks.append([*pairs_unique[i], int(same[i]), *map(int, hits[i])])
        results.append(hits[hold].sum(0))
        print(
            d,
            int(hold.sum()),
            "%.3f %.1f" % (L, heading),
            *results[-1],
            *[round(float(x), 3) for x in loss],
        )
    assert len(checks) == len(n)
    hits = np.array(results)
    err = np.array(losses)
    print("totals", *hits.sum(0), "mean MAE_ms", *["%.3f" % v for v in err.mean(0)])
    print(
        "fraction of pairs passing, equal dates",
        *[
            "%.4f" % v
            for v in np.mean(
                hits / np.array([sum(pday == d) for d in uniq])[:, None], axis=0
            )
        ],
    )
    extra = [q[3:] for q in checks if not q[2]]
    print(
        "timing-only pairs",
        len(extra),
        *(np.sum(extra, axis=0) if extra else ["no comparison"]),
    )
    wins = sum(err[:, 0] < err[:, 1])
    print(
        "days with less error than archive",
        wins,
        "useful",
        bool(
            hits[:, 0].sum() - hits[:, 1].sum() >= 10
            and 3 * wins >= 2 * len(uniq)
            and err[:, 0].mean() < min(err[:, 1].mean(), err[:, 4].mean())
        ),
    )
    for d in uniq:
        keep = uniq != d
        h = hits[keep].sum(0)
        z = err[keep].mean(0)
        print(
            "omit",
            d,
            "transfer minus archive",
            h[0] - h[1],
            "pairs %.3f ms" % (z[0] - z[1]),
        )
    with (root / "pair-scores.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["A", "B", "in_other", *names])
        w.writerows(checks)


if __name__ == "__main__":
    profiles()
    test()
