"""Transfer the original S03 probability tables to Dominica without refitting."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean

import numpy as np


PINS = {
    "S03/codasp.galapagos.20260423.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "S19A/dswp-2014-2016-retagged-maor-2025.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
CUT = date(2015, 4, 1)


def inputs(root):
    result = []
    for name, pin in PINS.items():
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != pin:
            raise ValueError(name)
        with path.open(encoding="utf-8-sig", newline="") as f:
            records = {}
            for line, r in enumerate(csv.DictReader(f), 2):
                key = r.get("codanum", r.get("codaNUM2018"))
                if name.startswith("S03"):
                    key = (r["date"], key)
                if key in records or not key:
                    raise ValueError((name, line))
                records[key] = (line, r)
            result.append(records)
    return result


def collections(root, n):
    gala, spec, meta, catalog, tags = inputs(root)
    pac = defaultdict(list)
    for line, row in gala.values():
        day = date.fromisoformat(row["date"])
        s = row["autovpkcodastr"][:n]
        pac[day]
        if len(s) == n and set(s) <= set("ai"):
            pac[day].append((line, s))
    dates = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    for key, (line, row) in spec.items():
        counts["total"] += 1
        if any(key not in x for x in [meta, catalog, tags]):
            counts["missing join"] += 1
            continue
        cat, tag = catalog[key][1], tags[key][1]
        day = datetime.strptime(cat["Date"].replace("-", "/"), "%d/%m/%Y").date()
        if day in pac:
            raise ValueError("date overlap")
        if tag["Tag"][2:5] != day.strftime("%j"):
            counts["tag day mismatch"] += 1
            continue
        s = row["autovpkcodastr"]
        if len(s) != Decimal(tag["nClicks"]) or len(s) != Decimal(cat["nClicks"]) or set(s)-set("ai"):
            counts["length or alphabet"] += 1
            continue
        spans = [Decimal(t["Duration"]) for t in (meta[key][1], tag, cat)]
        if max(spans)-min(spans) > Decimal(".001"):
            counts["duration"] += 1
            continue
        if len(s) < n:
            counts["short"] += 1
            continue
        counts["eligible"] += 1
        dates[day][tag["Tag"]].append((line, s))
    print("S58B", dict(counts), "multiple recorders", sum(len(v)>1 for v in dates.values()))
    primary = {d: v[min(v, key=lambda tag: (-len(v[tag]), tag))] for d, v in sorted(dates.items())}
    alternate = {d: v[max(v)] for d, v in sorted(dates.items())}
    print("primary rows days", sum(map(len, primary.values())), len(primary),
          "alternate", sum(map(len, alternate.values())), len(alternate),
          "changed dates", sum(primary[d] != alternate[d] for d in primary))
    return dict(sorted(pac.items())), primary, alternate


def summary(label, matrix):
    a = np.array(matrix)
    if len(a) < 2:
        print(label, "insufficient dates", len(a))
        return
    gain = a[:, :-1]-a[:, [-1]]
    omit = (gain.sum(axis=0)-gain)/(len(a)-1)
    draws = np.random.default_rng(3401).integers(len(a), size=(10000, len(a)))
    print(label, "days", len(a), "averages", a.mean(axis=0))
    print("gain, relative", gain.mean(axis=0), gain.mean(axis=0)/a.mean(axis=0)[:-1])
    print("95% limits", np.quantile(gain[draws].mean(axis=1), [.025, .975], axis=0))
    print("omit", omit.min(axis=0), omit.max(axis=0), "wins", (gain > 1e-12).sum(axis=0))


def codes(word):
    return word[1]+word[3], word[0]+word[4], int(word[2] == "a")


def fit(pac):
    counts = defaultdict(Counter)
    for d in list(pac)[:12]:
        for line, word in pac[d]:
            pair, edge, y = codes(word)
            for k in (pair, (pair, edge.count("a")), (pair, edge)):
                counts[k][y] += 1

    def predict(pair, edge):
        near = counts[pair]
        p = (near[1]+1)/(near.total()+2)

        def refine(value):
            sub = counts[pair, value]
            return (sub[1]+8*p)/(sub.total()+8)

        return p, refine(edge.count("a")), refine(edge)

    print("training cases", sum(len(pac[d]) for d in list(pac)[:12]))
    return predict


def evaluate(label, days, model, writer=None, orientation=False, exact=False):
    groups, totals, cases, matrix = defaultdict(list), Counter(), [], []
    for day, calls in sorted(days.items()):
        losses = []
        for line, word in calls:
            pair, edge, y = codes(word)
            if orientation and edge[0] == edge[1] or exact and len(word) != 5:
                continue
            pred = model(pair, edge)
            v = (np.array(pred)-y)**2
            losses.append(v)
            totals[day] += 1
            groups[day, pair].append((y, pred[2]))
            ref = 1 if orientation else 0
            cases.append((v[ref]-v[2], line, day, pair, edge, y, *pred))
            if writer is not None:
                writer.writerow([label, day, line, pair, edge, y, *pred])
        if losses:
            matrix.append(np.mean(losses, axis=0))
            if label == "primary":
                print(day, len(losses), *np.round(matrix[-1], 6))
    print(label, "calls", len(cases))
    summary(label, matrix)
    if label not in ("primary", "different"):
        return
    print("worst best", min(cases), max(cases))
    rng = np.random.default_rng(34745)
    sim = np.zeros(999)
    changed = 0
    for (day, pair), rows in sorted(groups.items()):
        y, z = map(np.array, zip(*rows))
        changed += len(y)*int(np.ptp(z) > 1e-12)
        perturbed = rng.permuted(np.tile(z, (999, 1)), axis=1)
        sim += ((perturbed-y)**2).sum(axis=1)/len(totals)/totals[day]
    real = np.mean(matrix, axis=0)[-1]
    print("variable predictions, shuffle mean, at least as good", changed, sim.mean(), sum(sim <= real+1e-12))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", type=Path, required=True)
    args = p.parse_args()
    pac, primary, alternate = collections(args.root, 5)
    model = fit(pac)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("sample day line pair edge target near count ordered".split())
        evaluate("primary", primary, model, out)
        evaluate("alternate", alternate, model, out)
    evaluate("different", primary, model, orientation=True)
    evaluate("exact-five", primary, model, exact=True)
    evaluate("early", {d: v for d, v in primary.items() if d < CUT}, model)
    evaluate("late", {d: v for d, v in primary.items() if d >= CUT}, model)


if __name__ == "__main__":
    main()
