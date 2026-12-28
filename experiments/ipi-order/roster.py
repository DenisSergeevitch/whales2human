"""Reconstruct the P1 roster and check donor support without scoring local changes."""
from collections import Counter, defaultdict, namedtuple
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
import math
from pathlib import Path
import sys

Row = namedtuple("Row", "line time n ipi")
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path, digest):
    path = Path(path)
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)


def number(value):
    try:
        return float(value)
    except ValueError:
        return math.nan


def candidates(s19a_path, s01_path):
    dates = {}
    for r in read(s01_path, S01):
        parts = r["Date"].replace("-", "/").split("/")
        if len(parts[0]) != 4:
            parts.reverse()
        try:
            dates[r["codaNUM2018"]] = date(*map(int, parts)).isoformat()
        except (ValueError, TypeError):
            continue
    votes = defaultdict(Counter)
    pending = []
    for line, r in enumerate(read(s19a_path, S19A), 2):
        tag = r["Tag"].strip()
        if not tag or not r["guy_coda_type"].strip() or r["Focal"] not in ("1", "1.0"):
            continue
        t = number(r["TsTo"])
        n = int(r["nClicks"])
        if not math.isfinite(t) or n < 3:
            continue
        gaps = tuple(number(r.get(f"ICI{i}", "")) for i in range(1, n))
        if not all(math.isfinite(x) and x > 0 for x in gaps):
            continue
        pulses = [v for i in range(1, min(n, 40)+1) if 2 <= (v := number(r[f"IPI{i}"])) <= 9]
        if pulses:
            day = dates.get(r["codaNUM2018"])
            if day:
                votes[tag][day] += 1
            pending.append((day, tag, Row(line, t, n, sum(pulses)/len(pulses)), gaps))
    for day, tag, row, gaps in pending:
        if day or votes[tag]:
            yield day or votes[tag].most_common(1)[0][0], tag, row, gaps


def build(s19a_path, s01_path):
    pool = list(candidates(s19a_path, s01_path))
    groups = defaultdict(list)
    for day, tag, row, gaps in pool:
        groups[day, row.n].append((tag, row, gaps))
    remove = set()
    for block in groups.values():
        for (u, a, x), (v, b, y) in combinations(block, 2):
            if u != v and all(abs(i-j) <= .002 for i, j in zip(x, y)):
                remove.update((a.line, b.line))
    kept = defaultdict(list)
    for day, tag, row, gaps in pool:
        if row.line not in remove:
            kept[day, tag].append((row, row.time + sum(gaps)))
    roster = {}
    for key, records in sorted(kept.items()):
        records.sort(key=lambda pair: pair[0].time)
        rows = [r for r, _ in records]
        edges = [(i, i+1) for i, (_, end) in enumerate(records[:-1])
                 if 0 < rows[i+1].time - end <= 60]
        if len(edges) >= 10 and all(len({rows[e[j]].ipi for e in edges}) > 1 for j in (0, 1)):
            roster[key] = rows, edges
    return roster


def support(rows, edges):
    cells = [(math.floor(r.time/60), r.n) for r in rows]
    sizes = Counter(cells)
    same = movable = 0
    for i, j in edges:
        a, b = cells[i], cells[j]
        if a[0] == b[0]:
            same += 1
            pairs = math.comb(sizes[a], 2) if a == b else sizes[a]*sizes[b]
            movable += pairs >= 2
    return same, movable


def main(roster):
    from scipy.stats import spearmanr
    ranks = defaultdict(list)
    counts = Counter()
    days = set()
    print("date tag rows edges same_minute movable raw_spearman")
    for (day, tag), (rows, edges) in roster.items():
        same, movable = support(rows, edges)
        rho = spearmanr(*[[rows[e[j]].ipi for e in edges] for j in (0, 1)])[0]
        print(day, tag, len(rows), len(edges), same, movable, f"{rho:.8f}")
        ranks[day].append(rho)
        counts.update(rows=len(rows), edges=len(edges), same=same, movable=movable)
        if movable:
            days.add(day)
    print("P1 rows edges tag_dates dates", counts["rows"], counts["edges"], len(roster), len(ranks))
    if (counts["edges"], len(roster), len(ranks)) != (1180, 19, 13):
        raise SystemExit("P1 mismatch")
    print("same_minute movable dates", counts["same"], counts["movable"], len(days))
    print("support", "PASS" if counts["movable"] >= 100 and len(days) >= 5 else "STOP")
    print("date mean_raw_spearman")
    for day, values in ranks.items():
        print(day, f"{sum(values)/len(values):.8f}")


if __name__ == "__main__":
    main(build(*sys.argv[1:]))
