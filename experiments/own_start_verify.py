"""T02 #1341. Reconstruct the two original clocks from CSV and MAT and refit with BFGS."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

if not __debug__:
    raise RuntimeError("Run without -O")

D = 10**7
E = Path(__file__).parent
TRAIN = {61, 78, 85, 90, 106, 114, 119}


def read(root):
    paths = {}
    for manifest in ("inputs", "dive-depth"):
        for line in (E / (manifest + ".sha256")).read_text().splitlines():
            h, k = line.split()
            if k == "S01/sperm-whale-dialogues.csv" or (
                manifest == "dive-depth" and k.startswith(("S19A/", "S06/"))
            ):
                p = root / k
                assert hashlib.sha256(p.read_bytes()).hexdigest() == h
                paths[p.name[5:9] if k.startswith("S06/") else k.split("/")[0]] = p

    def rows(name):
        with paths[name].open(encoding="utf-8-sig", newline="") as src:
            yield from csv.DictReader(src)

    section = [(Decimal(r["TsTo"]), r["REC"][6:9]) for r in rows("S01") if r["REC"][:6] == "sw061b"]
    records = defaultdict(list)
    bad = set()
    marked = defaultdict(list)
    for i, r in enumerate(rows("S19A"), 2):
        rec = r["REC"]
        at = Decimal(r["TsTo"])
        if rec == "sw061b00":
            (suffix,) = {s for t, s in section if abs(at - t) <= Decimal(".0001")}
            rec += "-" + suffix
        seq = [round(D * at)]
        for j in range(1, int(r["nClicks"])):
            seq.append(seq[-1] + round(Decimal(r.get("ICI" + str(j)) or "0") * D))
        who = int(float(r["Focal"])) if r["Focal"] else -1
        gaps = np.diff(seq)
        if (
            who < 0
            or len(gaps) == 0
            or min(gaps) <= 0
            or abs(sum(gaps) / D - float(r["Duration"])) > 0.0005
        ):
            bad.add(i)
        elif who:
            marked[rec[:5], len(seq)].append((rec[:6], i, gaps))
        records[rec].append((i, who, seq))
    for group in marked.values():
        for tag, i, g in group:
            if any(u != tag and max(abs(g - h)) <= 20000 for u, _, h in group):
                bad.add(i)
    return paths, records, bad


def read_trace(path, tag):
    release = {
        "061b": 26830,
        "078a": 35600,
        "085a": 34260,
        "090b": 32485,
        "106a": 30655,
        "106b": 32175,
        "114b": 23390,
        "119a": 33470,
        "119b": 31620,
    }
    m = loadmat(path, squeeze_me=True, variable_names=["A", "M", "fs", "p"])
    hz, z = m["fs"], m["p"]
    cap = min(release.get(tag, 10**6) - 30, len(z) / hz - 60)
    b = m["M"]
    with np.errstate(invalid="ignore"):
        b = b / np.sqrt((b * b).sum(axis=1))[:, None]
    return np.rint(np.arange(len(z)) * D / hz).astype(np.int64), z, cap, (m["A"], b)


def summaries(data, i, j, k):
    parts = []
    for array in data:
        x = array[i:k]
        en = np.linalg.norm(x[1:] - x[:-1], axis=1) ** 2

        def lrms(a):
            return np.log(np.sqrt(sum(a) / len(a)) + 1e-12)

        parts.append(
            [
                lrms(en),
                np.log(np.linalg.norm(x[-1] - x[0]) + 1e-12),
                lrms(en[j - i :]) - lrms(en[: j - i - 1]),
                max(en) / (sum(en) + 1e-24),
            ]
        )
    return np.array(parts).T.flatten().tolist()


def rebuild(root):
    paths, recs, bad = read(root)
    previous = None
    for rec, rows in sorted(recs.items()):
        tag = rec[2:6]
        if tag != previous:
            clock, z, cap, data = read_trace(paths[tag], tag)
            previous = tag
        first = min(q[0] for _, _, q in rows)
        last = max(q[-1] for _, _, q in rows)
        for t in range(
            ((first + D + D // 2 - 1) // (D // 2)) * (D // 2), last - 3 * D // 2 + 1, D // 2
        ):
            # Erase future clicks for all history summaries.
            if t / D >= cap or t <= 2 * D:
                continue
            if any(i in bad and q[-1] >= t - 5 * D and q[0] < t + 1.5 * D for i, _, q in rows):
                continue
            past = [(w, [u for u in q if u < t]) for _, w, q in rows if q[0] < t]
            if not any(q[0] >= t - 5 * D for w, q in past):
                continue
            if any(q[-1] >= t - D for w, q in past if w == 1):
                continue
            x = []
            for w in (1, 0):
                a = sorted(q[0] for u, q in past if w == u)
                c = [q[-1] for u, q in past if w == u]
                x.extend(
                    [
                        sum(i >= t - 5 * D for i in a),
                        min([5] + [(t - i) / D for i in a]),
                        min([5] + [(t - i) / D for i in c]),
                    ]
                )
                if w:
                    x.append(min(5, (a[-1] - a[-2]) / D) if len(a) >= 2 else 5.0)
            i, j, k, later, end = np.searchsorted(clock, t - np.arange(4, -1, -1) * (D // 2))
            x += (
                summaries(data, i, j, k)
                + [z[k - 1], z[k - 1] - z[i - 1]]
                + summaries(data, k, later, end)
            )
            if np.isfinite(x).all():
                targets = [
                    (line, q[0] - t) for line, w, q in rows if w == 1 and t <= q[0] < t + 1.5 * D
                ]
                yield (rec, t), x, targets


def fit(x, y, test):
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1

    def matrix(v):
        return np.c_[np.ones(len(v)), (v - mu) / sd]

    a = matrix(x)

    def objective(w):
        logits = a @ w
        reg = 10 * np.r_[0.0, w[1:]]
        return (
            np.logaddexp(0.0, logits).sum() - y @ logits + 0.5 * w @ reg,
            a.T @ (expit(logits) - y) + reg,
        )

    res = minimize(objective, np.zeros(a.shape[1]), method="BFGS", jac=True, options={"gtol": 1e-8})
    assert np.abs(res.jac).max() < 1e-4
    p = expit(matrix(test) @ res.x)
    return p, p > np.percentile(expit(a @ res.x), 90)


def same_targets(rows):
    """Post hoc. Compare the original predictions where both clocks scored the same target."""
    lead = rows["test"]
    same, eligible = [], set()
    for (rec, t), now in rows["immediate"].items():
        old = lead.get((rec, t - D))
        if old is not None:
            assert old["ahead"] == now["near"]
            same.append((rec[:5], now["near"], old["p"], now["p"]))
            if now["near"]:
                eligible.add((rec, t))
    losses = []
    for day in sorted({s[0] for s in same}):
        losses.append(
            np.mean([(y - np.array([p, q])) ** 2 for date, y, p, q in same if day == date], axis=0)
        )
    print("retrospective common target bins", len(same), len(eligible), len(losses))
    print("common loss, one second then immediate", np.mean(losses, axis=0))
    for label, record in rows.items():
        print(
            "coverage",
            label,
            "tags",
            len({r[:6] for r, t in record}),
            "RECs",
            len({r for r, t in record}),
        )


def main(root, file):
    rows = defaultdict(dict)
    for r in map(json.loads, file):
        rows[r["run"]][r["rec"], r["t"]] = r
    same_targets(rows)
    train, test = [], []
    for key, x, targets in rebuild(root):
        early = int(key[0][2:5]) in TRAIN
        orig = rows["development" if early else "test"].pop(key)
        np.testing.assert_allclose(x, orig["state"] + orig["movement"], atol=1e-8, rtol=0)
        pair = [[i for i, d in targets if D <= d < 1.5 * D], [i for i, d in targets if d < D // 2]]
        assert [int(bool(q)) for q in pair] == [orig["ahead"], orig["near"]]
        (train if early else test).append((key, x, pair, targets, orig))
    assert not rows["development"] and not rows["test"]
    print("verified features and targets", len(train), len(test))
    a, b = [np.array([r[1] for r in panel]) for panel in (train, test)]
    for j in (0, 1):
        field = "immediate" if j else "test"
        y, yy = [np.array([int(bool(r[2][j])) for r in panel]) for panel in (train, test)]
        audit = [rows[field].pop(r[0]) if j else r[4] for r in test]
        ids = [i for r in test for i in r[2][j]]
        print(field, "positive bins, rows, distinct", sum(yy), len(ids), len(set(ids)))
        for m, ix in enumerate((slice(17, None), slice(None, 17), slice(None)), 1):
            p, alarm = fit(a[:, ix], y, b[:, ix])
            err = np.max(abs(p - np.array([r["p"][m] for r in audit])))
            assert err < 1e-6 and np.array_equal(alarm, [r["flag"][m] for r in audit])
            print(field, m, "max delta", err, "hits, false", sum(yy * alarm), sum((1 - yy) * alarm))
        print(
            "offset in 100 ms bins, alarm status",
            Counter(
                ((d - j0) // (D // 10), r["flag"][3])
                for case, r in zip(test, audit)
                for i, d in case[3]
                if i in case[2][j]
                for j0 in [0 if j else D]
            ),
        )
    assert not rows["immediate"]


if __name__ == "__main__":
    with open(sys.argv[2]) as handle:
        main(Path(sys.argv[1]), handle)
