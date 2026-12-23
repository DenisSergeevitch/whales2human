"""T-249. Match annual juvenile IPI summaries. See juvenile-voice-plan.md."""
import argparse
import hashlib
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import linear_regression, mean

ARTICLE = "61b7666a9f013664ace830879dd571d70a2847883910ed073e07596d6163bc0d"
SUPPLEMENT = "dd569627061b8e657563d04d7b9e3f3c885226714631deb4959581b77e015862"
YEARS = (2013, 2015, 2016, 2017, 2018, 2019, 2020, 2022)
# Figure 3 legend in reading order. Use the spelling in Table S1.
LEGEND = dict(zip((
    "1f77b4", "ff7f0e", "2ca02c", "d62728", "9467bd", "8c564b",
    "e377c2", "7f7f7f", "bcbd22", "17becf", "0000ff", "bf00bf",
), (
    "Chesna", "Lana", "Miss Tautou", "Zoé", "Alexander", "Ali",
    "Arthur", "Baptiste", "Daren", "Éliot", "Roméo", "Tache Blanche",
), strict=True))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def table(pdf):
    text = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "2", "-l", "2", str(pdf), "-"],
        encoding="utf-8")
    require(" ".join(map(str, YEARS)) in " ".join(text.split()), "S1 header")
    animals = {}
    for line in text.splitlines():
        if " True " not in line:
            continue
        name, fields = re.split(r"\s+True\s+", line.strip())
        _, _, birth, _, total, array, *cells = fields.split()
        counts = dict(zip(YEARS, map(int, cells), strict=True))
        require(sum(counts.values()) == int(total) and name not in animals, name)
        animals[name] = (date.fromisoformat(birth), float(array),
                         [y for y in YEARS if counts[y]])
    require(set(animals) == set(LEGEND.values()), "S1 names")
    return animals


def bars(pdf):
    # Poppler preserves the page transform and draws each vertical error
    # bar as one M-L segment. Adult series also have horizontal bars.
    with tempfile.TemporaryDirectory() as d:
        svg = Path(d) / "figure.svg"
        subprocess.run(["pdftocairo", "-f", "5", "-l", "5", "-svg",
                        str(pdf), str(svg)], check=True)
        page = ET.parse(svg)
    panels = ({}, {})
    for path in page.iter():
        attrs = dict(item.split(":", 1) for item in path.get("style", "").split(";")
                     if ":" in item)
        attrs.update(path.attrib)
        if attrs.get("stroke-width") != "0.41":
            continue
        rgb = re.findall(r"([\d.]+)%", attrs.get("stroke", ""))
        color = "".join(f"{round(float(v) * 2.55):02x}" for v in rgb)
        if color not in LEGEND:
            continue
        a, b, c, e, tx, ty = map(float, attrs["transform"][7:-1].split(","))
        if ty > 236 or b or c:  # legend or another figure
            continue
        segments = [list(map(float, s.replace("L", " ").split()))
                    for s in attrs["d"].split("M")[1:]]
        if any(abs(x - u) > .001 for x, _, u, _ in segments):
            continue
        # Read axis ticks in SVG page points. Full: ages 0,50 and IPI
        # 1,4 ms. Inset: ages 0,8 and IPI 1,3.5 ms. Use bar midpoints.
        if tx < 280:
            panel, x0, dx = panels[0], 196.462561, (513.573856 - 196.462561) / 50
            y0, dy = 224.037973, (224.037973 - 53.564646) / 3
        else:
            panel, x0, dx = panels[1], 287.486833, (493.330502 - 287.486833) / 8
            y0, dy = 215.501481, (215.501481 - 127.107951) / 2.5
        name = LEGEND[color]
        require(name not in panel, f"duplicate series {name}")
        panel[name] = sorted(((tx + a*x - x0) / dx,
                              1 + (y0 - ty - e*(y+v)/2) / dy)
                             for x, y, _, v in segments)
    return panels


def observations(article, supplement):
    for path, digest in ((article, ARTICLE), (supplement, SUPPLEMENT)):
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest,
                f"unexpected PDF: {path.name}")
    animals = table(supplement)
    full, inset = bars(article)
    require(animals.keys() == full.keys() == inset.keys(), "Figure 3 names")
    data, differences = {}, []
    for name, (birth, array, years) in animals.items():
        born = birth.year + (birth.timetuple().tm_yday - 1) / 365.25
        for year, (age, value) in zip(years, full[name], strict=True):
            require(year <= born + age < year + 1, f"age: {name} {year}")
            data[name, year] = value
        visible = [p for p in full[name] if p[0] < 8.6]
        for (age, value), (x, y) in zip(visible, inset[name], strict=True):
            require(abs(age - x) < .002, f"inset age: {name}")
            differences.append(abs(value - y))
    require(max(differences) < .0002, "inset IPI")
    print(f"{len(animals)} juveniles, {len(data)} annual points, "
          f"{len(differences)} inset checks, max Δ {max(differences):.6f} ms")
    print("All-JASON histories:", [n for n, (_, pct, _) in animals.items()
                                  if pct == 100])
    return data


METHODS = ("fixed", "constant", "growth")
EPS = 1e-9


def train(data, cutoff, omit=None):
    gallery = {}
    pairs = []
    for (name, year), value in sorted(data.items()):
        if year > cutoff:
            continue
        gallery[name] = (year, value)
        if name != omit and (name, year - 1) in data:
            pairs.append((data[name, year - 1], value))
    slope, intercept = linear_regression(*zip(*pairs))
    gain = mean(y - x for x, y in pairs)
    if omit is None:
        print(f"Through {cutoff}: {len(gallery)} candidates, {len(pairs)} pairs, "
              f"gain={gain:.6f}, growth={intercept:.6f}+{slope:.6f}x")
    return gallery, (gain, intercept, slope)


def forecast(gallery, fit, year, method):
    gain, intercept, slope = fit
    result = {}
    for name, (last, value) in gallery.items():
        if method == "constant":
            value += (year - last) * gain
        elif method == "growth":
            for _ in range(year - last):
                value = intercept + slope * value
        result[name] = value
    return result


def nearest(predictions, query):
    distances = sorted((abs(query - v), n) for n, v in predictions.items())
    margin = distances[1][0] - distances[0][0]
    winner = distances[0][1] if margin > EPS else "abstain"
    return winner, margin, dict((n, d) for d, n in distances)


def score(rows, omit=None):
    # A year gets the same weight regardless of the number of returns.
    return mean(mean(w == n for n, w in pairs.items() if n != omit)
                for pairs in rows.values())


def evaluate(queries, gallery, fit, method, restricted=False, details=False):
    rows, errors, stable = {}, [], []
    for year, animals in queries.items():
        pred = forecast(gallery, fit, year, method)
        if restricted:
            pred = {n: pred[n] for n in animals}
        rows[year] = {}
        for name, value in animals.items():
            win, gap, dist = nearest(pred, value)
            rows[year][name] = win
            errors.append(dist[name])
            if details:
                rank = 1 + sum(d < dist[name] - EPS for d in dist.values())
                flips = [nearest(pred, value + d)[0] for d in (-.01, .01)]
                if win != "abstain" and flips == [win, win]:
                    stable.append(name == win)
                print(f"{year} {name} -> {win} rank={rank} gap={gap:.6f} "
                      f"true_error={dist[name]:.6f} ±.01={flips}")
    if details or restricted:
        totals = [f"{sum(k == v for k, v in r.items())}/{len(r)}"
                  for r in rows.values()]
        print("returners" if restricted else "all", method, *totals,
              f"balanced={float(score(rows)):.4f} pooled_MAE={mean(errors):.6f}")
    if details and method == "growth":
        print(f"Stable: {sum(stable)}/{len(stable)} right, "
              f"{len(stable)}/{len(errors)} retained")
    return rows


def null(rows):
    # Integer statistic proportional to year-balanced accuracy. Permute
    # labels, never predictions (a prediction may occur multiple times).
    counts = []
    for pairs in rows.values():
        counts.append([sum(w == n for w, n in zip(pairs.values(), names))
                       for names in permutations(pairs)])
    weights = [len(pairs) for pairs in reversed(list(rows.values()))]
    require(len(weights) == 2, "two test years")
    dist = Counter(a*weights[0] + b*weights[1] for a, b in product(*counts))
    obs = counts[0][0]*weights[0] + counts[1][0]*weights[1]
    tail = sum(v for k, v in dist.items() if k >= obs)
    print(f"label null >= observed: {tail}/{sum(dist.values())}", sorted(dist.items()))


def diagnose(data, cutoff, gallery, queries):
    """Post hoc. Check extrapolation and all comparable changes of order."""
    training = [v for (n, y), v in data.items() if y < cutoff and (n, y + 1) in data]
    for y, animals in queries.items():
        outside = [n for n in animals if not min(training) <= gallery[n][1] <= max(training)]
        comparable = [(a, b) for a, b in combinations(animals, 2)
                      if gallery[a][0] == gallery[b][0]]
        flips = []
        for a, b in comparable:
            prior = gallery[a][1] - gallery[b][1]
            later = animals[a] - animals[b]
            if prior * later < 0:
                flips.append((a, b, round(prior, 5), round(later, 5)))
        print(f"{y} outside training inputs: {outside}. "
              f"Order reversals {len(flips)}/{len(comparable)}: {flips}")


def run(data, test):
    cutoff, years = (2019, (2020, 2022)) if test else (2018, (2019,))
    gallery, fit = train(data, cutoff)
    queries = {y: {n: data[n, y] for n in gallery if (n, y) in data} for y in years}
    require(all(len(r) >= 3 for r in queries.values()), "insufficient returns")
    fixed, constant, growth = [
        evaluate(queries, gallery, fit, m, details=True) for m in METHODS]
    if not test:
        return
    null(growth)
    for method in METHODS:
        restricted = evaluate(queries, gallery, fit, method, restricted=True)
        if method == "growth":
            null(restricted)
    gains = {}
    for n in sorted(set().union(*queries.values())):
        gains[n] = score(growth, n) - score(fixed, n)
        print(f"exclude {n} from scoring: growth − fixed {gains[n]:+.4f}")
    for n in gallery:
        if any(k == n and y <= cutoff and (n, y - 1) in data for k, y in data):
            _, refit = train(data, cutoff, omit=n)
            rows = evaluate(queries, gallery, refit, "growth")
            print(f"exclude {n} from fit: growth {score(rows):.4f}")
    if score(growth) <= score(fixed) or any(
            score({y: r}) < .5 for y, r in growth.items()):
        print("Retire")
    elif score(growth) > score(constant) and min(gains.values()) > 0:
        print("Candidate")
    else:
        print("Inconclusive")
    diagnose(data, cutoff, gallery, queries)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("article", type=Path)
    cli.add_argument("supplement", type=Path)
    cli.add_argument("--test", action="store_true", help="score 2020 and 2022")
    args = cli.parse_args()
    run(observations(args.article, args.supplement), args.test)
