"""Independent recount with relational selection and rank-one boundary fits."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta
from hashlib import sha256
from io import StringIO
from math import pi
import os
from pathlib import Path
import sqlite3
import subprocess

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize_scalar

REV = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
FILES = {
    row.split(" | ")[0].removeprefix("| "): row.split(" | ")[1].removesuffix(" |")
    for row in Path(__file__).with_name("plan.md").read_text(encoding="utf-8").splitlines()
    if " | " in row and len(row.split(" | ")[1].removesuffix(" |")) == 64
}
GRID = np.arange(360) * pi / 360
S, C = np.sin(GRID), np.cos(GRID)
DIRECTIONS = np.stack([C * C, C * S, S * S], axis=1)


def read(name):
    contents = subprocess.check_output(["git", "show", f"{REV}:experiments/adeon/{name}"])
    if sha256(contents).hexdigest() != FILES[name]:
        raise ValueError(f"Bad digest: {name}")
    return csv.DictReader(StringIO(contents.decode()))


def name_parts(path):
    serial, *rest = Path(path).name.removesuffix(".flac").split(".")
    return serial[4:], rest[-1], rest[0] if len(rest) == 2 else ""


def select():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE movement (d, r, w, t, n, v, a, range, PRIMARY KEY (d,r,w,t));
        CREATE TABLE pairs (d, r, a, b, PRIMARY KEY(d,r,a,b));
        CREATE TABLE echo (d, r, w, fitting, PRIMARY KEY(d,r,w));
        CREATE TABLE manifest (d, r, c, PRIMARY KEY(d,r,c));
    """)
    for cohort, manifest, deployments in (
        ("season", "season-files.csv", ("501", "508")),
        ("heading", "test-files.csv", ("705",)),
    ):
        for row in read(manifest):
            d, r, c = name_parts(row["file"])
            if d in deployments and row["file"].startswith("ble/"):
                db.execute("INSERT INTO manifest VALUES(?,?,?)", (d, r, c))
        for row in read(f"corrected/{cohort}-windows.csv"):
            d, r, _ = name_parts(row["recording"])
            if d in deployments and row["station_day"] == "ble" + r[:8]:
                db.execute("INSERT INTO movement VALUES(?,?,?,?,?,?,?,?)",
                           (d, r, int(row["whale"]), int(row["window"]), int(row["windows"]),
                            float(row["speed"]), float(row["bearing"]), float(row["range"])))
        for row in read(f"{cohort}-pairs.csv"):
            d, r, _ = name_parts(row["recording"])
            if d in deployments:
                a, b = sorted((int(row["whale_a"]), int(row["whale_b"])))
                db.execute("INSERT INTO pairs VALUES(?,?,?,?)", (d, r, a, b))
    for row in read("corrected/echo-tracks.csv"):
        d, r, _ = name_parts(row["recording"])
        if d in ("501", "508", "705") and row["deployment"] == f"ble{d}":
            db.execute("INSERT INTO echo VALUES(?,?,?,?)", (d, r, int(row["track"]), int(row["fitting"])))

    db.executescript("""
        CREATE VIEW candidate AS
        SELECT m.d, m.r, MAX(m.n) AS n, MAX(m.w) AS w
        FROM movement AS m
        JOIN (SELECT DISTINCT d,r FROM pairs) AS p USING(d,r)
        JOIN (SELECT d,r,GROUP_CONCAT(c, '') AS chan FROM (
            SELECT * FROM manifest ORDER BY c
        ) GROUP BY d,r) AS f USING(d,r)
        WHERE (m.d='705' AND f.chan='') OR (m.d!='705' AND f.chan='1234')
        GROUP BY m.d, m.r;
        CREATE VIEW certified AS
        SELECT c.d, c.r
        FROM candidate AS c JOIN echo AS e USING(d,r)
        GROUP BY c.d, c.r
        HAVING MIN(e.w)=0 AND MAX(e.w)=COUNT(*)-1 AND COUNT(*)>c.w AND MIN(e.fitting)>=15;
    """)
    candidate_records = list(db.execute("SELECT d,r,n FROM candidate"))
    dates = set()
    start_dates = {}
    for d, r, n in candidate_records:
        start = datetime.strptime(r, "%Y%m%dT%H%M%SZ")
        finish = start + timedelta(seconds=n * (30 if d == "705" else 60))
        start_dates[d, r] = start.date()
        dates.update((start.date(), finish.date()))
    date_to_block = {}
    previous = datetime(1900, 1, 1).date()
    for date in sorted(dates):
        if (date - previous).days > 2:
            block = date
        date_to_block[date] = block.isoformat()
        previous = date

    candidates = db.execute("""
        SELECT p.d,p.r,p.a,p.b,l.t,l.v,l.a,l.range,u.v,u.a,u.range
        FROM certified AS c JOIN pairs AS p USING(d,r)
        JOIN movement AS l ON (p.d,p.r,p.a)=(l.d,l.r,l.w)
        JOIN movement AS u ON (p.d,p.r,p.b,l.t)=(u.d,u.r,u.w,u.t)
        ORDER BY p.d,p.r,p.a,p.b,l.t
    """)
    rows, values = [], {}
    for d, r, a, b, t, speed1, bearing1, range1, speed2, bearing2, range2 in candidates:
        angle = abs((bearing1 - bearing2 + pi) % (2 * pi) - pi)
        if (15 * pi / 180 <= angle <= pi / 3 and 250 < min(range1, range2)
                and max(range1, range2) < 3500 and max(range1, range2) >= 1.5 * min(range1, range2)):
            rows.append((date_to_block[start_dates[d, r]], d, r, a, b, t))
            for w, speed, bearing, radius in ((a, speed1, bearing1, range1),
                                             (b, speed2, bearing2, range2)):
                values[d, r, t, w] = (1000 / radius) * np.array([speed, -np.sin(bearing), np.cos(bearing)])
    db.close()
    return sorted(rows), values


def weights(keys):
    units = defaultdict(set)
    frequencies = Counter(keys)
    for key in keys:
        for i in range(len(key)):
            units[key[:i]].add(key[i])
    return np.array([
        1 / frequencies[key] / np.prod([len(units[key[:i]]) for i in range(len(key))])
        for key in keys
    ])


def pair_key(row):
    return frozenset(row[3:5])


def training_product_weights(rows):
    return weights([(row[0], row[1:3], pair_key(row)) for row in rows])


def supported(array, weight):
    weighted = array * np.sqrt(weight[:, None])
    norms = np.sqrt((weighted ** 2).sum(axis=0))
    if np.any(norms == 0):
        return False
    correlation = (weighted / norms).T @ (weighted / norms)
    eigenvalues = np.linalg.eigvalsh(correlation)
    return eigenvalues[0] >= 0.02 ** 2 * eigenvalues[-1]


def build(rows, values):
    keys = sorted(values)
    key_map = {key: i for i, key in enumerate(keys)}
    matrix = np.stack([values[key] for key in keys])
    observed, axes = matrix[:, 0], matrix[:, 1:]
    means = np.c_[np.ones(len(keys)), axes]
    left = np.array([key_map[d, r, t, a] for _, d, r, a, _, t in rows])
    right = np.array([key_map[d, r, t, b] for _, d, r, _, b, t in rows])
    a, b = axes[left], axes[right]
    products = np.c_[a[:, 0] * b[:, 0], a[:, 0] * b[:, 1] + a[:, 1] * b[:, 0], a[:, 1] * b[:, 1]]
    block_ids = sorted({(row[0], row[1]) for row in rows})
    runs = []
    for block, deployment in block_ids:
        train = [i for i, row in enumerate(rows) if row[0] != block and row[1] == deployment]
        test = [i for i, row in enumerate(rows) if row[:2] == (block, deployment)]
        if len(train) < 24 or len({rows[i][0] for i in train}) < 2:
            continue
        unique = {}
        for i in train:
            unique[left[i]] = unique[right[i]] = rows[i][:3]
        seen = sorted(unique)
        m_weight = weights([unique[k] for k in seen])
        p_weight = training_product_weights(rows[i] for i in train)
        if not supported(means[seen], m_weight) or not supported(
            np.c_[np.ones(len(train)), products[train]], p_weight
        ):
            continue
        mean_estimator = np.linalg.pinv(means[seen] * np.sqrt(m_weight[:, None])) * np.sqrt(m_weight)
        runs.append((train, test, seen, p_weight, mean_estimator))
    return keys, observed, means, products, left, right, runs


def covariance(features, target, w):
    """An interior solution is ordinary least squares; the boundary is rank one."""
    gram = features.T @ (w[:, None] * features)
    rhs = features.T @ (w * target)
    coef = np.linalg.solve(gram, rhs)
    if coef[0] >= 0 and coef[2] >= 0 and coef[0] * coef[2] >= coef[1] ** 2:
        return coef

    def objective(theta):
        c, s = np.cos(theta), np.sin(theta)
        direction = np.array([c * c, c * s, s * s])
        return -max(0.0, direction @ rhs) ** 2 / (direction @ gram @ direction)

    coarse = -np.maximum(0, DIRECTIONS @ rhs) ** 2 / np.einsum(
        "ij,jk,ik->i", DIRECTIONS, gram, DIRECTIONS
    )
    best = int(np.argmin(coarse))
    if coarse[best] >= 0:
        return np.zeros(3)
    fit = minimize_scalar(objective, bounds=(GRID[best] - pi / 360, GRID[best] + pi / 360),
                          method="bounded", options={"xatol": 1e-13})
    if not fit.success:
        raise RuntimeError(fit.message)
    c, s = np.cos(fit.x), np.sin(fit.x)
    direction = np.array([c * c, c * s, s * s])
    return direction * max(0.0, direction @ rhs) / (direction @ gram @ direction)


def losses(rows, source, observed):
    _, _, means, products, left, right, runs = source
    by_block = defaultdict(dict)
    for train, test, seen, w, mean_estimator in runs:
        centered = observed - means @ (mean_estimator @ observed[seen])
        actual = centered[left] * centered[right]
        a = max(0.0, actual[train] @ w)
        b = products[test] @ covariance(products[train], actual[train], w)
        for i, ea, eb in zip(test, (actual[test] - a) ** 2, (actual[test] - b) ** 2):
            by_block[rows[i][0]][i] = (ea, eb)
    return np.stack([
        weights([(rows[i][1:3], pair_key(rows[i])) for i in sorted(cases)]) @ np.array([cases[i] for i in sorted(cases)])
        for _, cases in sorted(by_block.items())
    ])


def recovery(rows, source):
    keys, _, means, _, _, _, _ = source
    lookup = {(d, r): block for block, d, r, *_ in rows}
    groups = (
        [lookup[key[:2]] for key in keys], [key[:2] for key in keys],
        [key[:3] for key in keys], [key[:2] + key[3:] for key in keys],
    )
    unique = [sorted(set(keys)) for keys in groups]
    rng = np.random.default_rng(26122608)

    def terms(set_number, scales):
        distinct = unique[set_number]
        raw = rng.normal(size=(len(distinct), len(scales))) * scales
        samples = dict(zip(distinct, raw))
        return np.array([samples[k] for k in groups[set_number]])

    recovery_counts = []
    for n, sigma in enumerate((np.array([0.6, 0.45]), np.array([0.6]))):
        wins = 0
        for _ in range(200):
            signal = (terms(0, sigma * 0.5) + terms(1, sigma * np.sqrt(0.5)) +
                      terms(2, sigma * 0.5))
            own = (means[:, 1:] * terms(3, np.array([0.7, 0.7]))).sum(axis=1)
            drift = (means[:, 1:] * signal).sum(axis=1) if n == 0 else signal[:, 0]
            outcomes = (rng.normal(scale=0.6, size=len(keys)) + own) + drift
            a, b = losses(rows, source, outcomes).mean(axis=0)
            wins += (b < a) if n == 0 else (a < b)
        recovery_counts.append(wins)
    return recovery_counts


def check_pair_weights(rows):
    recording = [row for row in rows if row[1:3] == ("705", "20200317T151956Z")]
    groups = (frozenset((0, 2)), frozenset((1, 2)), frozenset((1, 3)))
    assert Counter(map(pair_key, recording)) == dict(zip(groups, (3, 3, 2)))
    swapped = [(*row[:3], row[4], row[3], row[5]) if i % 2 else row
               for i, row in enumerate(recording)]
    original = training_product_weights(recording)
    np.testing.assert_allclose(training_product_weights(swapped), original, rtol=0, atol=1e-12)
    totals = [sum(w for row, w in zip(recording, original) if pair_key(row) == pair)
              for pair in groups]
    np.testing.assert_allclose(totals, [1 / 3] * 3, rtol=0, atol=1e-12)
    print("Independent pair weights: AMAR705.20200317T151956Z has three equal totals (3, 3, 2 windows)")


def main():
    rows, values = select()
    check_pair_weights(rows)
    source = build(rows, values)
    scored = [i for _, test, *_ in source[-1] for i in test]
    eligible_counts = Counter(row[1] for row in rows)
    n_blocks = len({rows[i][0] for i in scored})
    assert eligible_counts == {"501": 9, "508": 12, "705": 82}
    assert (len(scored), n_blocks) == (82, 10)
    block_losses = losses(rows, source, source[1])
    a, b = block_losses.mean(axis=0)
    np.testing.assert_allclose([a, b], [4.82281196, 4.91464467], rtol=0, atol=2e-6)
    print(f"Independent: {dict(eligible_counts)}, {len(scored)} scored over {n_blocks} blocks")
    print(f"Independent losses: angular {a:.8f}, translation {b:.8f}")
    plants = recovery(rows, source)
    print(f"Independent recovery: translation {plants[0]}/200; angular {plants[1]}/200")
    assert plants == [97, 130], plants

    for dates, label, expected_support, expected_losses in (
        ({"20200317"}, "17 March 2020", (8, 74, 9), (1.34166538, 1.37488018)),
        ({"20200317", "20200503"}, "17 March and 3 May 2020", (12, 70, 8),
         (1.62142376, 1.91893369)),
    ):
        retained = [row for row in rows if row[1] != "705" or row[2][:8] not in dates]
        removed = sum(rows[i][1] == "705" and rows[i][2][:8] in dates for i in scored)
        reduced = build(retained, values)
        tests = [i for _, test, *_ in reduced[-1] for i in test]
        blocks = len({retained[i][0] for i in tests})
        assert (removed, len(tests), blocks) == expected_support, (removed, len(tests), blocks)
        a, b = losses(retained, reduced, reduced[1]).mean(axis=0)
        np.testing.assert_allclose([a, b], expected_losses, rtol=0, atol=2e-6)
        print(f"Independent post hoc deletion of {label}: angular {a:.8f}, translation {b:.8f}"
              f" ({removed} removed, {len(tests)} windows, {blocks} blocks)")


if __name__ == "__main__":
    main()
