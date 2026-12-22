"""T-182. Cross-date naming with rejection. See acoustic-id-plan.md."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
from statistics import mean, median

import numpy as np

DEV = {date.fromisoformat(d) for d in (
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
    "2015-03-19", "2015-03-26", "2015-03-31")}
CALLS = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {CALLS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
        "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}
MS = 1_000_000  # nanoseconds


def rows(root, name):
    f = root / name
    if sha256(f.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Check version of {name}")
    with f.open(newline="") as stream:
        yield from csv.DictReader(stream)


def shapes(root):
    clicks = defaultdict(dict)
    indices = defaultdict(list)
    for r in rows(root, "clickspec.csv"):
        key, i = r.pop("codanum"), int(r.pop("clicknum"))
        indices[key].append(i)
        if i > 3:
            continue
        if i in clicks[key]:
            raise ValueError(f"Duplicate click {key} {i}")
        v = np.array([float(x) for hz, x in r.items() if 1000 <= float(hz) < 10000])
        if np.all(np.isfinite(v) & (v > 0)):
            clicks[key][i] = np.log(v) - np.log(v).mean()
    shapes_by_id = {k: np.mean([x[1], x[2], x[3]], axis=0)
                    for k, x in clicks.items() if set(x) == {1, 2, 3}}
    return shapes_by_id, indices


@dataclass
class Call:
    day: date
    tag: str
    row: int
    key: str
    name: str
    pulse: int
    timing: np.ndarray
    shape: np.ndarray


def sample(root, later, complete):
    meta = {r["codanum"]: r for r in rows(root, "codamd.csv") if r["focal"] == "True"}
    spectra, indices = shapes(root)
    counts, groups = defaultdict(Counter), defaultdict(list)
    for line, r in enumerate(rows(root, CALLS), 2):
        day = date(int(r["Date"][-4:]), 1, 1) + timedelta(days=int(r["Tag"][2:5])-1)
        if not later and day not in DEV:
            continue
        n = counts[day]
        size = int(float(r["nClicks"]))
        n["series"] += 1
        n["clicks"] += size
        if r["Focal"] != "1.0":
            n["other"] += 1
            continue
        if not 4 <= size <= 41:
            n["incomplete"] += 1
            continue
        gaps = tuple(round(float(r[f"ICI{i}"] or 0) * 1e9) for i in range(1, size))
        if min(gaps) <= 0:
            n["incomplete"] += 1
            continue
        groups[day, size].append((line, r, gaps))

    calls = []
    for (day, size), group in groups.items():
        n = counts[day]
        for line, r, gaps in group:
            key, tag = r["codaNUM2018"], r["Tag"]
            m = meta.get(key)
            ipi = [float(r[f"IPI{i}"] or 0) for i in (1, 2, 3)]
            if any(s["Tag"] != tag and all(abs(x-y) <= 2*MS for x, y in zip(gaps, h))
                   for _, s, h in group):
                n["disputed"] += 1
            elif (not m or not m["whale"] or m["whale"] != r["Name"]
                  or r["IDN"] in ("", "0", "9999")):
                n["no_credit"] += 1
            elif abs(round(float(m["Duration"]) * 1e9) - sum(gaps)) > MS:
                n["duration"] += 1
            elif not all(0 < x < 65535 for x in ipi):
                n["pulse"] += 1
            elif key not in spectra:
                n["spectrum"] += 1
            elif complete and sorted(indices[key]) != list(range(1, size+1)):
                n["mismatch"] += 1
                print("mismatch", day, line, key, size, sorted(indices[key]))
            else:
                n["kept"] += 1
                n["kept_clicks"] += size
                timing = np.log([gaps[0]/1e9, gaps[1]/1e9, sum(gaps)/1e9, size])
                calls.append(Call(day, tag, line, key, m["whale"],
                                  round(median(ipi)*MS), timing, spectra[key]))
    assert len({c.key for c in calls}) == len(calls)
    for d, n in sorted(counts.items()):
        if (d in DEV) != later:
            print("flow", d, dict(n))
    print("total", dict(sum((n for d, n in counts.items() if (d in DEV) != later), Counter())))
    return sorted(calls, key=lambda c: c.row)


def features(calls):
    blocks = {"P": np.array([[c.pulse] for c in calls], float),
              "T": np.stack([c.timing for c in calls]),
              "S": np.stack([c.shape for c in calls])}
    blocks["R"] = blocks["S"].copy()
    tags = defaultdict(list)
    for i, c in enumerate(calls):
        tags[c.day, c.tag].append(i)
    for ix in tags.values():
        blocks["R"][ix] = np.roll(blocks["S"][ix], len(ix)//2, axis=0)
    return blocks


def distances(x, train, test, groups):
    """Mean squared distance to each name, weighting its training days equally."""
    sd = x[train].std(axis=0)
    z = (x - x[train].mean(axis=0)) / np.where(sd > 0, sd, 1)
    centers = np.stack([np.mean([z[ix].mean(axis=0) for ix in days.values()], axis=0)
                        for days in groups.values()])
    return ((z[train + test, None, :] - centers)**2).mean(axis=2)


def predict(dist, names, cutoff, margin=0):
    order = np.argsort(dist, axis=1)
    best, other = np.take_along_axis(dist, order[:, :2], axis=1).T
    accept = ((best <= cutoff + 1e-12) & (other >= margin)
              & ~np.isclose(best, other, rtol=0, atol=1e-12))
    return np.where(accept, names[order[:, 0]], "-")

METHODS = ("P", "PT", "S", "PTS", "PTR", "fixed", "force", "remove", "unknown")


def evaluate(calls, blocks, test, held):
    sizes = Counter((c.name, c.day) for c in calls if c.day in DEV - held)
    train = [i for i, c in enumerate(calls) if sizes[c.name, c.day] >= 5]
    groups = defaultdict(lambda: defaultdict(list))
    for i in train:
        c = calls[i]
        groups[c.name][c.day].append(i)
    names = np.array(list(groups), dtype=str)
    truth = np.array([calls[i].name for i in train + test])
    match = truth[:, None] == names
    guesses = {m: np.full(len(test), "-") for m in METHODS}
    print("enrolled", sorted(held) or "replay", dict(Counter(calls[i].name for i in train)))
    if len(names) >= 2:
        ref = np.array([median(median(calls[i].pulse for i in ix) for ix in days.values())
                        for days in groups.values()])
        fixed = abs(blocks["P"][test] - ref)
        guesses["fixed"] = predict(fixed, names, MS/20, MS/10)
        d = {k: distances(x, train, test, groups) for k, x in blocks.items()}
        for method in ("P", "PT", "S", "PTS", "PTR"):
            all_dist = sum(d[k] for k in method)/len(method)
            impostor = np.where(match, np.inf, all_dist)[:len(train)].min(axis=1)
            cutoff = np.quantile(impostor, .05, method="lower")
            query = all_dist[len(train):]
            guesses[method] = predict(query, names, cutoff)
            if method == "PTS":
                guesses["force"] = predict(query, names, np.inf)
                masked = np.where(match[len(train):], np.inf, query)
                guesses["remove"] = predict(masked, names, cutoff)
                print("PTS threshold", round(float(cutoff), 8))
    return [(calls[i], calls[i].name in groups, {m: guesses[m][j] for m in METHODS})
            for j, i in enumerate(test)]


def rate(trials, model, known):
    by_day = defaultdict(list)
    for c, k, guesses in trials:
        if k == known:
            g = guesses[model]
            by_day[c.day].append(bool(g == c.name if known else g != "-"))
    values = [mean(v) for v in by_day.values()]
    return mean(values) if values else float("nan")


def score(trials, model):
    return (rate(trials, model, True) + 1 - rate(trials, model, False))/2


def report(label, trials):
    known = sum(k for _, k, _ in trials)
    for model in METHODS:
        if model == "remove":
            named = [(c.day, g[model] != "-") for c, k, g in trials if k]
            days = {d for d, _ in named}
            if days:
                avg = mean(mean(bool(v) for d, v in named if d == day) for day in days)
                print(label, "remove", sum(bool(v) for _, v in named), "/", known, f"{avg:.4f}")
            continue
        hits = sum(int(k and g[model] == c.name) for c, k, g in trials)
        wrong = sum(int(k and g[model] not in ("-", c.name)) for c, k, g in trials)
        false = sum(int(not k and g[model] != "-") for _, k, g in trials)
        print(label, model, f"{hits}/{known}", "wrong", wrong,
              f"{false}/{len(trials)-known}", "abstain", len(trials)-hits-wrong-false,
              f"{rate(trials, model, True):.4f} {rate(trials, model, False):.4f}",
              f"{score(trials, model):.4f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--later", action="store_true")
    parser.add_argument("--complete", action="store_true",
                        help="post hoc sensitivity requiring all spectral indices to match")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls = sample(args.directory, args.later, args.complete)
    blocks = features(calls)
    tests = {c.day for c in calls} - DEV if args.later else DEV
    trials = []
    for dates in ([tests] if args.later else [{d} for d in sorted(tests)]):
        test = [i for i, c in enumerate(calls) if c.day in dates]
        trials.extend(evaluate(calls, blocks, test, dates & DEV))
    trials.sort(key=lambda t: (t[0].day, t[0].row))
    print("date model hits/known wrongKnown false/absent abstain recall falseRate score")
    report("all", trials)
    for day in sorted(tests):
        subset = [t for t in trials if t[0].day == day]
        print(day, dict(Counter(c.name for c, _, _ in subset)))
        report(day, subset)
    print("omit recall falseRate score gainOverP")
    for attr in ("day", "name"):
        for value in sorted({getattr(c, attr) for c, _, _ in trials}):
            rest = [t for t in trials if getattr(t[0], attr) != value]
            full = score(rest, "PTS")
            print("omit", value, f"{rate(rest, 'PTS', True):.4f} {rate(rest, 'PTS', False):.4f}",
                  f"{full:.4f} {full-score(rest, 'P'):+.4f}")
    if args.details:
        print("detail day tag row codanum name enrolled", *METHODS)
        for c, k, g in trials:
            print("detail", c.day, c.tag, c.row, c.key, c.name, int(k), *(g[m] for m in METHODS))


if __name__ == "__main__":
    main()
