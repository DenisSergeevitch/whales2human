"""T-883. Compare duration thresholds after centering and scaling by type."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from hashlib import sha256
from pathlib import Path

import numpy as np


HASH = {"S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}


def read(path, archive):
    if sha256(path.read_bytes()).hexdigest() != HASH[archive]:
        raise ValueError("Unexpected input for " + archive)
    counts, rows = Counter(), []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            counts["total"] += 1
            if r.get("nclicks", r.get("nClicks")) != "5":
                continue
            counts["five"] += 1
            if archive == "S02":
                day = date.fromisoformat(r["date"])
                clan, area, label = r["clan_name"], r["loc"], r["coda_type"]
            else:
                day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
                clan, area, label = r["Clan"], "Dominica", r["CodaType"]
            if "#N/A" in (clan, label, area) or "NOISE" in label:
                continue
            g = [round(float(r[f"ICI{k}"]) * 1e9) for k in range(1, 5)]
            if min(g) > 0:
                rows.append((i, day, area, label, g))
    print(archive, dict(counts), "usable", len(rows))
    return tuple(map(np.array, zip(*rows)))


def predict(data, archive):
    lines, dates, areas, types, gaps = data
    y = np.array([d.year for d in dates])
    duration = np.log(gaps.sum(axis=1)/1e9)
    opening = np.log(gaps[:, :2]/1e9)
    missed = Counter()
    for area, year in sorted(set(zip(areas.tolist(), y.tolist()))):
        if archive == "S02":
            train = (areas != area) & (abs(y-year) > 1)
        else:
            train = y != year
        test = np.flatnonzero((areas == area) & (y == year))
        codes, med, spread, tail, centres, residuals, scaled = [], [], [], [], [], [], []
        for k in sorted(set(types[train])):
            idx = np.flatnonzero(train & (types == k))
            if len(idx) < 20 or len(set(y[idx])) < 3:
                continue
            a, b, c, q = np.quantile(duration[idx], [.25, .5, .75, .9])
            if c <= a:
                continue
            codes.append(k)
            med.append(b)
            spread.append(c-a)
            tail.append(q)
            centres.append(np.median(opening[idx], axis=0))
            residuals.extend(duration[idx]-b)
            scaled.extend((duration[idx]-b)/(c-a))
        if len(codes) < 2:
            missed["library"] += len(test)
            continue
        standard = med + np.array(spread)*np.quantile(scaled, .9)
        plain = np.array(med) + np.quantile(residuals, .9)
        forecasts = np.stack([tail, standard, plain], axis=1)
        distance = np.linalg.norm(opening[test, None] - centres, axis=2)
        for i, estimated in zip(test, distance.argmin(axis=1)):
            if types[i] not in codes:
                missed["type"] += 1
                continue
            known = codes.index(types[i])
            yield (lines[i], dates[i], types[i], codes[estimated], duration[i],
                   forecasts[known], forecasts[estimated])
    print("abstentions", dict(missed))


def annual(rows, slot):
    days, years, counts = defaultdict(list), defaultdict(list), Counter()
    for row in rows:
        d = row[4] - row[slot]
        # Differences within 1e-12 log seconds are numerical equality.
        days[row[1]].append(np.r_[np.maximum(.9*d, -.1*d), d > 1e-12, row[2] == row[3]])
    for day in sorted(days):
        years[day.year].append(np.mean(days[day], axis=0))
        counts[day.year] += len(days[day])
    return years, counts, np.array([np.mean(v, axis=0) for v in years.values()])


def show(rows):
    top, size = Counter(r[2] for r in rows).most_common(1)[0]
    for slot, label in ((5, "known"), (6, "prefix")):
        years, counts, table = annual(rows, slot)
        print(label, "calls dates years", len(rows), sum(map(len, years.values())), len(years))
        print("loss then exceedance (type, scaled, centered) then type agreement")
        print(*(f"{v:.9f}" for v in table.mean(axis=0)))
        gain = table[:, 1] - table[:, 0]
        draws = np.random.default_rng(3802).choice(gain, size=(9999, len(gain)))
        lo, hi = np.quantile(draws.mean(axis=1), [.025, .975])
        print(f"gain {gain.mean():+.9f} [{lo:+.9f}, {hi:+.9f}] relative {gain.mean()/table[:,1].mean():+.6f}",
              "wins", sum(gain > 0))
        subset = annual([r for r in rows if r[2] != top], slot)[2]
        print("omit", top, size, f"gain {(subset[:,1]-subset[:,0]).mean():+.9f}")
        print("year calls dates gain omit-year")
        for year, d in zip(years, gain):
            print(year, counts[year], len(years[year]), f"{d:+.9f} {(gain.sum()-d)/(len(gain)-1):+.9f}")
        losses = [(r[0], r[2], r[3]) for r in rows if
                  abs(r[4]-r[slot][0]) * (.9 if r[4] > r[slot][0] else .1)
                  > abs(r[4]-r[slot][1]) * (.9 if r[4] > r[slot][1] else .1) + 1e-12]
        print("losses", len(losses), "example CSV line, type, prefix", *min(losses))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacific", type=Path)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("--details", type=Path)
    args = parser.parse_args()
    details = []
    for archive, path in (("S02", args.pacific), ("S01", args.dominica)):
        rows = sorted(predict(read(path, archive), archive))
        show(rows)
        details.extend((archive, i, kind, estimate, d, *known, *early)
                       for i, _, kind, estimate, d, known, early in rows)
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow("source row type prefix logD k90 kScaled kPlain p90 pScaled pPlain".split())
            writer.writerows(details)
