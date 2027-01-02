"""Support for exchanging onset positions within overlaps. See plan.md."""

import csv
import hashlib
import math
import runpy
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
EX = HERE.parent
LIMIT = 8 * 1024 * 1024


def manifest():
    data = (EX / "paired-opening.sha256").read_bytes()
    if (
        hashlib.sha256(data).hexdigest()
        != "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
    ):
        raise ValueError("different input manifest")
    want = {
        Path(n).name: h
        for h, n in (r.split() for r in data.decode().splitlines())
        if n.startswith("Remote/") and n.endswith(".xls")
    }
    if len(want) != 33:
        raise ValueError("expected 33 remote sheets")
    return want


def verified(path, want):
    """Read only declared filenames. Never extract archive paths or execute macros."""
    got = {}

    def take(n, size, read):
        key = Path(n).name
        if key not in want:
            return
        if size > LIMIT or key in got:
            raise ValueError("size or duplicate: " + key)
        data = read()
        if hashlib.sha256(data).hexdigest() != want[key]:
            raise ValueError("wrong SHA-256: " + key)
        got[key] = data

    if path.is_dir():
        for p in path.rglob("*.xls"):
            if p.is_file() and not p.is_symlink():
                take(p.name, p.stat().st_size, p.read_bytes)
    else:
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                if not info.is_dir():
                    take(info.filename, info.file_size, lambda info=info: z.read(info))
    if got.keys() != want.keys():
        raise ValueError(
            f"verified {len(got)}/{len(want)}; missing "
            + ", ".join(sorted(want.keys() - got.keys()))
        )
    return got


@dataclass(frozen=True)
class Row:
    file: str
    line: int
    t: tuple
    day: str | None
    allowed: bool = True
    focal: bool = True


def dated(f):
    dates = {
        70: 1,
        86: 2,
        104: 3,
        109: 4,
        116: 4,
        157: 7,
        184: 10,
        192: 10,
        205: 13,
        221: 13,
        225: 13,
        232: 15,
    }
    if f == "CETI22-027":
        return "2022-07-09"
    n = f.split("-")[1]
    return f"2023-03-{dates[int(n)]:02d}" if n.isdigit() and int(n) in dates else None


def blocks(names):
    names = sorted(Path(n).stem for n in names)
    label = {n: n for n in names}
    for a in names:
        for b in names:
            if a[:6] == b[:6] and (
                abs(int(a[7:10]) - int(b[7:10])) <= 5
                or (dated(a) and dated(a) == dated(b))
            ):
                low, high = sorted((label[a], label[b]))
                for f in names:
                    if label[f] == high:
                        label[f] = low
    return label


def times(cells):
    ns = []
    for x in cells:
        if x == "":
            continue
        if (
            not isinstance(x, float)
            or not math.isfinite(x)
            or abs(x * 1000 - round(x * 1000)) > 1e-6
        ):
            raise ValueError("unexpected time; need numeric milliseconds in seconds")
        ns.append(round(x * 1000) * 1000)
    if len(ns) < 2:
        raise ValueError("unexpected row length")
    return tuple(ns)


def keep(rows, exact):
    out, seen = [], set()
    previous = defaultdict(list)
    for f, i, t in rows:
        gaps = tuple(y - x for x, y in pairwise(t))
        if min(gaps) <= 0:
            continue
        if exact:
            if (f, t) in seen:
                continue
            seen.add((f, t))
        else:
            if any(
                all(abs(x - y) < 2000 for x, y in zip(gaps, u, strict=True))
                for u in previous[len(gaps)]
            ):
                continue
            previous[len(gaps)].append(gaps)
        out.append(Row(f, i, t, dated(f)))
    return out


def remote(path):
    import xlrd

    data = verified(path, manifest())
    raw = []
    for n, b in sorted(data.items()):
        s = xlrd.open_workbook(file_contents=b).sheet_by_index(0)
        raw.extend(
            (Path(n).stem, i + 1, times(s.row_values(i))) for i in range(s.nrows)
        )
    counts = len(raw), sum(len(t) for _, _, t in raw), len(keep(raw, False))
    if counts != (1184, 6221, 1099):
        raise ValueError(f"unexpected row/mark/retained counts: {counts}")
    return raw


@dataclass(frozen=True)
class Episode:
    b: Row
    a: Row
    k: int

    def relative(self):
        return tuple(t - self.b.t[0] for t in self.a.t)


def position(b, a):
    if min(y - x for train in (a, b) for x, y in pairwise(train)) < 15000:
        return "tiny"
    k = sum(t < a[0] for t in b)
    if k not in (2, 3):
        return "outside"
    if min(abs(t - a[0]) for t in b) < 20000:
        return "margin"
    if min(abs(u - v) for u in a for v in b) < 3000:
        return "collision"
    for lag in {u - v for u in a for v in b if u > v}:
        if sum(any(abs(u - v - lag) < 5000 for v in b) for u in a) >= min(
            4, len(a), len(b)
        ):
            return "echo"
    return k


def select(rows):
    by = defaultdict(list)
    for r in rows:
        by[r.file].append(r)
    why = Counter()
    out = []
    for f, v in sorted(by.items()):
        for b in sorted(v, key=lambda r: (r.t[0], r.line)):
            if len(b.t) != 5:
                why["not_five"] += 1
                continue
            if not b.allowed or not b.focal:
                why["not_target"] += 1
                continue
            others = [
                a
                for a in v
                if b is not a
                and a.t[0] <= b.t[-1] + 250000
                and a.t[-1] >= b.t[0] - 250000
            ]
            if len(others) != 1:
                why["crowded" if others else "alone"] += 1
                continue
            a = others[0]
            k = position(b.t, a.t) if a.allowed else "paired_source"
            if isinstance(k, int):
                out.append(Episode(b, a, k))
            else:
                why[k] += 1
    if len(out) + sum(why.values()) != len(rows) or len(
        {(r.file, r.line) for p in out for r in (p.b, p.a)}
    ) != 2 * len(out):
        raise ValueError("selection totals or episode reuse")
    return out, why


def swap(x, y):
    if x.b.file != y.b.file or x.k == y.k or abs(x.b.t[0] - y.b.t[0]) > 120000000:
        return False
    return all(
        position(b.b.t, tuple(t + b.b.t[0] for t in a.relative())) == a.k
        for a, b in ((x, y), (y, x))
    )


def solve(edges):
    right = {}

    def grow(x, seen):
        for y in edges[x]:
            if y in seen:
                continue
            seen.add(y)
            if y not in right or grow(right[y], seen):
                right[y] = x
                return True
        return False

    for x in edges:
        grow(x, set())
    # Derive a cover from alternating reachability, check every edge.
    left = {x: y for y, x in right.items()}
    if len(left) != len(right) or any(y not in edges[x] for x, y in left.items()):
        raise ValueError("invalid match")
    reached = set(edges) - set(left)
    todo = list(reached)
    near = set()
    while todo:
        for y in edges[todo.pop()]:
            near.add(y)
            if y in right and right[y] not in reached:
                reached.add(right[y])
                todo.append(right[y])
    cover = set(edges) - reached
    if len(cover) + len(near) != len(left) or any(
        x not in cover and y not in near for x in edges for y in edges[x]
    ):
        raise ValueError("missing maximum certificate")
    return left


def gate(totals):
    return sum(totals) >= 20 and sum(n > 0 for n in totals) >= 7


def reference(values):
    obs = mean(values)
    tail = sum(
        abs(sum(a * b for a, b in zip(signs, values, strict=True)) / len(values))
        >= abs(obs) - 1e-10
        for signs in product((-1, 1), repeat=len(values))
    ) / 2 ** len(values)
    return obs, tail, min((sum(values) - v) / (len(values) - 1) for v in values)


def lead(result, controls):
    score, tail, worst = result
    return (
        score >= 5
        and tail <= 0.05
        and worst > 0
        and len(controls) == 2
        and all(x is not None and x > 0 for x in controls)
    )


def audit(name, rows, block=None):
    episodes, why = select(rows)
    docs = sorted({r.day for r in rows if r.day})
    groups = {k: [] for k in (sorted(set(block.values())) if block else docs)}
    print(
        name,
        "rows",
        len(rows),
        "rejected",
        dict(sorted(why.items())),
        "eligible",
        len(episodes),
    )
    print("file group k2 k3 ceiling edges pairs")
    for f in sorted({r.file for r in rows}):
        day = block[f] if block else next(r.day for r in rows if r.file == f)
        sides = [[p for p in episodes if p.b.file == f and p.k == k] for k in (2, 3)]
        x, y = sides
        edges = {
            a: sorted(
                (b for b in y if swap(a, b)),
                key=lambda b: (abs(b.b.t[0] - a.b.t[0]), b.b.t[0], b.b.line),
            )
            for a in x
        }
        pairs = solve(edges)
        print(
            f,
            day or "?",
            len(x),
            len(y),
            min(len(x), len(y)),
            sum(map(len, edges.values())),
            len(pairs),
        )
        if day:
            groups[day].extend(pairs.items())
    n = {d: len(v) for d, v in groups.items()}
    m = sum(v > 0 for v in n.values())
    num = sum(n.values())
    print(
        "supported groups",
        m,
        "pairs",
        num,
        "best two-sided tail",
        min(1, 2 / 2**m),
        "gate",
        gate(n.values()),
    )
    for d, v in n.items():
        print("omit", d, "remaining", num - v, "pairs", m - int(v > 0), "groups")
    return groups


def measures(groups):
    def score(p, k):
        g = [b - a for a, b in pairwise(p.b.t)]
        return 100 * math.log(g[k] / g[k - 2])

    values = []
    for day, items in groups.items():
        if not items:
            continue
        values.append(
            mean(
                (score(a, 2) + score(b, 3) - score(a, 3) - score(b, 2)) / 2
                for a, b in items
            )
        )
        for a, b in items:
            print(
                day,
                a.b.file,
                a.b.line,
                a.a.line,
                b.b.line,
                b.a.line,
                score(a, 2),
                score(b, 3),
                score(a, 3),
                score(b, 2),
            )
    return values


def decision(groups, controls):
    if not gate([len(x) for x in groups.values()]):
        return "STOP: insufficient support; timing contrast not computed"
    primary = reference(measures(groups))
    alt = [mean(v) if (v := measures(g)) else None for g in controls]
    print(
        "actual minus swapped, tail, worst omission", primary, "sensitivity means", alt
    )
    return "EXPLORATORY LEAD" if lead(primary, alt) else "NO LEAD"


def adapt(v, tags, bad):
    return [
        Row(
            c.group,
            c.row + (2 if tags else 1),
            tuple(round(t * 1e6) for t in c.marks),
            c.day if tags else "birth",
            not tags or c.row + 2 not in bad,
            c.focal if tags else True,
        )
        for c in v
    ]


def rehearsal(retag, birth):
    loader = EX / "foreign-click" / "entry.py"
    links = EX.parent / "tools" / "coda-pairs.csv"
    for path, h in [
        (loader, "2706378faddfd378222d674325a42c4e5ad4792a1d4f3e7278cd8c25da4e579b"),
        (links, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"),
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != h:
            raise ValueError("unexpected rehearsal dependency " + path.name)
    with links.open(encoding="utf8", newline="") as fh:
        bad = {
            int(r[k])
            for r in csv.DictReader(fh)
            if r["table"] == "S19A"
            for k in ("line", "other_line")
        }
    for name, calls in runpy.run_path(str(loader))["panels"](retag, birth).items():
        yield name, adapt(calls, name.startswith("tags"), bad)


def main(args):
    if len(args) == 3 and args[0] == "rehearsal":
        for name, rows in rehearsal(*args[1:]):
            audit(name, rows)
            print("REHEARSAL: support only")
    elif len(args) == 2 and args[0] == "remote":
        raw = remote(Path(args[1]))
        pr = keep(raw, False)
        groups = audit("primary", pr)
        all_blocks = audit("blocks", pr, blocks(manifest()))
        exact = audit("exact only", keep(raw, True))
        print(decision(groups, [all_blocks, exact]))
    else:
        raise SystemExit("audit.py remote DIR_OR_ZIP | rehearsal CSV XLSX")


if __name__ == "__main__":
    main(sys.argv[1:])
