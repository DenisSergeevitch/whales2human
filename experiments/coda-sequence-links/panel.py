"""Rebuild the known two-option comparison from the pinned inputs."""
from collections import Counter, defaultdict
import csv
from dataclasses import replace
from decimal import Decimal as D
import hashlib
from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
READER = ROOT / "experiments/recheck-interior-gap-covariance/score.py"
LEDGER = ROOT / "tools/coda-pairs.csv"


def checked(path, sha):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != sha:
        raise ValueError(f"unexpected {path.name}")


checked(READER, "9a3c46ebe5b0f73c1e7587e4f7052f2df311661de58878a54d7e6f758dc369ad")
sys.path.insert(0, str(READER.parent))
import score as parent  # T-3207, on main


def distance(a, b):
    """Maximum absolute interval difference in milliseconds."""
    return 1000 * max(abs(x - y) for x, y in zip(a.gaps, b.gaps, strict=True))


def safe(row):
    return not parent.touches(row.tag, row.start, row.end)


def mask(row):
    if len(row.gaps) != 4:
        return row
    first, p, q, last = row.gaps
    middle = (p + q) / 2
    return replace(row, gaps=(first, middle, middle, last))


def original(left, right):
    """T-3447's hidden middle, then disjoint comparisons within sections."""
    scored, _, _ = parent.match(list(map(mask, left)), list(map(mask, right)))
    links, groups = set(), defaultdict(list)
    for a, b in scored[0]:
        if safe(a) and safe(b):
            links.add((a.number, b.number))
            groups[a.section, b.section].append((a, b))
    twin = {}
    for group in groups.values():
        options = []
        for (a, b), (x, y) in combinations(sorted(group, key=lambda z: z[0].start), 2):
            if a.end < x.start and b.end < y.start:
                d = max(distance(a, x), distance(b, y))
                if d <= 10:
                    options.append((d, a.number, x.number, b.number, y.number))
        used = set()
        for _, a, x, b, y in sorted(options):
            if a not in used and x not in used:
                used.update((a, x))
                twin[a, b], twin[x, y] = y, b
    return links, twin


def references(rows):
    checked(LEDGER, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    edges = []
    with LEDGER.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "dialogues" and r["part"] == "0":
                i, j = int(r["line"]), int(r["other_line"])
                if i in rows and j in rows:
                    assert (rows[i].tag, rows[j].tag) == (r["tag"], r["other_tag"])
                    if r["tag"][:-1] + "b" == r["other_tag"] and r["tag"].endswith("a"):
                        edges.append((i, j))
    degree = Counter(z for e in edges for z in e)
    return {e for e in edges if all(degree[z] == 1 for z in e)}, len(edges)


def rebuild(path):
    data, invalid = parent.read_table(path)  # also checks raw SHA-256
    print("Tags: short, incomplete, unparseable, longer, unsafe five, eligible five")
    rows, panel, twin = {}, set(), {}
    for tag in sorted(parent.TAG_DATE):
        target = [x for x in data[tag] if len(x.gaps) == 4]
        usable = [x for x in target if safe(x)]
        by_tag = Counter(r for t, _, r in invalid if t == tag)
        print(tag, by_tag["short"], by_tag["incomplete"], by_tag["unparseable"],
              len(data[tag]) - len(target), len(target) - len(usable), len(usable))
        rows.update((x.number, x) for x in usable)
    for prefix, n, m in zip(("sw119", "sw090", "sw091"), (60, 140, 46), (24, 72, 40)):
        links, pairs = original(data[prefix + "a"], data[prefix + "b"])
        assert len(links) == n and len(pairs) == m
        panel.update(links)
        twin.update(pairs)
    ref, raw = references(rows)
    assert len(ref) == 366 and set(twin) <= panel <= ref
    print("Roster eligible, unique, parent, selected", raw, len(ref), len(panel), len(twin))
    return rows, ref, panel, twin


def nearest(scores):
    low = min(scores.values(), default=None)
    first = [z for z, d in scores.items() if d == low]
    return first[0] if len(first) == 1 else None


def baseline(rows, panel, twin):
    print("Known A queries: width_ms, pool, reference, different, abstain, after deletion")
    for gate in (1, 2):
        for pool in ("two", "panel", "date"):
            counts = Counter()
            for (a, b), other in twin.items():
                if pool == "two":
                    options = [b, other]
                else:
                    source = [y for _, y in panel] if pool == "panel" else rows
                    options = [y for y in source if rows[y].tag == rows[b].tag]
                scores = {y: d for y in options if (d := distance(rows[a], rows[y])) <= gate}
                y = nearest(scores)
                counts["same" if y == b else "different" if y else "abstain"] += 1
                scores.pop(b, None)
                counts["sub"] += nearest(scores) is not None
            out = tuple(counts[k] for k in ("same", "different", "abstain", "sub"))
            print(gate, pool, *out)
            if pool == "two":
                assert out == {1: (130, 0, 6, 0), 2: (134, 0, 2, 3)}[gate]
