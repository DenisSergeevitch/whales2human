"""Offline two-tag audit for T02, PR #1063. Read two-listeners-plan.md first."""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
from statistics import median
from xml.etree import ElementTree as ET
from zipfile import ZipFile

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S82R = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
GAP, ALIGN, WAIT = D(".002"), D(".1"), D(".3")


@dataclass(frozen=True)
class Mark:
    line: int
    key: str
    day: str
    tag: str
    rec: str
    onset: D
    clock: D | None
    gaps: tuple
    wearer: bool
    external: bool

    @property
    def end(self):
        return self.onset + sum(self.gaps)


def check(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")


def load(path):
    check(path, S19A)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, x in enumerate(csv.DictReader(stream), 2):
            day, month, year = x["Date"].split("-")
            month = {"מרץ": "03", "מאי": "05"}.get(month, month)
            when = date(int(year), int(month), int(day))
            tag = x["Tag"]
            assert when.timetuple().tm_yday == int(tag[2:5])
            start = D(x["TsTo"])
            clock = None
            if x["TagOnTime"]:
                h, m, s = map(D, x["TagOnTime"].split(":"))
                clock = h * 3600 + m * 60 + s + start
            n = int(x["nClicks"])
            # One 54-click row cannot be represented in the 40 gap columns.
            gaps = tuple(D(x[f"ICI{k}"]) for k in range(1, n)) if n <= 41 else ()
            role = int(x["Whale"])
            own = x["Focal"] == "1.0"
            assert own == (role == 1)
            rows.append(
                Mark(
                    i,
                    x["codaNUM2018"],
                    when.isoformat(),
                    tag,
                    x["REC"],
                    start,
                    clock,
                    gaps,
                    own,
                    x["Focal"] == "0.0" and role > 1,
                )
            )
    return rows


def same(g, h):
    return len(g) == len(h) and all(abs(u - v) <= GAP for u, v in zip(g, h))


def workbook(path, rows):
    """Use cached cell values only. Keep linked rows even if URN is blank."""
    check(path, S82R)
    counts = Counter(m.key for m in rows)
    by_key = {m.key: m for m in rows if counts[m.key] == 1 and m.key.isdigit()}
    raw = defaultdict(list)
    with ZipFile(path) as book:
        sheets = ET.fromstring(book.read("xl/workbook.xml")).findall(".//{*}sheet")
        assert sheets[0].get("name") == "allcodas"
        texts = ["".join(t.itertext()) for t in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        for _, row in ET.iterparse(book.open("xl/worksheets/sheet1.xml")):
            if not row.tag.endswith("}row"):
                continue
            cells = {}
            for c in row.findall("{*}c"):
                value = c.findtext("{*}v")
                if value:
                    cells[c.get("r").rstrip("0123456789")] = (
                        texts[int(value)] if c.get("t") == "s" else value
                    )
            if row.get("r") == "1":
                header = {v: k for k, v in cells.items()}
                assert header["codaNUM2018"] == "A" and header["URN"] == "BF"
            elif cells.get("A") in by_key:
                raw[cells["A"]].append((int(row.get("r")), cells))
            row.clear()
    linked, labels = {}, {}
    for key, hits in raw.items():
        m = by_key[key]
        if len(hits) != 1 or not m.gaps:
            continue
        num, x = hits[0]
        if x.get("B", "")[:6] != m.tag or x.get("C") != str(len(m.gaps) + 1):
            continue
        if not x.get("BG") or abs(D(x["BG"]) - m.onset) > GAP:
            continue
        values = [x.get(header[f"ICI{k}"]) for k in range(1, len(m.gaps) + 1)]
        if all(values) and same(m.gaps, tuple(map(D, values))):
            linked[m.line] = num
            if x.get("BF") in ("0", "1"):
                labels[m.line] = x["BF"]
    return linked, labels


def inventory(rows, exact_ns, reverse=False):
    """Search whole same-day deployments first, ignoring onset, noise and pulse spacing."""
    days = defaultdict(lambda: defaultdict(list))
    for m in rows:
        tag = days[m.day][m.tag]
        if 4 <= len(m.gaps) <= 39 and min(m.gaps) > 0:
            if not exact_ns or all(g == g.quantize(D("1e-9")) for g in m.gaps):
                tag.append(m)
    kept, priority = [], set()
    flow = Counter()
    for tags in days.values():
        for a, b in combinations(sorted(tags), 2):
            flow["tag_pairs"] += 1
            focal = [m for m in tags[a] + tags[b] if m.wearer]
            left, right = ([m for m in tags[t] if m.external] for t in (a, b))
            edges = [
                (x, y)
                for x, y in product(left, right)
                if same(x.gaps, y.gaps[::-1] if reverse else y.gaps)
            ]
            flow["patterns"] += len(edges)
            degree = Counter(m.line for edge in edges for m in edge)
            pairs = []
            for x, y in edges:
                if degree[x.line] != 1 or degree[y.line] != 1:
                    continue
                flow["unique"] += 1
                if not any(same(f.gaps, z.gaps) for f in focal for z in (x, y)):
                    pairs.append((x, y))
            kept.extend(pairs)
            for x, y in pairs:
                if x.clock is None or y.clock is None or abs(x.clock - y.clock) > 5:
                    continue
                for u, v in pairs:
                    dx, dy = u.onset - x.onset, v.onset - y.onset
                    if dx * dy > 0 and max(abs(dx), abs(dy)) <= 300 and abs(dx - dy) <= 1:
                        priority.add((x.line, y.line))
                        break
    return kept, priority, dict(flow)


def offset(x, y, pairs):
    earlier = [
        u.onset - v.onset
        for u, v in pairs
        if 0 < x.onset - u.onset <= 120
        and 0 < y.onset - v.onset <= 120
        and u.end < x.onset
        and v.end < y.onset
    ]
    return median(earlier) if earlier else None


def follow(x, y, candidate, clips):
    def matches(p, q, m):
        return [
            v
            for v in clips[q.rec]
            if len(m.gaps) >= 3
            and same(m.gaps, v.gaps)
            and abs((m.onset - p.onset) - (v.onset - q.onset)) <= ALIGN
        ]

    hit = matches(x, y, candidate)
    if not hit:
        return "unmatched"
    if len(hit) != 1 or matches(y, x, hit[0]) != [candidate]:
        return "ambiguous"
    if hit[0].wearer:
        return "double"
    if hit[0].external:
        return f"supported:{hit[0].line}"
    return "unclassified"


def assess(x, y, refs, clips, linked, labels):
    base = offset(x, y, refs)
    error = None if base is None else x.onset - y.onset - base
    out = dict(
        date=x.day,
        rows=[x.line, y.line],
        sheets=[linked.get(x.line), linked.get(y.line)],
        error_ms=float(1000 * error) if error is not None else None,
        aligned=error is not None and abs(error) <= ALIGN,
        prior="",
        direct="",
        early=[],
        before=[],
        starts=[{}, {}],
    )
    for side, (u, v) in enumerate([(x, y), (y, x)]):
        own = [q for q in clips[u.rec] if q.wearer]
        recent = [q for q in own if q.line in labels and D(".2") <= u.onset - q.end <= 30]
        last = max(recent, key=lambda q: (q.end, q.onset, -q.line), default=None)
        out["prior"] += labels[last.line] if last else "?"
        out["direct"] += labels.get(u.line, "?")
        for q in own:
            if q.onset < u.end + WAIT and q.end >= u.onset:
                out["early"].append(q.line)
            if WAIT <= u.onset - q.onset <= 3:
                out["before"].append(q.line)
            if WAIT <= q.onset - u.end <= 3:
                out["starts"][side][q.line] = follow(u, v, q, clips)
    return out


def unmatched_click(groups, clips, shift):
    """Five against four with fixed first clicks. Also test equal-count competitors."""
    choices, result = 0, []
    for (a, b), pairs in groups.items():
        edges = []
        for x, y in product(clips[a], clips[b]):
            if not (x.external and y.external and {len(x.gaps), len(y.gaps)} == {3, 4}):
                continue
            if min(x.gaps + y.gaps) <= 0:
                continue
            choices += 1
            anchor = offset(x, y, pairs)
            if anchor is None or abs(x.onset - y.onset + shift - anchor) > ALIGN:
                continue
            s, t = sorted((x, y), key=lambda q: len(q.gaps))
            g = t.gaps
            merged = [g[:i] + (g[i] + g[i + 1],) + g[i + 2 :] for i in range(3)] + [g[:-1]]
            fits = [k for k, h in enumerate(merged, 2) if same(h, s.gaps)]
            if len(fits) == 1:
                edges.append((x, y, anchor - shift, fits[0]))
        counts = Counter(q.line for x, y, _, _ in edges for q in (x, y))
        for x, y, delta, k in edges:
            if counts[x.line] + counts[y.line] != 2:
                continue
            if any(
                same(u.gaps, m.gaps) and min(m.gaps) > 0 and abs(u.onset - m.onset - dt) <= ALIGN
                for u, peer, dt in [(x, b, delta), (y, a, -delta)]
                for m in clips[peer]
            ):
                continue
            result.append((x.line, y.line, k))
    return choices, result


def tally(cases):
    def support(c):
        return any(v.startswith("supported") for side in c["starts"] for v in side.values())

    sides = Counter("".join(k for k, m in zip("AB", c["starts"]) if m) or "-" for c in cases)
    return dict(
        n=len(cases),
        starts=dict(sides),
        before=sum(bool(c["before"]) for c in cases),
        supported=sum(map(support, cases)),
        double=sum(any("double" in side.values() for side in c["starts"]) for c in cases),
        direct=dict(Counter(c["direct"] for c in cases)),
        prior=dict(Counter(c["prior"] for c in cases)),
    )


def replay(rows, linked, labels, exact_ns):
    pairs, priority, flow = inventory(rows, exact_ns)
    groups, clips = defaultdict(list), defaultdict(list)
    for m in rows:
        clips[m.rec].append(m)
    for x, y in pairs:
        groups[x.rec, y.rec].append((x, y))
    cases = [assess(x, y, groups[x.rec, y.rec], clips, linked, labels) for x, y in pairs]
    aligned = [c for c in cases if c["aligned"]]
    clear = [c for c in aligned if not c["early"]]
    flow["reversed"] = len(inventory(rows, exact_ns, True)[0])
    flow["rows_linked"] = len({v for c in cases for v in c["sheets"] if v})
    flow["anchors"] = sum(c["error_ms"] is not None for c in cases)
    flow["shift_-5_+5"] = [
        sum(abs(c["error_ms"] + shift) <= 100 for c in cases if c["error_ms"] is not None)
        for shift in (-5000, 5000)
    ]
    print("inventory", flow)
    for name, panel in [("raw", cases), ("aligned", aligned), ("clear", clear)]:
        print(name, tally(panel))
        print(" priority", tally([c for c in panel if tuple(c["rows"]) in priority]))
    for day in sorted({c["date"] for c in cases}):
        print(
            day,
            *(sum(c["date"] == day for c in p) for p in (cases, aligned, clear)),
            tally([c for c in clear if c["date"] == day]),
        )
    for c in clear:
        if any(c["starts"]):
            print("later", c)
    for field in ("direct", "prior"):
        opposite = [c for c in clear if c[field] in ("01", "10")]
        print(field, "opposite classes", len(opposite))
        if opposite:
            raise ValueError("Check within-excerpt reversals and coverage before any score")
    for shift in (0, -5, 5):
        print("four vs five", shift, unmatched_click(groups, clips, shift))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("s82r", type=Path)
    parser.add_argument(
        "--cases",
        action="store_true",
        help="Print every decision as a JSON line prefixed by 'case'.",
    )
    args = parser.parse_args()
    rows = load(args.s19a)
    linked, labels = workbook(args.s82r, rows)
    print(
        "S19A rows",
        len(rows),
        "tags",
        len({x.tag for x in rows}),
        "dates",
        len({x.day for x in rows}),
    )
    prior = None
    for exact_ns in (True, False):
        print("Original integer-nanosecond filter" if exact_ns else "All stored decimal gaps")
        cases = replay(rows, linked, labels, exact_ns)
        if args.cases:
            for c in cases:
                print("case", json.dumps(c, sort_keys=True))
        current = {tuple(c["rows"]): c for c in cases}
        if prior is not None:
            print(
                "added",
                sorted(current.keys() - prior.keys()),
                "lost",
                sorted(prior.keys() - current.keys()),
            )
            print(
                "changed",
                sorted(k for k in current.keys() & prior.keys() if current[k] != prior[k]),
            )
        prior = current


if __name__ == "__main__":
    main()
