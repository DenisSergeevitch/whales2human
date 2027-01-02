"""Recount every run in results.json from the source file, by plan.md. Shares no code with score.py."""
import csv
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
import math
from pathlib import Path
import random
from statistics import median
import sys

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
FIRST_SEED = {"B": 61000, "C": 62000, "D": 63000, "F": 64000, "G": 61000, "H": 61000}  # G and H added after scoring
EMPTY = ("", "NA", "#N/A", "NaN")


def avg(values):
    values = list(values)
    return math.fsum(values) / len(values)


def read(path):
    with open(path, "rb") as f:
        if sha256(f.read()).hexdigest() != SHA:
            sys.exit("S02 checksum mismatch")
    codas, seen = [], set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        table = csv.reader(f)
        col = {name: i for i, name in enumerate(next(table))}
        for row in table:
            day, loc, clan, form = (row[col[c]].strip() for c in ("date", "loc", "clan_name", "coda_type"))
            try:
                year = datetime.strptime(day, "%Y-%m-%d").year
            except ValueError:
                continue
            clicks = int(row[col["nclicks"]])
            if str(year) != row[col["year"]].strip() or clan not in ("FP", "PALI", "PO", "REG", "RI", "SH", "SI"):
                continue
            if loc in EMPTY or form in EMPTY or clicks < 3 or clicks > 10:
                continue
            text = row[col["ICI1"]:col["ICI1"] + clicks - 1]
            try:
                gaps = [float(t) for t in text]
            except ValueError:
                continue
            if not all(0 < g < math.inf for g in gaps):
                continue
            key = (day, loc, clan, form, tuple(gaps))
            if key not in seen:
                seen.add(key)
                exact = [Decimal(t) for t in text]
                codas.append({"day": day, "loc": loc, "clan": clan, "form": form, "gaps": gaps,
                              "parity": int(10000 * exact[0] // sum(exact)) & 1})
    return codas


def nearest(shape, centres):
    best, label = None, None
    for k, centre in enumerate(centres):
        d = round(math.fsum((a - b) * (a - b) for a, b in zip(shape, centre)), 12)
        if best is None or d < best:
            best, label = d, k
    return label


def labelled(codas, arm, seed):
    if arm == "A":
        return [(c, c["form"], c["gaps"]) for c in codas]
    if arm == "E":
        return [(c, c["parity"], c["gaps"]) for c in codas]
    rng, out = random.Random(seed), []
    for clicks in range(3, 11):
        group = [c for c in codas if len(c["gaps"]) == clicks - 1]
        forms = [c["form"] for c in group]
        gaps = [c["gaps"][:] for c in group]
        if arm == "F":
            rng.shuffle(forms)
            out += zip(group, forms, gaps)
            continue
        if arm == "C":
            for g in gaps:
                rng.shuffle(g)
        if arm == "D":
            for k in range(clicks - 1):
                column = [g[k] for g in gaps]
                rng.shuffle(column)
                for g, v in zip(gaps, column):
                    g[k] = v
        if arm == "G":
            shapes = gaps
        elif arm == "H":
            shapes = [[math.log(v) for v in g] for g in gaps]
        else:
            shapes = [[v / sum(g) for v in g] for g in gaps]
        picked = rng.sample(range(len(group)), len(set(forms)))
        centres = [shapes[i] for i in picked]
        out += [(c, nearest(s, centres), g) for c, s, g in zip(group, shapes, gaps)]
    return out


def slope(gaps):
    centre = (len(gaps) - 1) / 2
    return math.fsum((i - centre) * math.log(g) for i, g in enumerate(gaps)) / math.fsum((i - centre) ** 2 for i in range(len(gaps)))


def donor_table(context_values):
    """clan -> year -> date means, from (day, loc, clan) -> value."""
    by_day = defaultdict(list)
    for (day, _, clan), v in context_values.items():
        by_day[clan, day].append(v)
    table = defaultdict(lambda: defaultdict(list))
    for (clan, day), v in by_day.items():
        table[clan][day[:4]].append(avg(v))
    return table


def forecast(table, clan, year):
    clan_means, years = [], set()
    for other, by_year in table.items():
        kept = {y: v for y, v in by_year.items() if y != year}
        if other != clan and kept:
            clan_means.append(avg(v for vs in kept.values() for v in vs))
            years |= set(kept)
    return (avg(clan_means) if clan_means else None), len(clan_means), len(years)


def date_means(scored):
    by_day = defaultdict(list)
    for day, _, losses in scored:
        by_day[day].append(losses)
    return {day: [avg(column) for column in zip(*v)] for day, v in by_day.items()}


def gains(means):
    means = list(means)
    exact, count, zero = (avg(m[i] for m in means) for i in range(3))
    return count - exact, zero - exact


def recount(codas, arm, seed):
    distinct = {(c["day"], c["loc"], c["clan"], label, tuple(g)) for c, label, g in labelled(codas, arm, seed)}
    slopes = defaultdict(list)
    for day, loc, clan, label, g in distinct:
        slopes[(day, loc, clan), (label, len(g))].append(slope(g))
    cells = {k: median(v) for k, v in slopes.items()}
    exact_values, count_values = defaultdict(dict), defaultdict(lambda: defaultdict(list))
    for (context, form), v in cells.items():
        exact_values[form][context] = v
        count_values[form[1]][context].append(v)
    exact_donors = {k: donor_table(v) for k, v in exact_values.items()}
    count_donors = {n: donor_table({c: median(v) for c, v in contexts.items()}) for n, contexts in count_values.items()}
    scored = []
    for ((day, _, clan), form), y in cells.items():
        p, clans, years = forecast(exact_donors[form], clan, day[:4])
        if clans >= 3 and years >= 2:
            q = forecast(count_donors[form[1]], clan, day[:4])[0]
            scored.append((day, clan, (abs(y - p), abs(y - q), abs(y))))
    days = date_means(scored)
    mae = [avg(m[i] for m in days.values()) for i in range(3)]
    years = sorted({d[:4] for d in days})
    per_year = {y: [m for d, m in days.items() if d[:4] == y] for y in years}
    sums = {y: (len(v), sum(m[1] - m[0] for m in v), sum(m[2] - m[0] for m in v)) for y, v in per_year.items()}
    rng, draws = random.Random(52052), []
    for _ in range(10000):
        picked = [sums[rng.choice(years)] for _ in years]
        size = sum(p[0] for p in picked)
        draws.append([sum(p[j] for p in picked) / size for j in (1, 2)])
    ci = [[sorted(d[j] for d in draws)[i] for i in (249, 9749)] for j in (0, 1)]
    clans = {c for _, c, _ in scored}
    left_out = [gains(m for d, m in days.items() if d != x) for x in days]
    left_out += [gains(m for d, m in days.items() if d[:4] != y) for y in years]
    left_out += [gains(date_means([s for s in scored if s[1] != c]).values()) for c in clans]
    conditions = [
        ("support", len(scored) >= 50 and len(days) >= 10 and len(years) >= 5 and len(clans) >= 4),
        ("5% vs count", mae[1] - mae[0] >= 0.05 * mae[1]),
        ("5% vs zero", mae[2] - mae[0] >= 0.05 * mae[2]),
        ("interval vs count", ci[0][0] > 0),
        ("interval vs zero", ci[1][0] > 0),
        ("omissions", min(g for pair in left_out for g in pair) > 0),
    ]
    failed = [name for name, ok in conditions if not ok]
    return {
        "arm": arm, "seed": seed, "codas": len(distinct), "cells": len(cells), "scored_cells": len(scored),
        "dates": len(days), "years": len(years), "clans": len(clans), "mae": mae,
        "reduction_pct": [100 * (b - mae[0]) / b for b in mae[1:]], "ci": ci,
        "wins": [sum(l[0] < l[i] for _, _, l in scored) for i in (1, 2)],
        "pass": not failed, "first_failed": failed[0] if failed else None,
    }


def same(a, b, tolerance):
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y, tolerance) for x, y in zip(a, b))
    return abs(a - b) <= tolerance if isinstance(a, float) else a == b


def main():
    codas = read(sys.argv[1])
    published = json.loads((Path(__file__).resolve().parent / "results.json").read_text(encoding="utf-8"))
    wanted = [("A", None), ("E", None)] + [(arm, s + t) for arm, s in FIRST_SEED.items() for t in range(20)]
    if sorted(map(str, wanted)) != sorted(str((x["arm"], x["seed"])) for x in published):
        sys.exit("CHECK FAILED: runs in results.json differ from the plan")
    bad = 0
    for x in published:
        mine = recount(codas, x["arm"], x["seed"])
        wrong = [k for k in mine if not same(mine[k], x[k], 0.00501 if k == "reduction_pct" else 0.000000501)]
        bad += bool(wrong)
        if wrong:
            print(x["arm"], x["seed"], {k: (mine[k], x[k]) for k in wrong})
    for arm in "ABCDEFGH":
        xs = [x for x in published if x["arm"] == arm]
        print(arm, f"{sum(x['pass'] for x in xs)}/{len(xs)} pass")
    for arm in "CD":
        kept = [[len(g) for c, _, g in labelled(codas, arm, FIRST_SEED[arm] + t) if g == c["gaps"]] for t in range(20)]
        print(f"{arm} codas with unchanged gaps: {len(kept[0])} of {len(codas)} in the first run, {kept[0].count(2)} with three clicks; "
              f"{min(map(len, kept))} to {max(map(len, kept))} over 20 runs")
    print(f"CHECK {'FAILED' if bad else 'PASS'}: {len(published) - bad} of {len(published)} runs recounted the same")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
