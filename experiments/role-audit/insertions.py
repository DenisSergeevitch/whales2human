"""Optional candidate stress. Reuse the merged T-2015 detector and T-1647 decisions."""

import csv
import hashlib
import subprocess
import sys
from collections import Counter, defaultdict

import numpy as np

from brackets import verify
from score import HERE, ROOT, T, pins, predict
from stream import Score, check_coverage, face

POOL = "833593add40193749bd833e2e81b1515386f3ec0962c323a46a73239499f8093"
SCENARIOS = ("none", "nine", "nine_shifted", "all_shifted")


def proposals(path, ends):
    if hashlib.sha256(path.read_bytes()).hexdigest() != POOL:
        raise ValueError("check search inputs and versions")
    items = defaultdict(list)
    with path.open() as f:
        rows = list(csv.DictReader(f))
    frames = {r["record"]: int(r["frames"]) * T // 60000 for r in rows if r["review"] == "meta"}
    if any(frames[k] != v for k, v in ends.items()):
        raise ValueError("FLAC length")
    for row in rows:
        if row["record"] in ends and row["review"] != "meta":
            times = [(int(k) * T + 30000) // 60000 for k in row["samples"].split()]
            items[row["record"]].append((int(row["review"] == "y"), times))
    if (sum(y for a in items.values() for y, t in a), sum(map(len, items.values()))) != (9, 16):
        raise ValueError("candidate roster")
    return items


def prepare(path, fits, clips, ends, pool):
    with path.open("x") as out:
        for cols, mu, sd, b in fits:
            print(float(b[0]), file=out)
            coeff = {
                j: (float(m), float(s), float(v))
                for j, m, s, v in zip(cols, mu, sd, b[1:], strict=True)
                if np.isfinite(s)
            }
            for j in range(11):
                print(*coeff.get(j, (0, 1, 0)), file=out)
        for name, rows in clips.items():
            print(len(rows), len(pool[name]), ends[name], file=out)
            for row in rows:
                print(row.index, int(row.wearer), len(row.clicks), *row.clicks, file=out)
            for y, t in pool[name]:
                print(y, len(t), *t, file=out)


def parse(path, clips, pool, fits, base):
    files = list(clips)
    tables = [{} for _ in SCENARIOS]
    always = [{} for _ in SCENARIOS]
    streams = Counter()
    design = []
    with path.open() as f:
        for row in f:
            kind, *fields = row.split()
            if kind == "x":
                design.append(list(map(float, fields)))
                continue
            if kind != "m":
                raise ValueError("unexpected scan output")
            j, a, b, policy, n, nonempty, *v = map(int, fields)
            rec = files[j]
            key = (rec, tuple(i for i in (a, b) if i >= 0))
            m = len(pool[rec])
            y = sum(s for s, t in pool[rec])
            if n != (1, 3**y, 7**y, 7**m)[policy] or key in tables[policy] or len(v) != 6:
                raise ValueError("incomplete or duplicate configuration")
            streams[SCENARIOS[policy]] += n
            tables[policy][key] = (Score(*v[:3]), Score(*v[3:]))
            if not key[1]:
                always[policy][rec] = bool(nonempty)
    if tables[0] != base or any(v.keys() != base.keys() for v in tables):
        raise ValueError("C++ and Python disagree on a file or local edit")
    x = np.asarray(design)
    if not np.array_equal(predict(fits, x[:, 2:]), x[:, :2]):
        raise ValueError("probability cross-check failed")
    for guaranteed in always:
        check_coverage(clips, guaranteed)
    return tables, dict(states=len(design), streams=dict(streams))


def stress(data, work, clips, ends, fits, base):
    pins(data, "extra.sha256")
    pins(ROOT, "readers.sha256")
    subprocess.run(
        [sys.executable, "-IB", ROOT / "experiments/early-arrival/pool.py", data, work],
        check=True,
    )
    pool = proposals(work / "candidates-private.csv", ends)
    inp = work / "scan.in"
    prepare(inp, fits, clips, ends, pool)
    binary = work / "enumerate"
    subprocess.run(
        ["c++", "-std=c++17", "-O2", HERE / "insertions.cpp", "-o", binary], check=True
    )
    path = work / "scan.out"
    with inp.open() as f, path.open("x") as out:
        subprocess.run([binary], stdin=f, stdout=out, check=True)
    tables, result = parse(path, clips, pool, fits, base)
    for name, table in zip(SCENARIOS[1:], tables[1:], strict=True):
        result[name] = verify(*face(clips, table), name)
    pins(data, "extra.sha256")
    pins(ROOT, "readers.sha256")
    return result
