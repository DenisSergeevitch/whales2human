"""T-1422. Transport fixed Caribbean coefficients; never fit on Pacific outcomes."""

import csv
import runpy
import sys
from collections import Counter
from datetime import date
from hashlib import file_digest
from math import isfinite, sqrt
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE / "meter.py"))
Call = base["Call"]
PACIFIC = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def day(text, year):
    try:
        d = date.fromisoformat(text)
    except ValueError:
        return None
    return text if d.isoformat() == text and text[:4] == year else None


def verify(root):
    pins = [
        line.split("\t")[:2]
        for line in (HERE / "inputs.tsv").read_text().splitlines()[:2]
    ]
    if [line[1] for line in pins] != ["dialogues.csv", "acoustic.xlsx"]:
        raise ValueError("unexpected pins")
    for digest, name in [*pins, (PACIFIC, "pacific_coda_data.csv")]:
        with (root / name).open("rb") as f:
            if file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(name)


def pacific(path):
    rows = []
    counts = Counter()
    bad = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["rows"] += 1
            d = day(r["date"], r["year"])
            if not d:
                bad.append(i)
                continue
            if int(r["nclicks"]) != 5:
                counts["other"] += 1
                continue
            g = tuple(float(r[f"ICI{j}"] or 0) for j in range(1, 5))
            if any(not isfinite(x) or x <= 0 for x in g):
                counts["invalid"] += 1
                continue
            rows.append(Call(d, i, g))
    if bad != [19264, *range(21927, 21963)]:
        raise ValueError(bad)
    print(
        "S02",
        counts["rows"],
        "bad dates",
        len(bad),
        "other length",
        counts["other"],
        "invalid",
        counts["invalid"],
        "usable fives",
        len(rows),
    )
    return rows


def panel(rows, thin=True, verbose=False):
    fives = [z for z in rows if len(z.g) == 4]
    days = base["by"](fives, lambda z: z.date)
    kept = [x for seq in days.values() for x in base["thin"](seq)] if thin else fives
    slow = [x for x in kept if base["slow"](x.g)]
    out = [x for x in slow if base["early"](x.g)]
    if verbose:
        print("five / kept / slow / early", len(fives), len(kept), len(slow), len(out))
    return sorted(out, key=lambda z: z.i)


def fit(rows):
    constant, k, end = base["training"](rows)
    return k, median(x.g[3] / sqrt(x.h) for x in rows), constant, end


def predict(model, h, c):
    k, b, constant, end = model
    return k * h, b * sqrt(h), constant, c, end * h - c


LABELS = ("sqrt", "constant", "repeat", "endpoint")


def summary(days, loss):
    groups = base["by"](range(len(days)), days.__getitem__)
    dates = sorted(groups)
    years = sorted({d[:4] for d in dates})
    av = np.array([loss[groups[d]].mean(axis=0) for d in dates])
    scores = av.mean(axis=0)
    gains = av[:, 1:] - av[:, :1]
    rng = np.random.default_rng(719)
    boot = rng.integers(0, len(dates), size=(10000, len(dates)))
    ci = np.percentile(gains[boot].mean(axis=1), [2.5, 97.5], axis=0)
    omit = (
        np.array([gains[[d[:4] != y for d in dates]].mean(axis=0) for y in years])
        if len(years) > 1
        else np.full((1, 4), np.nan)
    )
    big = max(dates, key=lambda d: len(groups[d]))
    others = [d != big for d in dates]
    diff = gains.mean(axis=0)
    floor = omit.min(axis=0)
    enough = len(days) >= 30 and len(dates) >= 5 and len(years) >= 3
    return {
        "scores": scores,
        "ci": ci,
        "av": av,
        "dates": dates,
        "groups": groups,
        "years": years,
        "big": big,
        "drop_big": av[others].mean(axis=0) if any(others) else np.full(5, np.nan),
        "gain": diff,
        "omit_min": floor,
        "omit_max": omit.max(axis=0),
        "enough": enough,
        "superior": enough
        and min(diff[:3]) >= 1
        and min(floor[:3]) > 0
        and ci[0, 0] > 0,
        "endpoint": enough and diff[3] >= 5 and floor[3] > 0,
    }


def matrix(rows, model):
    return 1000 * np.array(
        [[abs(y - z.g[3]) for y in predict(model, z.h, z.g[2])] for z in rows]
    )


def report(rows, model, details=False):
    if not rows:
        print("Inconclusive: no eligible calls")
        return
    fmt = base["fmt"]
    l = matrix(rows, model)
    v = summary([z.date for z in rows], l)
    print(
        "n dates years",
        len(rows),
        len(v["dates"]),
        len(v["years"]),
        "order: prop sqrt constant repeat endpoint, ms",
    )
    print("date MAE", fmt(v["scores"]), "pooled", fmt(l.mean(axis=0)))
    print("drop", v["big"], len(v["groups"][v["big"]]), fmt(v["drop_big"]))
    for j, rival in enumerate(LABELS):
        delta = l[:, j + 1] - l[:, 0]
        loss = int(np.argmin(delta))
        z = rows[loss]
        print(
            rival,
            "gain, CI, omit-year range",
            fmt([v["gain"][j], *v["ci"][:, j], v["omit_min"][j], v["omit_max"][j]]),
            "wins/losses/ties",
            sum(delta > 1e-9),
            sum(delta < -1e-9),
            sum(abs(delta) <= 1e-9),
            "min gain row",
            z.i,
            z.date,
            fmt([delta[loss]]),
        )
    if details:
        print(
            "support / superiority / endpoint",
            v["enough"],
            v["superior"],
            v["endpoint"],
        )
        for d, a in zip(v["dates"], v["av"]):
            print(d, len(v["groups"][d]), fmt(a))


def main(root):
    verify(root)
    pools, _ = base["catalogue"](root)
    s01 = [z for z in base["dialogues"](root)[0] if z.date != base["SEED"]]
    train = panel(pools["fit"])
    model = fit(train)
    if len(train) != 976 or abs(model[0] - 0.4795348660117824) > 1e-12:
        raise ValueError("changed training set")
    print("fit n", len(train), "prop, sqrt, constant, endpoint (seconds)", model)
    pac = pacific(root / "pacific_coda_data.csv")
    for name, rows, thin in [
        ("S01 other", s01, True),
        ("S28V late", pools["late"], True),
        ("S02 raw", pac, False),
        ("S02 primary", pac, True),
    ]:
        print(name)
        report(panel(rows, thin, True), model, name == "S02 primary")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
