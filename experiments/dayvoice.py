"""Finite-population comparison of ten-call samples on disjoint date sets."""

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


def moments(days):
    result = {}
    for d, rows in days.items():
        n = len(rows)
        if n >= 20:
            p = fmean(s[0] == "a" for line, s in rows)
            # Disjoint ten-call means have negative covariance.
            result[d] = p, p*(1-p)*(n-10)/(10*(n-1)), -p*(1-p)/(n-1), n
    return result


def score(label, data, prior, writer):
    values = []
    for d, (p, variance, covariance, n) in data.items():
        others = [record for k, record in data.items() if d != k]
        q = prior if prior is not None else fmean(other[0] for other in others)
        base = (q-p)**2+variance
        own = ((q-p)/2)**2+1.25*variance-covariance
        other = fmean(((q+u)/2-p)**2+variance+v/4 for u, v, c, m in others)
        values.append([base, other, own])
        writer.writerow([label, d, n, q, base, other, own])
        print(label, d, n, *np.round(values[-1], 6))
    print("calls", sum(v[3] for v in data.values()))
    summary(label, values)
    if label in ("Dominica", "locally-calibrated"):
        # Post hoc leverage check. Keep predictions fixed, remove the two
        # largest gains over the alternate-day sample in the transfer.
        keep = [x for d, x in zip(data, values) if d not in (date(2014, 4, 24), CUT)]
        summary(label+"-post-hoc", keep)
    if label == "Dominica":
        for before in (True, False):
            sub = [a for d, a in zip(data, values) if (d < CUT) == before]
            summary("early" if before else "late", sub)


def wearer_check(root, primary, prior):
    """Post hoc check using recorded identities on the original retained dates."""
    _, spec, meta, _, _ = inputs(root)
    if not all(row["focal"] == "True" for _, row in meta.values()):
        raise ValueError("Check focal annotations")
    names = {line: meta[key][1]["whale"] for key, (line, _) in spec.items() if key in meta}
    data = moments(primary)
    wearers = {}
    for day in data:
        name, = {names[line] for line, _ in primary[day]}
        wearers[day] = name
    print("focal rows", len(meta), "dates", len(data), "named wearers", len(set(wearers.values()) - {""}))
    comparisons = []
    for d, (p, v, c, n) in data.items():
        if not wearers[d]:
            print("unnamed date", d, n)
            continue
        others = [k for k in data if k != d and wearers[k] == wearers[d]]
        if not others:
            continue
        k, = others
        u, w, _, _ = data[k]
        same = ((prior-p)/2)**2 + 1.25*v - c
        donor = ((prior+u)/2-p)**2 + v + w/4
        print("wearer", wearers[d], "target", d, n, "donor", k,
              "same other", f"{same:.6f}", f"{donor:.6f}")
        comparisons.append((same, donor))
    print("same other means", np.mean(comparisons, axis=0),
          "same date wins", sum(s < t for s, t in comparisons), "of", len(comparisons))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", type=Path, required=True)
    p.add_argument("--review", action="store_true",
                   help="also compare dates of the same named wearer")
    args = p.parse_args()
    pac, primary, alternate = collections(args.root, 1)
    ordered = list(pac)
    train = moments({d: pac[d] for d in ordered[:12]})
    baseline = fmean(r[0] for r in train.values())
    print("training dates, prior", len(train), baseline)
    if args.review:
        wearer_check(args.root, primary, baseline)
    with args.details.open("x", newline="") as f:
        out = csv.writer(f, delimiter="\t")
        out.writerow("sample date n prior baseline other own".split())
        score("Galapagos", moments({d: pac[d] for d in ordered[12:]}), baseline, out)
        score("Dominica", moments(primary), baseline, out)
        score("locally-calibrated", moments(primary), None, out)
        score("alternate", moments(alternate), baseline, out)


if __name__ == "__main__":
    main()
