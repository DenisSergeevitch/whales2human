"""Rebuild from the table in forward time, without importing the search or its reader."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import gzip
import math

ROOT = Path(__file__).resolve().parents[1] / "who-clicks"


def read(table, digest):
    path = ROOT / (table + ".csv.gz")
    assert sha256(path.read_bytes()).hexdigest() == digest
    with gzip.open(path, "rt") as stream:
        return list(csv.DictReader(stream))


def tracks():
    rows = read("voices", "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1")
    delays = read("delays", "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5")
    batches = defaultdict(list)
    entries = {}
    for n, (x, d) in enumerate(zip(rows, delays, strict=True), 2):
        site, time = x["site"], int(x["time"])
        assert (site, time, float(x["way"])) == (d["site"], int(d["time"]), float(d["way"]))
        if float(x["share"]) >= .3:
            continue
        vals = {}
        for key in ("", "A", "B", "C"):
            v = float(x["voice"+key] or "nan")
            if v > 5.75 and float(x["quality"+key] or "nan") >= 2:
                vals[key] = round(1000*v)
        for key in ("gap", "level", "way"):
            vals[key] = round(1000*float(x[key]))
        vals["sensor"] = {c: round(100*float(d[c])) for c in "A1 A2 A3 C B1 B2 B3".split()
                          if d[c] and math.isfinite(float(d[c]))}
        entries[n] = vals
        batches[time, site].append(n)
    return batches, entries


def rebuild():
    batches, x = tracks()
    choices = defaultdict(list)

    def turn(i, j):
        v = abs(x[i]["way"]-x[j]["way"])
        return min(v, 360000-v)

    def independent(i, j):
        a, b = x[i]["sensor"], x[j]["sensor"]
        diffs = [a[s]-b[s] for s in a.keys() & b.keys()]
        return len(diffs) >= 4 and not any(max(t)-min(t) <= 150 for t in combinations(diffs, 3))

    for (t, site), batch in batches.items():
        for refs in permutations(batch, 3):
            i, j, k = refs
            degrees = [turn(a, b) for a, b in combinations(refs, 2)]
            if min(degrees) < 5000:
                continue
            for suf in (site, ""):
                if not all(suf in x[r] for r in refs):
                    continue
                if any(abs(x[r][suf] - x[j][suf]) < 100 for r in (i, k)):
                    continue
                if suf:
                    probes = [(i, key, 0) for key in ("C", "B" if site == "A" else "A")
                              if key in x[i]]
                else:
                    probes = []
                    for dt in range(60, 181, 60):
                        new = batches.get((t+dt, site), [])
                        close = [r for r in new if turn(i, r) <= 2000]
                        if len(close) != 1 or "" not in x[close[0]]:
                            continue
                        q = close[0]
                        if all(r == i or turn(q, r) > 2000 for r in batch):
                            probes.append((q, "", dt))
                for q, ch, lag in probes:
                    night = datetime.fromtimestamp((t+14400)//86400*86400-86400, timezone.utc)
                    record = [q, ch or "pooled", i, j, k, night.date(), lag,
                              int(abs(x[i][suf]-x[k][suf]) < 100), int(min(degrees) >= 20000),
                              int(all(independent(a, b) for a, b in combinations(refs, 2)))]
                    record += [abs(x[q][ch]-x[r][suf]) for r in refs]
                    if not ch:
                        record += [abs(x[q][m]-x[r][m]) for m in ("gap", "level") for r in refs]
                    rank = (lag, turn(i, j), turn(i, k), j, k)
                    choices[q, ch].append((rank, record))
    return choices


def count(rows, field, radius):
    correct = false = joint = possible = uncut = 0
    for r in rows:
        a, b, c = r[field:field+3]
        target_wins = a < b
        accepts = b <= radius or c <= radius
        uncut += target_wins
        correct += target_wins and a <= radius
        false += accepts
        joint += target_wins and a <= radius and not accepts
        possible += target_wins and a < c
    return uncut, correct, false, joint, possible


def sweep(rows, field):
    # Visit every distinct block of distances. Equal distances must enter together.
    points = {-1} | {v for r in rows for v in r[field:field+3]}
    feasible = []
    for radius in sorted(points):
        rates = count(rows, field, radius)
        if 10*rates[2] <= len(rows):
            feasible.append(rates)
        else:
            assert max(v[1] for v in feasible) == feasible[-1][1]
            return radius, feasible[-1]
    raise ValueError("Missing positive distance")


if __name__ == "__main__":
    choices = rebuild()
    for panel in ("later", "far"):
        groups = [choices[k] for k in sorted(choices) if bool(k[1]) == (panel == "far")]
        rows = [min(g)[1] for g in groups]
        lines = [" ".join(map(str, row)) for row in rows]
        print(panel, "ledger", sha256("\n".join(lines).encode()).hexdigest())
        print(panel, len(rows), *count(rows, 10, 100))
        if not rows:
            continue
        full = [r for g in groups for _, r in g]
        print("all-combinations", len(full), *count(full, 10, 100))
        for d in sorted({row[5] for row in rows}):
            day = [r for r in rows if r[5] == d]
            print(d, len(day), *count(day, 10, 100))
        for name, start in zip(("pulse", "gap", "level"), range(10, len(rows[0]), 3)):
            limit, result = sweep(rows, start)
            print("ceiling", name, limit, *result)
