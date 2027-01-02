"""Independent eligibility and location audit for the first-archive plan."""
import csv
from collections import Counter, defaultdict
from datetime import date
import hashlib
import math
from pathlib import Path
import sys

MISSING = {"", "NA", "#N/A"}
PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def candidates(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S02 v2")
    with path.open(encoding="utf-8-sig", newline="") as src:
        for r in csv.DictReader(src):
            if len(r["date"]) == 4:
                continue
            d = date.fromisoformat(r["date"])
            n, label = int(r["nclicks"]), r["coda_type"]
            if not 3 <= n <= 10 or label in MISSING or "NOISE" in label:
                continue
            try:
                gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, n))
            except ValueError:
                continue
            if not all(math.isfinite(x) and x > 0 for x in gaps):
                continue
            if date(1992, 6, 1) <= d <= date(1993, 4, 30):
                ms = [float(x)*1000 for k, x in r.items()
                      if k.startswith("ICI") and x not in ("", "NA") and float(x) > 0]
                if all(abs(t - round(t/5)*5) < .051 for t in ms):
                    continue
            yield (d, n, gaps), (r["clan_name"], label, r["loc"])


def events(rows):
    by_year = defaultdict(list)
    debut = {}
    sites = defaultdict(set)
    for d, n, label, loc in sorted(rows):
        by_year[d.year].append((d, n, label, loc))
        if debut.setdefault((n, label), d) == d:
            sites[n, label].add(loc)
    blocks = []
    for year in sorted(by_year):
        chunk = by_year[year]
        if not blocks or (chunk[0][0] - blocks[-1][-1][0]).days > 7:
            blocks.append([])
        blocks[-1].extend(chunk)
    for (n, label), day in sorted(debut.items()):
        i = next(i for i, block in enumerate(blocks) if block[-1][0] >= day)
        if i < 2:
            yield day.year, "early"
            continue
        train = {y for b in blocks[:i-1] for _, size, y, _ in b if size == n}
        familiar = sum(size == n and y in train for _, size, y, _ in blocks[i-1])
        if not train:
            yield day.year, "no_train"
        elif familiar < 10:
            yield day.year, "low_cal"
        else:
            previous = {loc for b in blocks[:i] for _, _, _, loc in b}
            yield day.year, "new" if previous.isdisjoint(sites[n, label]) else "known"


def report(panel):
    clans = defaultdict(list)
    for (d, n, _), (clan, label, loc) in panel.items():
        clans[clan].append((d, n, label, loc))
    columns = "early no_train low_cal known new".split()
    print("clan rows", *columns)
    eligible = Counter()
    total = Counter()
    for clan, rows in sorted(clans.items()):
        counts = Counter()
        for year, status in events(rows):
            counts[status] += 1
            if status in ("known", "new"):
                eligible[year, clan, status] += 1
        print(repr(clan), len(rows), *(counts[k] for k in columns))
        total.update(counts)
    print("total", len(panel), *(total[k] for k in columns))
    print("year clan known new")
    for year, clan in sorted({(y, c) for y, c, _ in eligible}):
        print(year, repr(clan), eligible[year, clan, "known"], eligible[year, clan, "new"])
    size = sum(eligible.values())
    years = len({y for y, _, _ in eligible})
    groups = len({c for _, c, _ in eligible})
    print("eligible years clans", size, years, groups,
          "PASS" if size >= 20 and years >= 5 and groups >= 3 else "STOP")


def main(path):
    all_keys, valid_first = {}, {}
    for key, entry in candidates(path):
        all_keys.setdefault(key, entry)
        if entry[0] not in MISSING:
            valid_first.setdefault(key, entry)
    primary = {k: v for k, v in all_keys.items() if v[0] not in MISSING}
    print("collapsed rows", len(all_keys), "missing clan", len(all_keys)-len(primary))
    print("missing location among retained", sum(v[2] in MISSING for v in primary.values()))
    print("primary, mutually exclusive exclusions")
    report(primary)
    print("Extra keys if excluding missing clans first", len(valid_first)-len(primary))
    if primary != valid_first:
        report(valid_first)
    print("Diagnostic only, missing clan strings treated as groups")
    report(all_keys)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
