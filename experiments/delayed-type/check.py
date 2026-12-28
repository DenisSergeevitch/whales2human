"""Reconstruct primary issues by role histories and score with exact fractions."""

import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def us(seconds):
    return round(Decimal(seconds or "0") * 1000000)


def main(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    )
    data = dict(enumerate(read(path), 2))
    bounds = {
        r["tag"][-4:]: (us(r["on_whale_s"]), us(r["off_whale_s"]))
        for r in read("experiments/behaviour-labels/deployments.csv")
    }
    blocked = set()
    for pair in read("tools/coda-pairs.csv"):
        if pair["table"] == "S19A":
            ids = [int(pair[k]) for k in ("line", "other_line")]
            if all(data[j]["Focal"] == "1.0" for j in ids):
                blocked.update(ids)
    streams = defaultdict(list)
    start, end, clicks, form, role = {}, {}, {}, {}, {}
    for j, r in data.items():
        tag = r["Tag"][-4:]
        if tag not in [
            "061b",
            "078a",
            "085a",
            "090b",
            "091b",
            "097a",
            "100b",
            "103a",
            "106a",
            "114b",
            "115b",
            "119b",
            "133a",
            "134a",
        ]:
            continue
        start[j] = us(r["TsTo"])
        part = (start[j] >= 15000000000, start[j] >= 24000000000) if tag == "061b" else ()
        streams[tag, r["Bout"], r["REC"], part].append(j)
        n = int(r["nClicks"])
        form[j] = r["guy_coda_type"].strip(), n
        role[j] = r["Whale"]
        clicks[j] = [start[j]]
        for k in range(1, min(n, 41)):
            gap = us(r[f"ICI{k}"])
            if not 15000 <= gap <= 600000:
                blocked.add(j)
            clicks[j].append(clicks[j][-1] + gap)
        end[j] = clicks[j][-1]
        on, off = bounds[tag]
        if (
            n not in range(2, 42)
            or not form[j][0]
            or "NOISE" in form[j][0].upper()
            or start[j] < on
            or end[j] > off
        ):
            blocked.add(j)

    def collision(a, b):
        if a == b:
            return False
        if abs(start[a] - start[b]) <= 2000000 and form[a][1] == form[b][1]:
            delta = [p - r for p, r in zip(clicks[a], clicks[b])]
            if all(abs(z - y) <= 2000 for y, z in itertools.pairwise(delta)):
                return True
        return any(abs(p - r) <= 2000 for p in clicks[a] for r in clicks[b])

    observed = set()
    scores = defaultdict(list)
    older = Counter()
    for (tag, *_), ids in streams.items():
        ids.sort(key=lambda j: (start[j], j))
        previous = {}
        last = {}
        for j in ids:
            previous[j] = last.get(role[j])
            last[role[j]] = j
        for u, v in itertools.pairwise(ids):
            q, w = previous[u], previous[v]
            if role[u] == role[v] or not q or not w or blocked.intersection([q, u, w, v]):
                continue
            if form[w][0] == form[v][0]:
                continue
            if any(
                end[a] >= start[b] or start[b] - start[a] > s * 1000000
                for a, b, s in [(q, u, 15), (w, v, 15), (u, v, 10)]
            ):
                continue
            t = end[v] + 600000
            prefix = [j for j in ids if start[j] < t]
            if any(end[j] >= start[v] for j in prefix if j != v):
                continue
            if any(collision(a, b) for a in (q, u, w, v) for b in prefix):
                continue
            x = next((j for j in ids if previous[j] == u and start[j] <= t + 10000000), 0)
            status = "edge" if max(map(start.get, ids)) < t + 10000000 else "gap"
            hits = "-"
            if x:
                assert start[x] >= t
                status = (
                    "unclear" if x in blocked or any(collision(x, b) for b in ids) else "scored"
                )
            if status == "scored":
                f = Counter(form[j] for j in prefix if j != v and j not in blocked)
                mode = min(k for k in f if f[k] == max(f.values()))
                y = form[x]
                hits = (
                    "".join(k for k, c in zip("WVUF", (form[w], form[v], form[u], mode)) if c == y)
                    or "-"
                )
                if y == form[w]:
                    older["U" if y == form[u] else "Q only" if y == form[q] else "neither"] += 1
                errors = [0] * 6
                for c in set(f) | {form[v], y}:
                    p = Fraction(f[c], f.total())
                    m = Fraction(2 * (c == form[u]) + (c == form[q]), 3)
                    h = (p + m) / 2
                    earlier = (9 * h + (c == form[w])) / 10
                    later = (9 * h + (c == form[v])) / 10
                    for k, pred in enumerate((p, m, h, later, (earlier + later) / 2, earlier)):
                        errors[k] += (pred - int(c == y)) ** 2
                    if c == y and x in {26, 623, 3161}:
                        print(
                            "X",
                            x,
                            "probability for actual form (F M H latest older)",
                            *(str(z) for z in (p, m, h, later, earlier)),
                        )
                scores[tag].append(errors)
            parent = int(form[q][0] == form[u][0] != form[v][0])
            observed.add(f"{tag} {q} {u} {w} {v} {x} {parent} {status} {hits}")

    lines = Path(__file__).with_name("result.txt").read_text().splitlines()
    expected = lines[1 : next(i for i, s in enumerate(lines) if s.startswith("first exclusions"))]
    assert len(observed) == len(expected) and observed == set(expected)
    losses = [mean(mean(row[k] for row in rows) for rows in scores.values()) for k in range(6)]
    rounded = [f"{float(e):.6f}" for e in losses]
    assert rounded == next(s for s in lines if s.startswith("primary ")).split()[-6:]
    print(len(observed), "issues,", sum(map(len, scores.values())), "scored,", len(scores), "dates")
    print("losses", *rounded)
    print("older hits", sorted(older.items()))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
