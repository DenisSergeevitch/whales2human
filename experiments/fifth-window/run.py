"""Which row gets a sixth mark? See plan.md. Run with -I."""

import hashlib
import math
import re
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import xlrd
from scipy.optimize import linear_sum_assignment

ROOT = Path(__file__).resolve().parent
BIRTH = "b186685bc3d0eee0c188c21e47a23f57044bf6b973e6759e2e2777db8ddf4625"
MANIFEST = "db6ff83fa584b64b95402599f35b02c0ce2da0d4b20e7f33dbc8251d7760fc7a"
DATES = {"CETI22-027": "2022-07-09"}
for day, ids in [
    (1, [70]),
    (2, [86]),
    (3, [104]),
    (4, [109, 116]),
    (7, [157]),
    (10, [184, 192]),
    (13, [205, 221, 225]),
    (15, [232]),
]:
    DATES.update({f"CETI23-{i:03d}": f"2023-03-{day:02d}" for i in ids})


def verify(data, sha):
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError("SHA-256 mismatch")
    return data


def remote(path):
    lines = (
        verify((ROOT.parent / "paired-opening.sha256").read_bytes(), MANIFEST)
        .decode()
        .splitlines()
    )
    want = {
        Path(f).name: h
        for h, f in map(str.split, lines)
        if f.startswith("Remote/") and f.endswith(".xls")
    }
    data = {}
    with ZipFile(path) as z:
        for info in z.infolist():
            key = Path(info.filename).name
            if key in want:
                if key in data or info.file_size > 8388608:
                    raise ValueError(key)
                data[key] = verify(z.read(info), want[key])
    if data.keys() != want.keys() or len(data) != 33:
        raise ValueError("need all 33 sheets")
    files = {}
    for name in sorted(data):
        sh = xlrd.open_workbook(file_contents=data[name]).sheet_by_index(0)
        rows = {
            i + 1: tuple(round(x * 1e6) for x in sh.row_values(i) if x != "")
            for i in range(sh.nrows)
        }
        files[name[:-4]] = rows
    if (
        sum(map(len, files.values())),
        sum(len(t) for rows in files.values() for t in rows.values()),
    ) != (1184, 6221):
        raise ValueError("check remote rows")
    return files


def birth(path):
    # The first supplement uses shared strings; TfS is absolute within the recording.
    from io import BytesIO

    with ZipFile(BytesIO(verify(Path(path).read_bytes(), BIRTH))) as z:
        text = [
            "".join(s.itertext()) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    files = defaultdict(dict)
    header = None
    for row in sheet.iterfind(".//{*}row"):
        cells = {}
        for c in row:
            value = c.findtext("{*}v")
            if value is not None:
                cells[re.sub("[0-9]", "", c.get("r"))] = (
                    text[int(value)] if c.get("t") == "s" else value
                )
        if header is None:
            if "Recording" in cells.values():
                header = {x: k for k, x in cells.items()}
            continue
        if header["Recording"] not in cells:
            continue
        name = cells[header["Recording"]]
        t = [float(cells[header["TfS"]])]
        for j in range(1, 40):
            g = float(cells.get(header.get("ICI" + str(j)), 0) or 0)
            if g <= 0:
                break
            t.append(t[-1] + g)
        files[name][int(row.get("r"))] = tuple(round(x * 1e6) for x in t)
    if set(files) != {f"CETI23-{i}" for i in range(277, 295) if i != 284}:
        raise ValueError("check birth segments")
    return dict(sorted(files.items()))


def gaps(b):
    return tuple(y - x for x, y in pairwise(b))


def dedup(files):
    keep = {f: {} for f in files}
    seen = defaultdict(list)
    for f, rows in files.items():
        for i, b in rows.items():
            g = gaps(b)
            if min(g) > 0 and not any(
                max(abs(x - y) for x, y in zip(g, h, strict=True)) < 2000
                for h in seen[len(g)]
            ):
                seen[len(g)].append(g)
                keep[f][i] = b
    if sum(map(len, keep.values())) != 1099:
        raise ValueError("check W04 duplicate rule")
    return keep


def blocks(files):
    label = {f: f for f in files}
    for f in files:
        for h in files:
            if f[:6] == h[:6] and (
                abs(int(f[7:10]) - int(h[7:10])) <= 5
                or (f in DATES and DATES[f] == DATES.get(h))
            ):
                early, late = sorted((label[f], label[h]))
                label = {k: (early if v == late else v) for k, v in label.items()}
    return label


def screen(b, others):
    if len(b) < 5:
        return "under5"
    b = b[:5]
    if min(gaps(b)) < 15000:
        return "tiny"
    if any(abs(a[0] - b[0]) <= 3000 for a in others):
        return "start"
    visible = [tuple(t for t in a if t <= b[4]) for a in others if a[0] <= b[4]]
    visible = [a for a in visible if a and a[-1] >= b[0] - 150000]
    if any(abs(t - b[0]) <= 150000 for a in visible for t in a):
        return "busy"
    if any(abs(t - u) < 3000 for a in visible for t in a for u in b):
        return "collision"
    new = [a for a in visible if a[0] > b[0] + 150000]
    if not new:
        return "U"
    a = min(new, key=lambda v: v[0])
    if a[0] > b[4] - 150000:
        return "late"
    if len(a) < 2 or min(gaps(a)) < 15000:
        return "short"
    if min(abs(a[0] - t) for t in b) < 20000:
        return "margin"
    for lag in {x - y for x in a for y in b if x > y}:
        if sum(any(abs(x - y - lag) < 5000 for y in b) for x in a) >= 3:
            return "echo"
    return "E"


def solve(costs, left, right, mode):
    if not costs:
        return []
    val = {
        edge: (
            d
            if mode == "near"
            else (left[edge[0]] - right[edge[1]]) * (1 if mode == "lo" else -1)
        )
        for edge, d in costs.items()
    }
    bonus = (len(left) + 1) * (2 * max(map(abs, val.values())) + 1)
    matrix = np.zeros((len(left), len(left) + len(right)), dtype=np.int64)
    matrix[:, : len(right)] = 1
    for edge, x in val.items():
        matrix[edge] = x - bonus
    ii, jj = linear_sum_assignment(matrix)
    return [(int(i), int(j)) for i, j in zip(ii, jj, strict=True) if j < len(right)]


def distance(a, b):
    if not 2000000 <= abs(a[0] - b[0]) <= 120000000 or min(a[4], b[4]) >= max(
        a[0], b[0]
    ):
        return None
    pairs = list(zip(gaps(a[:5]), gaps(b[:5]), strict=True))
    if any(5 * max(x, y) > 6 * min(x, y) for x, y in pairs):
        return None
    return round(1e6 * sum(abs(math.log(x / y)) for x, y in pairs))


def arms(rows, mode):
    group = {}
    counts = Counter(rows=len(rows))
    for i, b in rows.items():
        others = [a for j, a in rows.items() if i != j]
        arm = screen(b, others)
        if arm not in ("U", "E"):
            counts[arm] += 1
            continue
        if (
            mode == "six"
            and len(b) > 5
            and any(abs(t - b[5]) < 3000 for a in others for t in a)
        ):
            counts["ambiguous"] += 1
            continue
        group[i] = arm
        if mode == "main" and arm == "U" and any(b[4] < a[0] <= b[-1] for a in others):
            counts["move"] += 1
    if mode == "shift":
        order = sorted(group, key=lambda i: (rows[i][0], i))
        prev = {i: group[order[j - 1]] for j, i in enumerate(order)}
        counts["changed"] = sum(prev[i] != group[i] for i in order)
        group = prev
    for i, x in group.items():
        counts[x] += 1
        counts[x + "6"] += int(len(rows[i]) >= 6)
    return group, counts


def graph(rows, group):
    left, right = (
        sorted(i for i, a in group.items() if a == arm) for arm in ("E", "U")
    )
    activity = {
        i: min(2, sum(0 < rows[i][0] - t[0] <= 10000000 for t in rows.values()))
        for i in group
    }
    costs = {}
    for x, i in enumerate(left):
        for y, j in enumerate(right):
            if (
                activity[i] == activity[j]
                and (d := distance(rows[i], rows[j])) is not None
            ):
                costs[x, y] = d
    return left, right, costs


def analyse(rows, mode):
    group, c = arms(rows, mode)
    left, right, costs = graph(rows, group)
    c.update(
        edges=len(costs),
        withE=len({i for i, j in costs}),
        withU=len({j for i, j in costs}),
    )
    bits = [[int(len(rows[i]) >= 6) for i in side] for side in (left, right)]
    examples = {}
    for how in ["near", "lo", "hi"]:
        pick = solve(costs, *bits, how)
        examples[how] = [(left[i], right[j], bits[0][i], bits[1][j]) for i, j in pick]
        net = [x - y for i, j, x, y in examples[how]]
        if how == "near":
            c.update(
                n=len(pick), win=net.count(1), loss=net.count(-1), tie=net.count(0)
            )
        if len(net) != c["n"]:
            raise ValueError("matching size")
        c[how] = sum(net)
    for key in ["E", "U"]:
        c["miss" + key] = c[key] - c["n"]
    return c, examples


def combine(cs):
    total = Counter()
    for c in cs:
        total.update(c)
    return total


def point(c, k):
    return 100 * c[k] / c["n"] if c["n"] else None


def fmt(c):
    return (
        " ".join(f"{point(c, k):+.3f}" for k in ("lo", "near", "hi"))
        if c["n"]
        else "NA NA NA"
    )


def lead(n, groups, low, guards, sham):
    return (
        n >= 20
        and groups >= 3
        and low is not None
        and low >= 5
        and all(g is not None and g > 0 for g in guards)
        and sham is not None
        and low > sham
    )


def report(label, files, detail=False):
    remote_panel = label == "S62R"
    cluster = blocks(files) if remote_panel else dict.fromkeys(files, "birth")
    guards = []
    for mode in ["main", "six", "shift"] + (["w04"] if remote_panel else []):
        pool = dedup(files) if mode == "w04" else files
        results = {f: analyse(rows, mode) for f, rows in pool.items()}
        by = {f: c for f, (c, v) in results.items()}
        total = combine(by.values())
        print(label, mode, "counts", dict(sorted(total.items())))
        print("bounds pp LO NEAR HI", fmt(total))
        if mode == "main":
            main = total
            print(
                "file block date rows E E6 U U6 moved edges withE withU pairs win loss tie minNet nearNet maxNet"
            )
            for f, c in by.items():
                print(
                    f,
                    cluster[f],
                    DATES.get(f, "?") if remote_panel else "2023-07-08",
                    *(
                        c[k]
                        for k in [
                            "rows",
                            "E",
                            "E6",
                            "U",
                            "U6",
                            "move",
                            "edges",
                            "withE",
                            "withU",
                            "n",
                            "win",
                            "loss",
                            "tie",
                            "lo",
                            "near",
                            "hi",
                        ]
                    ),
                )
            for direction in (-1, 1):
                print(
                    "reference example (file,E-line,U-line,labels) sign",
                    direction,
                    next(
                        (
                            (f, *e)
                            for f, (c, p) in results.items()
                            for e in p["near"]
                            if e[2] - e[3] == direction
                        ),
                        "none",
                    ),
                )
            if remote_panel:
                dated = combine(c for f, c in by.items() if f in DATES)
                print("known dates only pairs", dated["n"], fmt(dated))
            keys = cluster if remote_panel else {f: f for f in files}
            supported = 0
            print("unit pairs bounds-pp | remaining pairs bounds-pp")
            for unit in sorted(set(keys.values())):
                one = combine(c for f, c in by.items() if keys[f] == unit)
                rest = combine(c for f, c in by.items() if keys[f] != unit)
                print(unit, one["n"], fmt(one), "|", rest["n"], fmt(rest))
                supported += int(one["n"] > 0)
                guards.append(point(rest, "lo"))
            print(
                "units with pairs",
                supported,
                "(segments of one encounter)"
                if not remote_panel
                else "(provisional blocks)",
            )
            for delta in [0, total["move"]]:
                print(
                    "raw E6/E and U6/U after moving",
                    delta,
                    str(total["E6"] + delta) + "/" + str(total["E"] + delta),
                    str(total["U6"] - delta) + "/" + str(total["U"] - delta),
                )
        elif mode == "shift":
            sham = point(total, "hi")
        else:
            guards.append(point(total, "lo"))
        if detail:
            for f, (_, p) in results.items():
                for how, items in p.items():
                    for item in items:
                        print("match", label, mode, f, how, *item)
    return lead(
        main["n"], supported if remote_panel else 3, point(main, "lo"), guards, sham
    )


if __name__ == "__main__":
    passed = []
    for name, files in [("S62R", remote(sys.argv[1])), ("S05", birth(sys.argv[2]))]:
        passed.append(report(name, files, "--detail" in sys.argv[3:]))
    print("candidate" if all(passed) else "no cross-panel lead")
