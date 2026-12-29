"""Check support, not the gap contrast. All internal times here are integer ms."""

import hashlib
import runpy
import sys
from collections import defaultdict
from itertools import combinations, pairwise, product
from pathlib import Path
from zipfile import ZipFile

import xlrd

HERE = Path(__file__).resolve().parent
DAYS = {"CETI22-027": "2022-07-09"}
for day, ids in [
    ("01", "070"),
    ("02", "086"),
    ("03", "104"),
    ("04", "109 116"),
    ("07", "157"),
    ("10", "184 192"),
    ("13", "205 221 225"),
    ("15", "232"),
]:
    DAYS.update({"CETI23-" + i: "2023-03-" + day for i in ids.split()})


def loose(rows):
    return tuple(
        sum(
            i != j and b[k - 1] < a[0] < b[k]
            for (i, b), (j, a) in product(rows.items(), repeat=2)
            if len(b) == 5
        )
        for k in (2, 3)
    )


def maximum(edges):
    # Small S62R graphs: check all subsets by decreasing size.
    for k in range(len(edges), 0, -1):
        for subset in combinations(edges, k):
            if len({x for x, y in subset}) == k == len({y for x, y in subset}):
                return k
    return 0


def slot(b, a):
    for k in (2, 3):
        if b[k - 1] + 20 <= a[0] <= b[k] - 20:
            break
    else:
        return 0
    if any(y < x + 15 for v in (b, a) for x, y in pairwise(v)):
        return 0
    diff = [{t - s for s in b} for t in a]
    delays = set().union(*diff)
    if any(abs(x) <= 2 for x in delays):
        return 0
    for shift in delays:
        if shift > 0 and sum(
            not v.isdisjoint(range(shift - 4, shift + 5)) for v in diff
        ) >= min(4, len(a)):
            return 0
    return k


def parse(path):
    pin = HERE.parent / "paired-opening.sha256"
    assert (
        hashlib.sha256(pin.read_bytes()).hexdigest()
        == "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
    )
    wanted = {
        p.split("/")[-1]: h
        for h, p in map(str.split, pin.read_text().splitlines())
        if p.startswith("Remote/") and p.endswith(".xls")
    }
    data = {}
    with ZipFile(path) as z:
        for info in z.infolist():
            name = Path(info.filename).name
            if name in wanted:
                assert name not in data and info.file_size <= 8388608
                data[name] = z.read(info)
                assert hashlib.sha256(data[name]).hexdigest() == wanted[name]
    assert len(wanted) == 33 and wanted.keys() == data.keys()
    raw = {}
    for name in sorted(data):
        sheet = xlrd.open_workbook(file_contents=data[name]).sheets()[0]
        columns = [sheet.col_values(j) for j in range(sheet.ncols)]
        rows = {}
        for i, line in enumerate(zip(*columns, strict=True), 1):
            nums = [x for x in line if x != ""]
            assert len(nums) >= 2 and all(
                isinstance(x, float) and abs(round(1000 * x) - 1000 * x) < 1e-6
                for x in nums
            )
            rows[i] = tuple(round(x * 1000) for x in nums)
        raw[name[:-4]] = rows
    return raw


def dedup(raw, exact):
    seen = set()
    by_count = defaultdict(list)
    keep = {f: {} for f in raw}
    for f, rows in raw.items():
        for i, v in rows.items():
            g = tuple(b - a for a, b in pairwise(v))
            if min(g) <= 0:
                continue
            if exact:
                if (f, v) in seen:
                    continue
                seen.add((f, v))
            else:
                if any(
                    max(map(lambda x, y: abs(x - y), g, t)) <= 1
                    for t in by_count[len(g)]
                ):
                    continue
                by_count[len(g)].append(g)
            keep[f][i] = v
    return keep


def episodes(rows):
    events = []
    for j, a in rows.items():
        for i, b in rows.items():
            if len(b) != 5 or not b[1] < a[0] < b[3]:
                continue
            if any(
                key not in (i, j) and q[0] - 250 <= b[-1] and q[-1] + 250 >= b[0]
                for key, q in rows.items()
            ):
                continue
            k = slot(b, a)
            if k:
                events.append((i, j, k))
    assert len(set(events)) == len(events) and len(
        {i for e in events for i in e[:2]}
    ) == 2 * len(events)
    return events


def graph(rows, events):
    counts = [sum(z[2] == k for z in events) for k in (2, 3)]
    edges = set()
    close = 0
    for x, y in product(events, repeat=2):
        if x[2] != 2 or y[2] != 3:
            continue
        delta = rows[y[0]][0] - rows[x[0]][0]
        if abs(delta) > 120000:
            continue
        close += 1
        if (
            slot(rows[x[0]], [t - delta for t in rows[y[1]]]) == 3
            and slot(rows[y[0]], [t + delta for t in rows[x[1]]]) == 2
        ):
            edges.add((x, y))
    n = maximum(edges)
    return edges, (*counts, min(counts), counts[0] * counts[1], close, len(edges), n)


def run(path):
    if not __debug__:
        raise RuntimeError("Do not disable assertions")
    audit = runpy.run_path(str(HERE / "audit.py"))
    raw = parse(path)
    primary = audit["remote"](Path(path))
    assert [
        (f, i, tuple(x * 1000 for x in times))
        for f in raw
        for i, times in raw[f].items()
    ] == primary
    assert all(audit["dated"](f) == DAYS.get(f) for f in raw)
    print(
        "verified XLS",
        len(raw),
        "rows",
        len(primary),
        "marks",
        sum(len(t) for _, _, t in primary),
        "dated files",
        len(DAYS),
        "dates",
        len(set(DAYS.values())),
    )
    bound = {f: loose(v) for f, v in raw.items()}
    for label, fs in [("dated", list(DAYS)), ("all", list(raw))]:
        both = [f for f in fs if min(bound[f])]
        print(
            "raw optimistic",
            label,
            "files with both slots",
            len(both),
            "known days",
            len({DAYS[f] for f in both if f in DAYS}),
            "ceiling",
            sum(min(bound[f]) for f in fs),
        )
        if label == "dated":
            print("dated files with both slots", *sorted(both))
    for exact in (False, True):
        kept = dedup(raw, exact)
        other = audit["keep"](primary, exact)
        assert [(f, i) for f in kept for i in kept[f]] == [
            (r.file, r.line) for r in other
        ]
        reference = audit["select"](other)[0]

        def key(p):
            return p.b.line, p.a.line, p.k

        result = {}
        for f, rows in kept.items():
            events = episodes(rows)
            local = [p for p in reference if p.b.file == f]
            assert sorted(events) == sorted(map(key, local))
            edges, counts = graph(rows, events)
            adj = {
                p: [q for q in local if q.k == 3 and audit["swap"](p, q)]
                for p in local
                if p.k == 2
            }
            assert edges == {(key(p), key(q)) for p, qs in adj.items() for q in qs}
            assert counts[-1] == len(audit["solve"](adj))
            result[f] = counts
        print(
            "exact-only" if exact else "primary",
            "kept",
            len(other),
            "all retained keys, episodes, edges and per-file maxima agree",
        )
        print(
            "scope k2 k3 within-file-ceiling combinations within-120s admissible disjoint global-ceiling"
        )
        for label, fs in [("dated", list(DAYS)), ("all", list(raw))]:
            totals = [sum(v) for v in zip(*(result[f] for f in fs), strict=True)]
            print(label, *totals, min(totals[:2]))
        print("files contributing pairs", *(f for f in result if result[f][-1]))
        print(
            "dates contributing pairs",
            *sorted({d for f, d in DAYS.items() if result[f][-1]}),
        )
    print("Counts only. No timing contrast.")


if __name__ == "__main__":
    run(sys.argv[1])
