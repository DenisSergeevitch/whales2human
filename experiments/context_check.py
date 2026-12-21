"""Independent source-to-probability replay of context-plan.md (primary models only)."""
import argparse
import csv
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np
from scipy.special import softmax

SECOND = 1_000_000
TAGS = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
S19A = "dswp-2014-2016-retagged-maor-2025.csv"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def us(x):
    return round(float(x) * SECOND)


@dataclass
class Call:
    key: str
    rec: str
    tag: str
    role: int
    clicks: tuple
    valid: bool = True

    def __post_init__(self):
        self.day = int(self.tag[2:5])
        self.t = self.clicks[0]
        self.gaps = tuple(y - x for x, y in pairwise(self.clicks))
        self.b = self.role == 1


def read_csv(path, prefix, tags):
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            tag = row.get("Tag", row["REC"][:6])
            if tag not in tags:
                continue
            role = int(row["Whale"])
            valid = role > 0
            if "Focal" in row:
                valid &= float(row["Focal"] or -1) == int(role == 1)
            n = int(row["nClicks"])
            if prefix == "retag":  # only the first two gaps for the S01 credit check
                n = min(n, 3)
            gaps = (us(row[f"ICI{i}"]) for i in range(1, n))
            times = tuple(accumulate(gaps, initial=us(row["TsTo"])))
            valid &= all(x < y for x, y in pairwise(times))
            yield Call(f"{prefix}:{line}", row["REC"], tag, role, times, valid)


def read_sheet(path):
    import xlrd
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    if not any(x in (0, 1) for x in sheet.col_values(1)[1:]):
        return
    for r in range(1, sheet.nrows):
        row = sheet.row_values(r)
        times = tuple(us(x) for x in row[4:] if x != "")
        yield Call(f"{path.stem}:{r+1}", path.stem, path.stem[:6],
                   1 if row[1] == 1 else 2, times, row[1] in (0, 1))


def near(a, b, n, tol):
    return min(len(a), len(b)) >= n and all(abs(a[k]-b[k]) <= tol for k in range(n))


def segments(root, manifest, transfer):
    hashes = {name: h for h, name in map(str.split, manifest.read_text().splitlines())}
    hashes[S19A] = RETAG

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Input mismatch for {name}")
        return path

    labels = defaultdict(list)
    retag = checked(S19A)
    for r in read_csv(retag, "retag", TAGS):
        labels[r.tag].append(r)
    dates = {tag[:5] for tag in TAGS}
    tags = {d + suffix for d in dates for suffix in "abc"}
    rows = list(read_csv(checked("S01/sperm-whale-dialogues.csv"), "S01", tags))
    if transfer:
        rows.extend(read_csv(retag, "sw103a", ["sw103a"]))
        for name in hashes:
            if name.startswith("S04/") and Path(name).stem not in ("sw140b_Coda_27", "sw143a_Coda_8"):
                rows.extend(read_sheet(checked(name)))

    # Keep all starts as barriers. Opposite-tag comparisons use the raw roles.
    other = defaultdict(list)
    for r in rows:
        other[r.day].append(r)
    bad = {"S01:2100", "S01:2152"}
    result = defaultdict(list)
    for r in rows:
        if r.tag not in TAGS + ["sw103a", "sw140b", "sw143a"]:
            continue
        if r.tag in TAGS:
            matches = [m for m in labels[r.tag] if abs(r.t - m.t) <= 1000
                       and near(r.gaps, m.gaps, 2, 1000)]
            r.valid &= len(matches) == 1 and matches[0].valid and r.role == matches[0].role
        r.valid &= r.key not in bad
        for m in other[r.day]:
            if r.tag == m.tag or not ((r.b and m.b) or m.key in bad):
                continue
            a, b = r.gaps, m.gaps
            if near(a, b, 3, 1000) or (len(a) == len(b) >= 3 and near(a, b, len(a), 2000)):
                r.valid = False
        result[r.rec].append(r)
    return result.values()


def opening(row):
    times = [x for x in row.clicks if x <= row.t + 750_000]
    g = list(np.diff(times)) + [0, 0]
    return np.array([min(6, len(times)), g[0]/SECOND, g[1]/SECOND, (times[-1]-row.t)/SECOND])


def cases(rows):
    rows.sort(key=lambda x: x.t)
    # A tie invalidates both endpoints, including a target tied to the following mark.
    for left, right in pairwise(rows):
        if right.t - left.t <= 2000:
            left.valid = right.valid = False
    for i, cue in enumerate(rows):
        issue = cue.t + 750_000
        if cue.b or not cue.valid or len(cue.gaps) < 2:
            continue
        if min(cue.gaps[:2]) < 15_000 or cue.clicks[2] > issue:
            continue
        nxt = rows[i+1] if i+1 < len(rows) else None
        if nxt and nxt.t <= issue:
            continue
        past = rows[:i]
        hist = [r for r in past if cue.t - r.t <= 30*SECOND]
        a = [r for r in hist if not r.b]
        b = [r for r in hist if r.b]
        if len(a) < 2 or not b or not all(r.valid for r in hist):
            continue
        if any(cue.t - 2000 <= x <= issue for r in past for x in r.clicks):
            continue
        if any(cue.t - r.t <= SECOND and near(cue.gaps, r.gaps, 2, 2000)
               and r.clicks[2] <= issue for r in hist):
            continue

        clock = []
        for group in (a, b):
            ages = [(cue.t - r.t)/SECOND for r in reversed(group)]
            clock.extend(np.log1p((ages + [30])[:2]))
            clock.extend([sum(age <= 5 for age in ages), len(ages)])
        clock.extend(r.b for r in hist[-3:])
        clock.append(sum(x.b != y.b for x, y in pairwise(hist + [cue])))
        c, w, recent, old = map(opening, [cue, b[-1], a[-1], a[-2]])
        bag = np.r_[clock, w, c, abs(c-w), (recent+old)/2, abs(recent-old)]
        full = np.r_[bag, recent-old, abs(c-recent)-abs(c-old)]
        y = None
        if nxt and nxt.valid and nxt.t - issue <= 8*SECOND:
            y = 2*int(not nxt.b) + int(nxt.t - issue > SECOND)
        yield dict(id=cue.key, day=cue.day, target=y), full


def predict(train, labels, test):
    """Solve all four logits jointly by Newton's method with the exact Hessian."""
    mean, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd < 1e-12] = 1

    def design(x):
        return np.c_[np.ones(len(x)), np.clip((x-mean)/sd, -5, 5)]

    x = design(train)
    y = np.eye(4)[labels]
    w = np.zeros((4, x.shape[1]))
    for _ in range(30):
        p = softmax(x @ w.T, axis=1)
        grad = (p-y).T @ x / len(x) + 0.1*w
        if np.max(abs(grad)) < 1e-11:
            return softmax(design(test) @ w.T, axis=1)
        cov = p[:, :, None] * (np.eye(4) - p[:, None, :])
        h = np.einsum("nab,ni,nj->aibj", cov, x, x, optimize=True)
        h = h.reshape(w.size, w.size) / len(x) + 0.1*np.eye(w.size)
        w -= np.linalg.solve(h, grad.ravel()).reshape(w.shape)
    raise RuntimeError("Newton fit failed to converge")


def forecast(examples):
    records, features = zip(*examples)
    x = np.stack(features)
    days = np.array([r["day"] for r in records])
    y = np.array([r["target"] if r["target"] is not None else -1 for r in records])
    dev = np.array([int(tag[2:5]) for tag in TAGS])
    for day in [*dev, None]:
        test = days == day if day is not None else ~np.isin(days, dev)
        if not test.any():
            continue
        train = np.isin(days, dev) & ~test & (y >= 0)
        for model, matrix in [("bag", x[:, :-8]), ("order", x)]:
            probs = predict(matrix[train], y[train], matrix[test])
            for i, p in zip(np.flatnonzero(test), probs):
                records[i][model] = p.tolist()
    return records


def compare(records, path):
    expected = [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")]
    by_id = {r["id"]: r for r in expected}
    ids = {r["id"] for r in records}
    if len(ids) != len(records) or len(by_id) != len(expected) or ids != by_id.keys():
        raise ValueError(f"Duplicate or different IDs: {sorted(ids ^ by_id.keys())[:10]}")
    maximum = 0.
    for r in records:
        ref = by_id[r["id"]]
        if r["day"] != int(ref["day"]) or r["target"] != ref["target"]:
            raise ValueError(f"Wrong date or target for {r['id']}")
        for key in ("bag", "order"):
            np.testing.assert_allclose(r[key], ref[key], atol=1e-6, rtol=0, err_msg=r["id"])
            maximum = max(maximum, np.max(abs(np.subtract(r[key], ref[key]))))
    print(f"Matched {len(ids)} IDs, dates and targets. Maximum probability difference {maximum:.3g}")


def report(records):
    results = defaultdict(list)
    for r in records:
        y = r["target"]
        if y is not None:
            results[r["day"]].append(np.log2(r["order"][y]/r["bag"][y]))
    for day, values in sorted(results.items()):
        print(f"{day:03d} scored {len(values)} gain {np.mean(values):+.8f} bits")
    for stage, dates in [("development", [int(t[2:5]) for t in TAGS]), ("transfer", [103, 140, 143])]:
        scores = [np.mean(results[d]) for d in dates if results[d]]
        if scores:
            print(f"{stage} scored {sum(len(results[d]) for d in dates)} gain {np.mean(scores):+.8f} bits")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("inputs.sha256"))
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--check", type=Path, help="compare with saved context.py --details output")
    args = parser.parse_args()
    groups = segments(args.data, args.manifest, args.transfer)
    rows = forecast([case for group in groups for case in cases(group)])
    report(rows)
    if args.check:
        compare(rows, args.check)
    if args.details:
        for row in rows:
            print(json.dumps(row))
