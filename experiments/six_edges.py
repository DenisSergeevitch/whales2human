"""T-859. Compare the two edges of six clicks with earlier fives."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path
from statistics import fmean

DOM = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"


def read(path, area, clean, alternate=False):
    dom = area == "DOM"
    if hashlib.sha256(path.read_bytes()).hexdigest() != (DOM if dom else MED):
        raise ValueError("Use pinned S01 and S782M")
    groups = defaultdict(lambda: defaultdict(list))
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if dom:
                if not 1 <= int(row["codaNUM2018"]) <= 4930:
                    continue
                d = datetime.strptime(row["Date"], "%d/%m/%Y").date()
                key, n = row["Unit"], int(row["nClicks"])
            else:
                if row["loc"] != area:
                    continue
                d = date(*(int(row[k]) for k in ("year", "month", "day")))
                key, n = area, int(row["nclicks"])
            if alternate:
                if dom:
                    key = area
                else:
                    key = row["socunit"]
                    if not key or key in {"KeriUNK", "PylosUNK", "Zakpylos", "PylosVeneti"}:
                        continue
            if n not in (5, 6):
                counts["other"] += 1
                continue
            if clean and row["codacontam"] != "clean":
                counts["excluded"] += 1
                continue
            gaps = tuple(float(row[f"ICI{i}"] or 0) for i in range(1, n))
            if not all(x > 0 for x in gaps):
                counts["invalid"] += 1
                continue
            groups[key, d][n].append((line, gaps))
            counts[n] += 1
    print(area, "clean" if clean else "all", counts)
    return groups


def edge(g, refs, raw=False, reverse=False):
    def shape(x):
        return x if raw else tuple(v/sum(x) for v in x)

    def nearest(x):
        u = shape(x)
        return min((sum(abs(a-b) for a, b in zip(u, shape(h[::-1] if reverse else h))),
                    line) for line, h in refs)

    left, right = nearest(g[:4]), nearest(g[1:])
    diff = right[0]-left[0]
    return (0.5 if abs(diff) <= 1e-12 else float(diff > 0)), left, right


def summary(records, details):
    days = defaultdict(list)
    for _, d, _, scores in records:
        days[d].append(scores)
    if not days:
        return None
    rows = {d: list(map(fmean, zip(*values))) for d, values in days.items()}
    if details:
        for d, values in sorted(rows.items()):
            print(d, len(days[d]), *(round(x, 6) for x in values))
    return list(map(fmean, zip(*rows.values())))


def run(groups, quiet=False):
    prior, records = {}, []
    skipped = 0
    for (key, day), calls in sorted(groups.items()):
        for line, g in calls[6]:
            if key not in prior:
                skipped += 1
                continue
            date0, bank = prior[key]
            win, first, last = edge(g, bank)
            scores = win, edge(g, bank, reverse=True)[0], edge(g, bank, raw=True)[0]
            records.append((line, day, date0, scores))
            if not quiet and "--details" in sys.argv:
                print("case", line, day, date0, *scores, *first, *last)
        if calls[5]:
            prior[key] = day, calls[5]
    if quiet:
        return records
    print("issued, abstained, dates, first/tie/last", len(records), skipped,
          len({d for _, d, _, _ in records}), Counter(r[3][0] for r in records))
    print("date mean: shape, reversed, raw", summary(records, True))
    for year in sorted({d.year for r in records for d in r[1:3]}):
        keep = [r for r in records if year not in (r[1].year, r[2].year)]
        print("omit", year, len(keep), summary(keep, False))
    return records


def common(primary, path, area):
    print("post hoc grouping check")
    alternate = run(read(path, area, False, True), True)
    ids = {r[0] for r in primary} & {r[0] for r in alternate}
    for name, rows in [("primary", primary), ("alternate", alternate)]:
        sub = [r for r in rows if r[0] in ids]
        print("common", name, len(ids), len({r[1] for r in sub}), summary(sub, False))


if __name__ == "__main__":
    primary = run(read(Path(sys.argv[1]), "DOM", False))
    common(primary, Path(sys.argv[1]), "DOM")
    for area in ("HEL", "BAL"):
        for clean in (False, True):
            primary = run(read(Path(sys.argv[2]), area, clean))
            if not clean and area == "HEL":
                common(primary, Path(sys.argv[2]), area)
