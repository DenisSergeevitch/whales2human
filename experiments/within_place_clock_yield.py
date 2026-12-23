#!/usr/bin/env python3
"""Frozen descriptive test of clock variation in Hawaii detector yield."""
import csv
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.stats import f

HERE = Path(__file__).resolve().parent
DATA = HERE / "hawaii-codas-false-alarms-minutes.csv"
EXPECTED = "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
SPECIAL_START = datetime(2017, 11, 9, 0, 55)
SPECIAL_END = datetime(2017, 11, 9, 2, 55)


def load():
    digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise ValueError(f"input SHA-256 mismatch: {digest}")
    records = []
    with DATA.open(encoding="utf-8-sig", newline="") as fobj:
        for line, row in enumerate(csv.DictReader(fobj), 2):
            try:
                t = datetime.fromisoformat(row["unit"][:10]) + timedelta(seconds=float(row["start"]))
                y = int(row["rule"])
                place, date = row["place"], row["unit"][:10]
                if not place or y < 0:
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                raise ValueError(f"invalid required value on CSV line {line}")
            if SPECIAL_START <= t <= SPECIAL_END:
                continue
            records.append((place, date, int(bool(row["other_species"])), t.hour // 6, y))
    if not records:
        raise ValueError("no records remain")
    return records


def design(records, clock=True):
    places = sorted({r[0] for r in records})
    dates = sorted({r[1] for r in records})
    columns = [np.ones(len(records))]
    # Reference-level treatment coding for each fixed factor.
    columns += [np.array([r[0] == x for r in records], float) for x in places[1:]]
    columns += [np.array([r[1] == x for r in records], float) for x in dates[1:]]
    columns += [np.array([r[2] == 1 for r in records], float)]
    if clock:
        columns += [np.array([r[3] == x for r in records], float) for x in (1, 2, 3)]
    return np.column_stack(columns), places


def fit(x, y):
    if np.linalg.matrix_rank(x) != x.shape[1]:
        raise ValueError("design matrix is rank deficient")
    beta = np.zeros(x.shape[1])
    for _ in range(100):
        eta = np.clip(x @ beta, -30, 30)
        mu = np.exp(eta)
        info = x.T @ (mu[:, None] * x)
        step = np.linalg.solve(info, x.T @ (y - mu))
        beta += step
        if np.max(np.abs(step)) < 1e-9:
            break
    else:
        raise ValueError("Poisson IRLS did not converge")
    mu = np.exp(np.clip(x @ beta, -30, 30))
    inv = np.linalg.inv(x.T @ (mu[:, None] * x))
    return beta, mu, inv


def main():
    records = load()
    x0, _ = design(records, False)
    x, places = design(records, True)
    rank0, rank1 = np.linalg.matrix_rank(x0), np.linalg.matrix_rank(x)
    print(f"rows={len(records)} places={len(places)} reduced_columns={x0.shape[1]} reduced_rank={rank0}")
    print(f"full_columns={x.shape[1]} full_rank={rank1} clock_rank_increment={rank1-rank0}/3")
    if rank1 != x.shape[1] or rank1 - rank0 != 3:
        print("UNRESOLVED: frozen three-degree-of-freedom clock test is not estimable; no estimates computed")
        return
    y = np.array([r[4] for r in records], float)
    beta, mu, bread = fit(x, y)
    g, n, p = len(places), len(y), x.shape[1]
    if g < 2:
        raise ValueError("fewer than two place clusters")
    scores = np.zeros((g, p))
    place_ids = {v: i for i, v in enumerate(places)}
    for i, row in enumerate(records):
        scores[place_ids[row[0]]] += x[i] * (y[i] - mu[i])
    meat = scores.T @ scores
    cov = bread @ meat @ bread
    cov *= (g / (g - 1)) * ((n - 1) / (n - p))
    ix = np.arange(p - 3, p)
    b, v = beta[ix], cov[np.ix_(ix, ix)]
    statistic = float(b @ np.linalg.solve(v, b) / 3)
    prob = float(f.sf(statistic, 3, g - 1))
    print(f"rows={n} places={g} columns={p} alarms={int(y.sum())}")
    print(f"clock_wald_F={statistic:.8g} df=3,{g-1} p={prob:.8g}")
    print("bin,adjusted_rate_ratio,lower95,upper95")
    print("00-06,1,1,1")
    for j, name in enumerate(("06-12", "12-18", "18-24")):
        se = float(np.sqrt(max(0, cov[ix[j], ix[j]])))
        print(f"{name},{np.exp(b[j]):.8g},{np.exp(b[j]-1.96*se):.8g},{np.exp(b[j]+1.96*se):.8g}")


if __name__ == "__main__":
    main()
