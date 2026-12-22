"""T02 #1325. Rebuild the motion sample and transfer predictions from the two CSVs and MAT files."""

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
HERE = Path(__file__).resolve().parent


def read(root):
    paths = {}
    for name in ("inputs", "dive-depth"):
        for line in (HERE / (name + ".sha256")).read_text().splitlines():
            h, key = line.split()
            f = root / key
            if key == "S01/sperm-whale-dialogues.csv" or (
                name == "dive-depth" and key.startswith(("S19A/", "S06/"))
            ):
                assert hashlib.sha256(f.read_bytes()).hexdigest() == h
                paths[f.name[5:9] if key.startswith("S06/") else key.split("/")[0]] = f
    lookup = [
        (Decimal(v["TsTo"]), v["REC"][6:9])
        for v in csv.DictReader(paths["S01"].open(encoding="utf-8-sig"))
        if v["REC"][:6] == "sw061b"
    ]
    byrec = defaultdict(list)
    raw = defaultdict(list)
    bysize = defaultdict(list)
    for line, r in enumerate(csv.DictReader(paths["S19A"].open(encoding="utf-8-sig")), 2):
        rec = r["REC"]
        time = Decimal(r["TsTo"])
        if rec == "sw061b00":
            (sec,) = {s for at, s in lookup if abs(time - at) <= Decimal(".0001")}
            rec += "-" + sec
        seq = [round(D * time)]
        for k in range(1, int(r["nClicks"])):
            seq.append(seq[-1] + round(Decimal(r.get("ICI" + str(k)) or "0") * D))
        who = int(float(r["Focal"])) if r["Focal"] else -1
        raw[rec].append((seq, who, seq[0] + round(D * Decimal(r["Duration"]))))
        gaps = np.diff(seq)
        if not len(gaps) or min(gaps) <= 0 or abs(sum(gaps) / D - float(r["Duration"])) > 0.0005:
            who = -1
        if who == 1:
            bysize[rec[:5], len(seq)].append((rec[:6], line, gaps))
        byrec[rec].append((seq, who, line))
    conflict = set()
    for group in bysize.values():
        for tag, i, g in group:
            if any(u != tag and max(abs(g - h)) <= 20000 for u, _, h in group):
                conflict.add(i)
    print("S19A records, disputed", len(byrec), len(conflict))
    return paths, byrec, conflict, raw


def support(recs, scored, use_column=False):
    """Review recount. Count windows without looking at movement or fitting any model."""
    totals = defaultdict(Counter)
    for name, rows in recs.items():
        tag = name[2:6]
        era = "early" if tag[:3] in {"106", "114", "119", "061", "078", "085", "090"} else "later"
        focal = [q for q, w, _ in rows if w == 1]
        for n, (q, w, field) in enumerate(rows, 1):
            t = q[0]
            end = field if use_column else q[-1]
            if w != 0 or len(q) < 2 or not 0.65 * D <= end - t <= 1.5 * D or q[1] - t > D // 2:
                continue
            if any(abs(u - t) <= D // 2 for b in focal for u in b):
                continue
            b0 = min((b[0] for b in focal if b[0] > t + D // 2), default=t + 3 * D)
            hit = int(end <= b0 < end + D // 2)
            for panel in ("as marked",) if use_column else ("valid", "kept"):
                if panel == "kept" and (name, n) not in scored:
                    continue
                totals[era, panel].update(
                    dict(
                        windows=1,
                        with_B=int(bool(focal)),
                        no_B=int(not focal),
                        before=int(b0 < end),
                        after=hit,
                        on_061=hit * int(tag == "061b"),
                    )
                )
    for k, c in sorted(totals.items()):
        print("support", *k, dict(c))


def reconstruct(root, scored):
    paths, recs, bad, raw = read(root)
    support(raw, scored, use_column=True)
    support(recs, scored)
    flags = dict(
        zip(
            ("061b", "078a", "085a", "090b", "106a", "106b", "114b", "119a", "119b"),
            (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620),
        )
    )
    summaries = defaultdict(Counter)
    last = None
    for name, group in sorted(recs.items()):
        tag = name[2:6]
        count = summaries[tag]
        count["all"] += len(group)
        if tag != last:
            mat = loadmat(paths[tag], squeeze_me=True, variable_names=["p", "A", "fs"])
            fs, p, acc = mat["fs"], mat["p"], mat["A"]
            clock = np.rint(np.arange(len(p)) * D / fs).astype(np.int64)
            end = D * min(flags.get(tag, 10**7) - 30, len(p) / fs - 60)
            last = tag
        for n, (seq, role, line) in enumerate(group, 1):
            if role != 0:
                continue
            count["other"] += 1
            t = seq[0]
            cut = t + D // 2
            # Explicitly erase all future times for the feature reconstruction.
            visible = [([v for v in q if v <= cut], w) for q, w, _ in group if q[0] <= cut]
            seen = [v for v in seq if v <= cut]
            if len(seen) < 2 or any(x >= t - D // 2 for q, w in visible if w == 1 for x in q):
                continue
            count["prefix"] += 1
            if t < 2.5 * D or t + 2 * D >= end:
                continue
            a, b = [sorted(q[0] for q, w in visible if w == who and q[0] < t) for who in (0, 1)]

            def past(series):
                return [
                    sum(t - x <= 5 * D for x in series),
                    min([5.0] + [(t - x) / D for x in series]),
                ]

            def power(left, right):
                i, j = np.searchsorted(clock, [t + left * D // 10, t + right * D // 10])
                delta = acc[i + 1 : j] - acc[i : j - 1]
                return np.linalg.norm(delta) / np.sqrt(len(delta))

            before, now, old0, old1 = [power(i, i + 4) for i in (-5, 1, -25, -19)]
            z0, z1 = p[np.searchsorted(clock, [t - D, t]) - 1]
            if not np.isfinite([before, now, old0, old1, z0, z1]).all():
                continue
            count["sensor"] += 1
            if not 0.65 * D <= seq[-1] - t <= 1.5 * D:
                continue
            count["duration"] += 1
            if (
                min(q[0] for q, _, _ in group) > t - D // 2
                or max(q[-1] for q, _, _ in group) < t + 2 * D
            ):
                continue
            count["span"] += 1
            window = [(q, w, k) for q, w, k in group if q[0] <= t + 2 * D and q[-1] >= t - D // 2]
            if any(w == -1 or k in bad for q, w, k in window):
                continue
            if any(abs(u - v) <= D // 500 for q, w, _ in window if w == 1 for v in q for u in seq):
                continue
            b0 = min((q[0] for q, w, _ in window if w == 1 and q[0] > cut), default=None)
            margin = None if b0 is None else b0 - seq[-1]
            kind = (
                "unmarked"
                if b0 is None
                else "early"
                if margin < 0
                else "after"
                if margin < D // 2
                else "later"
            )
            count["kept"] += 1
            count[kind] += 1
            x = past(b) + [
                min(5.0, (b[-1] - b[-2]) / D) if len(b) > 1 else 5.0,
                np.log(before + 1e-12),
                z1,
                z1 - z0,
            ]
            x += past(a) + [len(seen), (seen[-1] - t) / D]
            if kind == "after" and int(tag[:3]) in (91, 97, 100, 103, 115, 133, 134):
                print("later hit", line, name, n, "delay ms", margin / 10000, "rise", now > before)
            yield (name, n), t, kind, margin, x, int(now > before), int(old1 > old0)
    for tag in sorted(summaries):
        print(tag, dict(summaries[tag]))


def fit(x, y, test):
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-10] = 1

    def design(z):
        return np.c_[np.ones(len(z)), (z - mu) / sd]

    a = design(x)

    def loss(w):
        logits = a @ w
        reg = 10 * np.r_[0.0, w[1:]]
        return (
            np.logaddexp(0.0, logits).sum() - y @ logits + 0.5 * w @ reg,
            a.T @ (expit(logits) - y) + reg,
        )

    res = minimize(loss, np.zeros(a.shape[1]), method="BFGS", jac=True, options={"gtol": 1e-9})
    assert np.abs(res.jac).max() < 1e-5
    return design(test) @ res.x


def main(root, file):
    audited = {
        (r["rec"], r["i"]): r for r in map(json.loads, file) if r["run"] in ("development", "test")
    }
    train, test = [], []
    for key, t, kind, delta, x, rise, old in reconstruct(root, audited):
        r = audited.pop(key)
        assert [r[k] for k in ("t", "kind", "margin", "rise", "old")] == [t, kind, delta, rise, old]
        np.testing.assert_allclose(x, r["both"], rtol=0, atol=1e-9)
        late = int(key[0][2:5]) in (91, 97, 100, 103, 115, 133, 134)
        assert (r["run"] == "test") == late
        (test if late else train).append((x, int(kind == "after"), rise, old, r["p"], key[0][:5]))
    assert not audited
    x = np.array([r[0] for r in train])
    y = np.array([r[1] for r in train])
    xx, yy, u, v, probs, days = map(np.array, zip(*test))
    b, ctx = [fit(x[:, :k], y, xx[:, :k]) for k in (6, 10)]
    p = expit(np.c_[b, ctx, ctx + (u - 0.5) * np.log(1.5), ctx + (v - 0.5) * np.log(1.5)])
    np.testing.assert_allclose(p, probs, atol=1e-7, rtol=0)
    err = (yy[:, None] - p) ** 2
    print(len(train), len(test), sum(yy), "max probability difference", np.max(abs(probs - p)))
    print("equal dates", np.mean([err[days == d].mean(0) for d in set(days)], axis=0))


if __name__ == "__main__":
    with open(sys.argv[2]) as file:
        main(Path(sys.argv[1]), file)
