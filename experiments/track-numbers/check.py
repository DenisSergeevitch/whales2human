"""Do local track numbers remain compatible after recalibration? See plan.md."""
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from math import asin, cos, log, radians, sin, tan
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from contrast import fit, classify


def check_inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release of {name}")


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def key(r):
    return r["recording"].removesuffix(".flac"), int(r["whale"])


def unique(names):
    result = {}
    for name in names:
        for r in read(name):
            k = key(r)
            if k in result:
                raise ValueError(f"Duplicate {k} in {name}")
            result[k] = r
    return result


def minute_data(first):
    depths, days = {}, {}
    names = ["adeon/corrected/season-minutes.csv", first, "adeon/corrected/vertical-minutes.csv"]
    for name in names:
        for r in read(name):
            k, m = key(r), int(r["minute"])
            group = depths.setdefault(k, {})
            if m in group or days.setdefault(k, r["station_day"]) != r["station_day"]:
                raise ValueError(f"Repeated or inconsistent {k} {m}")
            group[m] = int(10 * Decimal(r["depth"]))
    return depths, days


def frame(vertical):
    up = np.array(vertical) / np.linalg.norm(vertical)
    x = np.cross(up, [1, 0, 0])
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(up, x), up])


def epoch(filename):
    date = filename.split(".")[1][:8]
    if date <= "20190930":
        return "to 25 September 2019"
    if date <= "20191027":
        return "3 to 23 October 2019"
    if date <= "20191104":
        return "from 28 October 2019"
    return "from 5 November 2019"


def wrap(x):
    return (x + 180) % 360 - 180


def arc(bearing, source, target, elev):
    """Arc centre and half-width of all old rays mapped to new azimuth."""
    h = cos(radians(bearing))*source[0] + sin(radians(bearing))*source[1]
    v = tan(radians(elev))*source[2]
    a, b = np.array([h-v, h+v]) @ target[:2].T
    if min(np.linalg.norm(a), np.linalg.norm(b)) < 1e-12:
        return 0., 180.
    start, end = np.degrees(np.arctan2([a[1], b[1]], [a[0], b[0]]))
    half = wrap(end - start)/2
    if abs(half) > 90-1e-10:
        return 0., 180.
    return wrap(start + half), abs(half)


def groups(table):
    out = defaultdict(list)
    for k in sorted(table):
        if k[0].startswith("AMAR384."):
            out[k[0]].append(k)
    return out


def graph(old, new, before, after, frames, width, elevation, rotation):
    """Make edges with bearings only. Check common minutes *after* testing uniqueness."""
    older, newer = groups(old), groups(new)
    by_new, by_old, cost = defaultdict(list), Counter(), {}
    for file, original in older.items():
        for k in original:
            centre, half = arc(float(old[k]["bearing"]), frames["season"], frames[epoch(file)], elevation)
            for j in newer[file]:
                d = max(0., abs(wrap(float(new[j]["bearing"]) + rotation - centre)) - half)
                cost[k, j] = d
                if d <= width:
                    by_new[j].append(k)
                    by_old[k] += 1
    links = {}
    for j, choices in by_new.items():
        k = choices[0]
        if len(choices) == by_old[k] == 1 and len(set(before.get(k, {})).intersection(after.get(j, {}))) >= 2:
            links[j] = k
    return links, cost


def diagnostic(pool, links, cost, pace):
    changed = {j for j in pool if j in links and links[j] != j and links[j] in pace}
    conflict = {j for j in changed if cost[j, j] > 45}
    swaps = {j for j in conflict if links[j] in conflict and links[links[j]] == j}
    dates = {j[0].split(".")[1][:8] for j in conflict}
    no_link = sum(j not in links for j in pool)
    print(f"  no partner {no_link}, partner without pace {sum(links[j] not in pace for j in pool if j in links)}, "
          f"different with pace {len(changed)}, over 45 deg {len(conflict)} in "
          f"{len({j[0] for j in conflict})} files on {len(dates)} dates, reciprocal rows {len(swaps)}")
    return conflict


def details(pool, conflict, links, cost, old, new):
    by_day = Counter(j[0].split(".")[1][:8] for j in conflict)
    totals = Counter(j[0].split(".")[1][:8] for j in pool)
    print("By UTC day (conflicts/eligible)")
    print(" ".join(f"{d}:{by_day[d]}/{n}" for d, n in sorted(totals.items())))
    left = [len(conflict)-by_day[d] for d in totals]
    print("Omit one date, conflicts left:", min(left), "to", max(left))
    old_diff, new_diff = [], []
    for j in sorted(conflict):
        p, q, u = old[j]["pace"], old[links[j]]["pace"], new[j]["pace"]
        if p and q and u:
            old_diff.append(abs(Decimal(p)-Decimal(u)))
            new_diff.append(abs(Decimal(q)-Decimal(u)))
    if old_diff:
        wins = Counter((x > y) - (x < y) for x, y in zip(old_diff, new_diff))
        print("Standardized pace differences, same-number/partner median", median(old_diff), median(new_diff),
              "partner wins/ties/losses", wins[1], wins[0], wins[-1])
    print("Examples (up to 5): file, new number, old partner, new bearing, old same and partner bearings, respective costs")
    for j in sorted(conflict)[:5]:
        k = links[j]
        print(*j, k[1], new[j]["bearing"], old[j]["bearing"], old[k]["bearing"],
              f"{cost[j, j]:.2f}", f"{cost[k, j]:.2f}")


def projection_limit(conflict, old, new, frames):
    """Post hoc. How diffuse must a circular mean be for a frame rotation alone to suffice?"""
    bounds = []
    for j in conflict:
        turn = frames[epoch(j[0])] @ frames["season"].T
        delta = np.arccos(np.clip((np.trace(turn)-1)/2, -1, 1))
        if delta >= radians(30):
            bounds.append(1.)
            continue
        rho = asin(sin(delta) / cos(radians(60)))
        # Bearings printed to hundredths. Use the smallest compatible difference.
        diff = abs(wrap(float(old[j]["bearing"]) - float(new[j]["bearing"]))) - 0.01
        bounds.append(min(1., sin(rho/2) / sin(radians(diff)/2)) if diff > 0 else 1.)
    if bounds:
        print(f"Post hoc: upper bounds for smaller resultant, {min(bounds):.4f} to {max(bounds):.4f}")


def export(pool, links, cost, pace):
    """Diagnostics for local re-use. No number is a verified animal ID."""
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["recording", "new_number", "old_candidate", "same_cost_deg", "other_cost_deg", "flag"])
    for j in sorted(pool):
        k = links.get(j)
        flag = k in pace and k != j and cost[j, j] > 45
        writer.writerow([*j, k[1] if k else "", f"{cost[j, j]:.4f}", f"{cost[k, j]:.4f}" if k else "", int(flag)])


def inputs():
    raw = unique(["adeon/pace-ranged-2017-2018.csv", "adeon/pace-ranged-2018-2020.csv"])
    pace = {k: float(r["pace"]) for k, r in raw.items()}
    before, old_days = minute_data("adeon/corrected/first-minutes.csv")
    after, days = minute_data("lander-moved/tables/first-minutes.csv")
    original = sorted(k for k in pace if len(before.get(k, {})) >= 2)
    literal = sorted(k for k in pace if len(after.get(k, {})) >= 2)
    other = {(r["recorder"][-3:], r["day"]) for r in read("whale-minutes/days.csv")
             if r["recorder"].startswith("BLE") and r["kind"] == "other"}
    cleaned = [k for k in literal if (k[0].split(".")[0][-3:], days[k][3:]) not in other]
    return pace, before, old_days, after, days, original, literal, cleaned


def literal_rows():
    """Filtered same-number join. Returns uncentered design, response and all original pace options."""
    check_inputs()
    pace, _, _, after, days, _, _, cleaned = inputs()
    rows = []
    for k in cleaned:
        label, band, km = classify(after[k])
        rows.append(dict(recording=k[0], whale=k[1], day=days[k], depth=1000*km,
                         band=band, label=label, pace=pace[k], log_pace=log(pace[k])))
    bands = sorted({r["band"] for r in rows})
    X = np.array([[r["band"] == b for b in bands] + [r["depth"]/1000, r["label"] == "level", r["label"] == "up"]
                  for r in rows], dtype=float)
    return rows, pace, X, np.array([r["log_pace"] for r in rows])


def main():
    check_inputs()
    old = unique(["moves-together/range-fix/development-whales.csv"])
    new = unique(["lander-moved/tables/development-whales.csv"])
    pace, before, old_days, after, days, original, literal, cleaned = inputs()
    def target(k):
        return k[0].startswith("AMAR384.")

    pool = {k for k in literal if target(k)}
    if (pool - old.keys()) or (pool - new.keys()) or any(target(k) and k not in old for k in original):
        raise ValueError("Missing bearing for an AMAR384 key")
    frames = {k: frame(v) for k, v in json.loads((ROOT/"lander-moved/verticals.json").read_text()).items()}
    if sys.argv[1:] == ["--links"]:
        links, cost = graph(old, new, before, after, frames, 10, 60, 0)
        return export(pool, links, cost, pace)
    classes, estimate = fit("Original", original, before, old_days, pace)
    if len(original) != 1622 or classes != [625, 169, 828] or round(estimate, 4) != .0022:
        raise ValueError("Cannot reproduce T-2991")
    for site in ("sav", "wil"):
        a, b = [{k for k in data if data[k]["station"] == site} for data in (old, new)]
        print(site, "common", len(a & b), "old-only", len(a-b), "new-only", len(b-a),
              "changed bearing", sum(old[k]["bearing"] != new[k]["bearing"] for k in a & b))
    print("AMAR384 literal keys", len(pool))
    for settings in ((10, 60, 0), (5, 60, 0), (15, 60, 0), (10, 75, 0), (10, 60, 90)):
        print("Edge, elevation and rotation in degrees", *settings)
        links, cost = graph(old, new, before, after, frames, *settings)
        conflict = diagnostic(pool, links, cost, pace)
        if settings == (10, 60, 0):
            chosen = links
            details(pool, conflict, links, cost, old, new)
            projection_limit(conflict, old, new, frames)
    fixed = [k for k in cleaned if not target(k) or chosen.get(k) in pace]
    matched = {k: pace[chosen[k]] if target(k) else pace[k] for k in fixed}
    fit("Recalibrated by number", literal, after, days, pace)
    fit("Exclude other days", cleaned, after, days, pace)
    fit("Exclude AMAR384 too", [k for k in cleaned if not target(k)], after, days, pace)
    print("Changed joins on fixed rows", sum(target(k) and k != chosen[k] for k in fixed))
    for name, values in [("Same number", pace), ("Bearing partner", matched)]:
        fit(name, fixed, after, days, values)
        fit(name + ", only AMAR384", [k for k in fixed if target(k)], after, days, values, False)


if __name__ == "__main__":
    main()
