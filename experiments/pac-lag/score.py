"""Calendar proximity and archived type matches. Python 3.8+, standard library."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from statistics import mean

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def roster(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected S02 v2")
    links = defaultdict(set)
    rows = []
    counts = Counter()
    with path.open(encoding="utf-8-sig") as src:
        for record in csv.DictReader(src):
            counts["input"] += 1
            r = {k: v.strip() if v.strip() not in ("NA", "#N/A", "NaN") else ""
                 for k, v in record.items()}
            try:
                day = date.fromisoformat(r["date"])
            except ValueError:
                continue
            if day.isoformat() != r["date"] or str(day.year) != r["year"]:
                continue
            counts["resolved"] += 1
            place, rep, clan = r["loc"], r["grpvar"], r["clan_name"]
            if day.year in (1992, 1993) or not place or not rep:
                continue
            campaign = (place, day.year)
            links[campaign].update((day, rep))
            counts["linked"] += 1
            if clan not in "FP PALI PO REG RI SH SI".split() or r["nclicks"] != "5":
                continue
            counts["five"] += 1
            if not r["coda_number"] or not r["coda_type"]:
                continue
            gaps = tuple(Decimal(r["ICI%d" % i] or "NaN") for i in range(1, 5))
            if all(g.is_finite() and g >= Decimal(".015") for g in gaps):
                rows.append(((day, rep, r["coda_number"]), gaps, campaign + (clan,), r["coda_type"]))
    components = []
    for campaign, ids in sorted(links.items()):
        members = {campaign}
        for old in components.copy():
            if ids.intersection(old[1]):
                components.remove(old)
                members.update(old[0])
                ids.update(old[1])
        components.append((members, ids))
    block = {c: min(group) for group, _ in components for c in group}
    multiplicity = Counter(row[0] for row in rows)
    seen = set()
    daily = defaultdict(lambda: defaultdict(list))
    counts["screened"] = len(rows)
    for key, gaps, stratum, kind in rows:
        day = key[0]
        if multiplicity[key] > 1:
            continue
        counts["unique_id"] += 1
        if (day, gaps) in seen:
            continue
        seen.add((day, gaps))
        daily[stratum][day].append(kind)
    counts["dedup"] = len(seen)
    print(dict(counts))
    return daily, block


def panel(daily, block):
    out = defaultdict(list)
    dates, focal = set(), set()
    for key, calls in sorted(daily.items()):
        days = sorted(d for d in calls if len(calls[d]) >= 5)
        anchors = []
        for i, d in enumerate(days):
            near = [j for j, t in enumerate(days) if 1 <= abs((t-d).days) <= 7]
            far = [j for j, t in enumerate(days) if abs((t-d).days) >= 14]
            if near and far:
                anchors.append((i, near, far))
        if anchors:
            dates.update(days)
            focal.update(days[i] for i, _, _ in anchors)
            profiles = [calls[d] for d in days]
            print(*key, "calls/dates/anchors", sum(map(len, profiles)), len(days), len(anchors))
            out[block[key[:2]]].append((key, anchors, profiles))
    print("blocks", len(out), "dates", len(dates), "anchor days", len(focal))
    print("calls", sum(len(p) for strata in out.values() for _, _, ps in strata for p in ps))
    return out


def matrix(profiles, cap):
    hist = [Counter(p[:cap]) for p in profiles]
    return [[sum(n*b[k] for k, n in a.items()) / (sum(a.values())*sum(b.values()))
             for b in hist] for a in hist]


def average(values):
    return sum(values)/len(values)


def estimate(design, cap=None, draws=0):
    tables = sorted((key, b, anchors, matrix(profiles, cap))
                    for b, strata in design.items() for key, anchors, profiles in strata)
    rng = random.Random(4939)
    for iteration in range(draws+1):
        by_block = defaultdict(list)
        for key, b, anchors, table in tables:
            order = list(range(len(table)))
            if iteration:
                rng.shuffle(order)
            def rate(band):
                return average([average([table[order[a[0]]][order[j]] for j in a[band]])
                                for a in anchors])
            by_block[b].append((rate(1), rate(2)))
        yield {b: tuple(map(average, zip(*by_block[b]))) for b in sorted(by_block)}


def run(path):
    design = panel(*roster(path))
    if len(design) < 8:
        return
    draws = estimate(design, draws=5000)
    observed = next(draws)
    delta = [x-y for x, y in observed.values()]
    effect = mean(delta)
    for i, (b, (x, y)) in enumerate(observed.items()):
        print(*b, "near far gap omit", "%.6f %.6f %+.6f %+.6f" %
              (x, y, x-y, mean(delta[:i]+delta[i+1:])))
    print("overall", *map(mean, zip(*observed.values())), effect)
    print("no GAL", mean(x-y for b, (x, y) in observed.items()
                         if all(k[0] != "GAL" for k, _, _ in design[b])))
    print("first five", mean(x-y for x, y in next(estimate(design, 5)).values()))
    rng = random.Random(4939)
    boot = sorted(mean(delta[rng.randrange(len(delta))] for _ in delta)
                  for _ in range(10000))
    print("interval", boot[249], boot[9749])
    tail = sum(average([x-y for x, y in sim.values()]) >= effect-1e-12 for sim in draws)
    print("tail", tail, (tail+1)/5001)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
