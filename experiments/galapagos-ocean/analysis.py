"""Frozen GAL-SST experiment. See PROMPT.md and METHOD.md. Requires NumPy."""

import csv
import json
from collections import Counter
from datetime import date
from hashlib import sha256
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
SEED, DRAWS, PENALTY = 20261221, 1999, 0.1
BINS = [str(x) for x in range(2, 10)] + ["10plus"]


def read(name):
    with (HERE / "data" / name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {k: format(v, ".12g") if isinstance(v, float) else v for k, v in row.items()}
            )


def keyed(rows):
    by_day = {row["date"]: row for row in rows}
    if len(by_day) != len(rows):
        raise ValueError("Duplicate day")
    return by_day


class Design:
    def __init__(self, *, drop_year=None, no_reg=False, unique=False, nonlinear=False):
        calls, ocean = keyed(read("codas.csv")), keyed(read("ocean.csv"))
        if calls.keys() != ocean.keys():
            raise ValueError("Missing or unmatched days")
        self.pairs = [
            p
            for p in read("pairs.csv")
            if int(p["year"]) != drop_year and not (no_reg and p["clan"] == "REG")
        ]
        dates = sorted({p[k] for p in self.pairs for k in ("date_a", "date_b")})
        self.dates = dates
        self.ocean = [ocean[d] for d in dates]
        self.days = [calls[d] for d in dates]
        ids = {d: i for i, d in enumerate(dates)}
        self.a, self.b = np.array([(ids[p["date_a"]], ids[p["date_b"]]) for p in self.pairs]).T
        a, b = self.a, self.b
        labels = [(int(p["year"]), p["clan"]) for p in self.pairs]
        daily = [(int(d[:4]), calls[d]["clan"]) for d in dates]
        if any(daily[i] != g or daily[j] != g or i >= j for i, j, g in zip(a, b, labels)):
            raise ValueError("Invalid pair or block")
        self.blocks = [
            np.array([i for i, label in enumerate(daily) if label == g]) for g in sorted(set(daily))
        ]
        counts = np.array(
            [[int(r[("unique" if unique else "n") + k]) for k in BINS] for r in self.days]
        )
        self.n = n = counts.sum(axis=1)
        prob = counts / n[:, None]
        self.y = 1 - np.sqrt(prob[a] * prob[b]).sum(axis=1)
        self.km, self.gaps, dlat, dlon = np.array(
            [[float(r[k]) for k in ("km", "days", "dlat", "dlon")] for r in self.pairs]
        ).T
        doy = np.array([date.fromisoformat(d).timetuple().tm_yday for d in dates])
        spatial = np.column_stack((np.log1p(self.km), dlat, dlon))
        self.base = np.column_stack(
            (spatial, np.log1p(self.gaps), (doy[a] + doy[b]) / 2, 1 / n[a] + 1 / n[b])
        )
        if nonlinear:
            self.base = np.column_stack((self.base, spatial**2))
        self.years = np.array([y for y, c in labels])
        sizes = Counter(labels)
        blocks_per_year = Counter(y for y, c in sizes)
        self.weights = np.array(
            [1 / (len(blocks_per_year) * blocks_per_year[y] * sizes[y, c]) for y, c in labels]
        )
        self.folds = []
        for year in sorted(blocks_per_year):
            test = self.years == year
            train = ~test
            self.folds.append((year, train, test, self.normalise(train), self.normalise(test)))

    def normalise(self, mask):
        w = self.weights[mask]
        return w / w.sum()

    def exposure(self, field="prior3_c", rng=None):
        temp = np.array([float(r[field]) for r in self.ocean])
        if rng is not None:
            for ids in self.blocks:
                temp[ids] = np.roll(temp[ids], rng.integers(len(ids)))
        return abs(temp[self.a] - temp[self.b])

    def day_ids(self, mask):
        return np.union1d(self.a[mask], self.b[mask])


def fit(x, y, w, test):
    """Minimise weighted MSE plus 0.1 times the sum of squared standardised slopes."""
    keep = np.ptp(x, axis=0) > 0
    x = x[:, keep]
    centre = w @ x
    sd = np.sqrt(w @ ((x - centre) ** 2))
    z = (x - centre) / sd
    intercept = w @ y
    beta = np.linalg.solve((z.T * w) @ z + PENALTY * np.eye(len(sd)), (z.T * w) @ (y - intercept))
    predicted = intercept + ((test[:, keep] - centre) / sd) @ beta
    if not keep[-1]:
        return predicted, 0.0, 0.0
    return predicted, beta[-1] / sd[-1], beta[-1]


def score(d, exposure):
    x = np.column_stack((d.base, exposure))
    estimates = np.empty((len(x), 2))
    results = []
    for year, train, test, w, v in d.folds:
        for i, features in enumerate((d.base, x)):
            pred, raw, std = fit(features[train], d.y[train], w, features[test])
            estimates[test, i] = pred
        mse0, mse1 = v @ ((estimates[test] - d.y[test, None]) ** 2)
        results.append(
            {
                "year": year,
                "baseline": mse0,
                "with_sst": mse1,
                "gain": mse0 - mse1,
                "relative_pct": 100 * (mse0 - mse1) / mse0 if mse0 else None,
                "slope_per_c": raw,
                "slope_per_sd": std,
            }
        )
    return results, estimates


def summary(label, results):
    a, b = [np.mean([r[key] for r in results]) for key in ("baseline", "with_sst")]
    return {
        "test": label,
        "years": len(results),
        "wins": sum(r["gain"] > 0 for r in results),
        "baseline": a,
        "with_sst": b,
        "gain": a - b,
        "relative_pct": 100 * (a - b) / a if a else None,
        "median_slope_per_c": np.median([r["slope_per_c"] for r in results]),
    }


def diagnostics(d, e, observed):
    rng = np.random.default_rng(SEED)
    null = np.empty(DRAWS)
    for k in range(DRAWS):
        folds, _ = score(d, d.exposure(rng=rng))
        null[k] = summary("shift", folds)["gain"]
    below, tied, above = [
        int(np.count_nonzero(m)) for m in (null < observed, null == observed, null > observed)
    ]
    corr = {}
    for key, v in (
        ("km", d.km),
        ("days", d.gaps),
        ("log1p_km", np.log1p(d.km)),
        ("log1p_days", np.log1p(d.gaps)),
    ):
        x, y = e - d.weights @ e, v - d.weights @ v
        corr[key] = (d.weights @ (x * y)) / np.sqrt((d.weights @ (x * x)) * (d.weights @ (y * y)))
    return {
        "seed": SEED,
        "draws": DRAWS,
        "below": below,
        "tied": tied,
        "above": above,
        "upper_tail": (above + tied + 1) / (1 + DRAWS),
        "fraction_beaten": below / DRAWS,
        "shift_quantiles_05_50_95": np.quantile(null, [0.05, 0.5, 0.95]).tolist(),
        "weighted_correlations": corr,
    }


def decide(primary, deletions, diagnostic):
    if primary["years"] < 7:
        return "descriptive only"
    if primary["gain"] <= 0 or primary["median_slope_per_c"] <= 0:
        return "evidence against the specified prediction"
    if (
        primary["wins"] >= 5
        and all(r["gain"] > 0 for r in deletions)
        and diagnostic["fraction_beaten"] >= 0.95
    ):
        return "promising association"
    return "inconclusive"


def run():
    for line in (HERE / "outputs.sha256").read_text().splitlines():
        digest, file = line.split()
        if sha256((HERE / file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unverified data file: {file}")
    d = Design()
    e = d.exposure()
    results, pred = score(d, e)
    primary = summary("primary", results)
    for row, (_, train, test, _, _) in zip(results, d.folds, strict=True):
        for label, mask in (("train", train), ("test", test)):
            idx = d.day_ids(mask)
            row[label + "_pairs"] = int(mask.sum())
            row[label + "_days"] = len(idx)
            row[label + "_codas"] = int(d.n[idx].sum())
            row[label + "_blocks"] = len({d.days[i]["clan"] + d.dates[i][:4] for i in idx})
    predictions = []
    for p, t, obs, (base, plus), weight in zip(d.pairs, e, d.y, pred, d.weights, strict=True):
        predictions.append(
            {
                "date_a": p["date_a"],
                "date_b": p["date_b"],
                "clan": p["clan"],
                "delta_c": t,
                "observed": obs,
                "baseline": base,
                "with_sst": plus,
                "sq_error_base": (obs - base) ** 2,
                "sq_error_sst": (obs - plus) ** 2,
                "gain": (obs - base) ** 2 - (obs - plus) ** 2,
                "weight": weight,
            }
        )
    deletions = []
    checks = []
    details = []
    for label, trial, field in [
        ("day_minus7", d, "minus7"),
        ("day_plus7", d, "plus7"),
        ("nonlinear_space", Design(nonlinear=True), "prior3_c"),
        ("unique_vectors", Design(unique=True), "prior3_c"),
        ("without_REG", Design(no_reg=True), "prior3_c"),
        *((f"drop_{y}", Design(drop_year=y), "prior3_c") for y, *_ in d.folds),
    ]:
        other, _ = score(trial, trial.exposure(field))
        record = summary(label, other)
        (deletions if label.startswith("drop_") else checks).append(record)
        details.extend(dict(test=label, **row) for row in other)
    diag = diagnostics(d, e, primary["gain"])
    diag["verdict"] = decide(primary, deletions, diag)
    OUT.mkdir(exist_ok=True)
    write("scores.csv", results)
    write("comparisons.csv", [primary, *checks, *deletions])
    write("sensitivity_folds.csv", details)
    write("predictions.csv", predictions)
    (OUT / "diagnostics.json").write_text(json.dumps(diag, indent=2, allow_nan=False) + "\n")
    print(diag["verdict"])
    print((OUT / "comparisons.csv").read_text())


if __name__ == "__main__":
    run()
