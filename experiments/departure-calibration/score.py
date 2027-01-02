"""Audit probability allocation on the published #172 roster, no raw tags."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import mean

SOURCE = Path(__file__).resolve().parents[1] / "t01-listener-events.csv"
DIGEST = "95b89c5076d2f372b1fe1b3776d468ccae54cd2e18d51787ebeb9278c2dd78d6"


def read():
    if sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected the corrected #172 roster")
    with SOURCE.open() as stream:
        raw = list(csv.DictReader(stream))
    clean = [r for r in raw if r["overlap"] == "0"]
    rows = [r for r in clean if r["cross_tag_dup"] == "0"]
    print("input, after overlap, retained", len(raw), len(clean), len(rows))
    for r in rows:
        r["y"] = int(r["departed"])
        r["state"] = 2 if int(r["descending"]) else int(float(r["speed"]) > 0)
    return rows


def group(rows, *keys):
    cells = defaultdict(list)
    for r in rows:
        cells[tuple(r[k] for k in keys)].append(r)
    return cells.values()


def forecast(train, test, prior):
    counts = defaultdict(list)
    for r in train:
        for key in [(), (r["state"],), (r["state"], r["fast"])]:
            counts[key].append(r["y"])
    rates = {k: F(2 * sum(v) + prior, 2 * (len(v) + prior)) for k, v in counts.items()}
    for r in test:
        q = rates[()]
        h = rates.get((r["state"],), q)
        a = rates.get((r["state"], r["fast"]), h)
        yield dict(r, Q=q, H=h, A=a, half=h/2, blend=(q+h)/2, zero=F(0))


def avg(rows, key):
    return mean(F(r[key]) for r in rows)


def measures(rows, key):
    p, y = avg(rows, key), avg(rows, "y")
    loss = [(r[key] - r["y"]) ** 2 for r in rows]
    pos = sum(v for r, v in zip(rows, loss) if r["y"]) / F(len(rows))
    var = mean((r[key]-p)**2 for r in rows)
    cov = mean((r[key]-p)*(r["y"]-y) for r in rows)
    bias = (p-y)**2
    cell_error = sum(len(c)*(avg(c, key)-avg(c, "y"))**2
                     for c in group(rows, "state", "fast")) / len(rows)
    assert mean(loss) == bias + var - 2*cov + y*(1-y)
    return mean(loss), bias, cell_error, mean(loss)-cell_error, var, -2*cov, pos, mean(loss)-pos


def shuffle(rows, *keys):
    # Expected loss change after reassigning each probability within its cell.
    change = F(0)
    movable = mixed = 0
    for cell in group(rows, *keys):
        if len({r["A"] for r in cell}) > 1:
            mixed += len(cell)
            if 0 < avg(cell, "y") < 1:
                movable += len(cell)
        center = avg(cell, "A")
        change += 2*sum((r["A"]-center)*r["y"] for r in cell)
    return change/len(rows), mixed, movable


def folds(rows, prior):
    for date in sorted({r["date"] for r in rows}):
        train = [r for r in rows if r["date"] != date]
        test = [r for r in rows if r["date"] == date]
        yield list(forecast(train, test, prior))


def display(*scores):
    return " ".join(f"{float(x):.9f}" for x in scores)


def summary(days, model):
    return tuple(map(mean, zip(*(measures(d, model) for d in days))))


def audit(rows, prior):
    days = list(folds(rows, prior))
    print("date n events Q H A (Brier), A mean, A shuffled minus actual (local, date)")
    changes = []
    for day in days:
        local = shuffle(day, "tag", "rec", "whale", "state")
        changes.append((*local, shuffle(day)[0]))
        print(day[0]["date"], len(day), sum(r["y"] for r in day),
              display(*(measures(day, k)[0] for k in "QHA"), avg(day, "A"),
                      local[0], changes[-1][-1]))
    print("local mixed-risk rows, also mixed outcomes", *(sum(x[i] for x in changes) for i in (1, 2)))
    print("shuffle gain local, date", display(*(mean(x[i] for x in changes) for i in (0, 3))))
    print("model Brier mean_error cell_error residual variance -2cov events non-events")
    results = {m: summary(days, m) for m in ("Q", "H", "A", "half", "blend", "zero")}
    for m, scores in results.items():
        print(m, display(*scores))
    print("A-H", display(*(a-h for a, h in zip(results["A"], results["H"]))))
    for fast in ("0", "1"):
        cells = [[r for r in d if r["fast"] == fast] for d in days]
        present = [c for c in cells if c]
        print("fast", fast, "n", sum(map(len, cells)), "dates", len(present),
              "A observed", display(*(mean(avg(c, k) for c in present) for k in ("A", "y"))))
    # Solve E[(sH-y)^2] = E[(A-y)^2] on the equal-date scale.
    x = mean(mean(r["H"]**2 for r in d) for d in days)
    z = mean(mean(r["H"]*r["y"] for r in d) for d in days)
    delta = z*z - x*(results["zero"][0]-results["A"][0])
    if x == 0:
        print("hindsight H factors", "all" if results["zero"] == results["A"] else "none")
    else:
        roots = [(z+sign*sqrt(delta))/x for sign in (-1, 1)] if delta >= 0 else []
        print("hindsight H factors", sorted({round(v, 9) for v in roots if 0 <= v <= 1}))
    if not prior:
        # Post-score: constant training-rate scaling when every event has Q = 0.
        assert all(not r["Q"]*r["y"] for d in days for r in d)
        print("post hoc matching Q factor", display(sqrt(
            (results["A"][0]-results["zero"][0]) / (results["Q"][0]-results["zero"][0]))))
    for day in days:
        date = day[0]["date"]
        others = list(folds([r for r in rows if r["date"] != date], prior))
        print("omit", date, "H-A", display(summary(others, "H")[0]-summary(others, "A")[0]))


if __name__ == "__main__":
    data = read()
    for omit in ([], [932, 935, 938, 940], [935, 938, 940]):
        for prior in (0, 1):
            print("\nomit lines", omit, "half-count", bool(prior))
            audit([r for r in data if int(r["dialogue_row"]) not in omit], prior)
