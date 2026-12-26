"""Reconstruct the #3372 sample using both archived T-429 readers."""
import ast
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import file_digest, sha256
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


PINS = {
    "heard_call.py": "66957ed5989a64a1634e6f896cb9807b5195ffb9b44ee955aba3b04e8d280c80",
    "stillness.py": "d7b54667808defb25649016fb7e04246e579f5880240de8f942400812cc403fa",
    "stillness_check.py": "29667fac7914fb970298d0a221cbbdc8432fbf9bf594c5a345cdc12f7f057159",
    "heard-call.sha256": "04588b69b4dbf1d97138bc87ae0659b9fa3cd0aaf76a6f2285dad32ffb6f58e3",
    "behaviour-labels/deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "../tools/s06.py": "7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139",
}
EXPECTED = "e959f52b593563e549fa7ab1237ea26aa5fe482d067be80f3a985e7a8231366c"
UNIT = 10**16  # exact decimal lattice for printed gaps


def verify(path, digest):
    with path.open("rb") as fp:
        if file_digest(fp, "sha256").hexdigest() != digest:
            raise ValueError(f"Version mismatch: {path.name}")


def two_readers(root, table):
    import stillness as first
    import stillness_check as second

    tags, spent, _ = first.read(root)
    groups = first.linked(tags)
    assert len(tags) == 22 and len(set(groups.values())) == 7
    a, done = {}, defaultdict(list)
    for label in ("fresh", "rest"):
        for entry in first.select(tags, spent, label, done=done if label == "rest" else None)[0]:
            a[label, entry["row"]] = tuple(entry["at"][1:])
            if label == "fresh":
                done[entry["tag"]].append(entry["s"])
    del tags, entry
    b, lines = {}, defaultdict(list)
    for i, r in table.items():
        lines[r["Tag"], float(r["TsTo"])].append(i)
    for tag in second.load(root):
        blocked = [(second.behind_lead(tag), 13)]
        for label, reach, tol, need in (("fresh", 60, .3, 3), ("rest", 300, .5, 2)):
            found = second.against_moments(tag, blocked, reach, second.MAIN, tol, need, Counter())
            for t, moments in found.items():
                i, = lines[tag.name, t]
                b[label, i] = tuple(map(second.index, moments))
            blocked.append((found, 4))
    assert a == b, "T-429 readers disagree on targets or comparator lists"
    for label, count, matched in (("fresh", 302, 1653), ("rest", 297, 1357)):
        subset = [len(a[key]) for key in a if key[0] == label]
        assert (len(subset), sum(subset)) == (count, matched)
        print("Two readers agree", label, count, "comparisons", matched)
    selection = "".join(f"{k} {i}\n" for k, i in sorted(a))
    assert sha256(selection.encode()).hexdigest() == EXPECTED
    print("Roster", EXPECTED)
    return {i for _, i in a}, groups


@dataclass(frozen=True)
class Event:
    tag: str
    date: str
    group: str
    s: D
    line: int
    bout: tuple
    n: int
    d: int
    p: int
    prefix: float


def ticks(x):
    assert int(x * UNIT) == x * UNIT
    return int(x * UNIT)


def load(root, ref):
    if not __debug__:
        raise ValueError("Assertions required")
    for file, digest in PINS.items():
        verify(ref / file, digest)
    paths = []
    for line in (ref / "heard-call.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(root / name, digest)
        if name.endswith(".mat"):
            paths.append(root / name)
    assert len(paths) == 22
    sys.path.insert(0, str(ref.resolve()))
    with (root / "S19A/retag.csv").open(encoding="utf-8-sig", newline="") as fp:
        table = dict(enumerate(csv.DictReader(fp), 2))
    with (ref / "behaviour-labels/deployments.csv").open() as fp:
        cuts = {r["tag"]: r for r in csv.DictReader(fp)}
    rules = {}
    for node in ast.parse((ref.parent / "tools/s06.py").read_text()).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            if (name := node.targets[0].id) in ("FAULTS", "END"):
                rules[name] = ast.literal_eval(node.value)

    roster, groups = two_readers(root, table)
    assert len(roster) == 599
    values, excluded = {}, Counter()
    for path in paths:
        tag, date = path.name[:9], path.name[2:8]
        local = "sw" + tag[5:]
        m = loadmat(path, variable_names=["fs", "A", "M"])
        fs = D(str(m["fs"].item()))
        assert fs == 10 or (fs == D("12.5") and local == "sw134a")
        on = D(cuts[tag]["on_whale_s"])
        off = min(D(cuts[tag]["off_whale_s"]), D(rules["END"].get(tag, 10**6)),
                  D(len(m["M"])) / fs)
        faults = [(D(str(a))-1, D(str(b))+1) for a, b in rules["FAULTS"].get(tag, ())]
        jump = {"sw091a": 6432, "sw078c": 16346}.get(local, -100)
        for i in sorted(roster):
            row = table[i]
            if row["Tag"] != local:
                continue
            n, s = int(row["nClicks"]), D(row["TsTo"])
            assert row["Focal"] == "0.0" and 3 <= n <= 41
            gaps = [D(row[f"ICI{j}"] or "NaN") for j in range(1, n)]
            if any(not x.is_finite() or x <= 0 for x in gaps):
                excluded["invalid gaps"] += 1
                continue
            # Under this frozen release the remaining screens must lose no rows.
            assert sum(gaps) <= 3 and s - 10 >= on and s + 10 < off
            assert abs(s - jump) > 10
            assert all(s + 10 < a or s - 10 > b for a, b in faults)
            raw = (int(10*s) + np.arange(-90, 91)) * float(fs/10)
            lo, hi = raw.astype(int), np.ceil(raw).astype(int)
            f = (raw - lo)[:, None]
            v = np.stack([(1-f)*m[c][lo] + f*m[c][hi] for c in ("M", "A")])
            assert np.isfinite(v).all() and (np.linalg.norm(v, axis=-1) > 0).all()
            values[Event(local, date, groups[date], s, i, (row["REC"], row["Bout"]), n,
                         ticks(sum(gaps)), ticks(min(3, (n-1)*gaps[0])),
                         float(min(3, (n-1)*sum(gaps[:-1])/(n-2))))] = v
    assert excluded == {"invalid gaps": 3} and len(values) == 596
    ordered = sorted(values, key=lambda x: (x.tag, x.s, x.line))
    pairs = [(x, y) for x, y in combinations(ordered, 2)
             if x.tag == y.tag and x.n == y.n and y.s-x.s >= 10]
    used = {z for pair in pairs for z in pair}
    calls = [x for x in ordered if x in used]
    idx = {x: i for i, x in enumerate(calls)}
    links = [(idx[x], idx[y]) for x, y in pairs]
    assert (len(calls), len(links), sum(x.bout == y.bout for x, y in pairs)) == (551, 14593, 933)
    print("Excluded 3 invalid gaps, no other screen losses, 45 without partner")
    print("551 events on 19 tags, 14593 pairs including 933 same REC and Bout")
    assert len({x.tag for x in calls}) == 19
    return calls, links, np.stack([values[x] for x in calls])


def movement(values, channel=0, shift=0):
    mid = 90 + shift + np.array([1, -1])[:, None]*np.arange(15, 76)
    a, b = values[:, channel, mid-5], values[:, channel, mid+5]
    angle = np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1), np.sum(a*b, axis=-1))
    return np.log1p(np.degrees(angle))
