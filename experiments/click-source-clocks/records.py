"""Inputs and support for the paired coda check. No fitting on call credits."""

import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LINK_FILE = HERE.parents[1] / "tools/coda-pairs.csv"
LINK_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
EPS = 1e-9
WEAR = {
    "119a": (697, 33363),
    "119b": (0, 31572),
    "078a": (0, 35538),
    "078b": (642, 18930),
    "078c": (0, 16346),
    "090a": (0, 36851),
    "090b": (0, 32423),
    "091a": (0, 31504),
    "091b": (5373, 29500),
}


def full(tag):
    return ("sw14_" if tag[:3] == "119" else "sw15_") + tag


def verify(root):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Original mismatch for {name}")


def verify_links():
    raw = LINK_FILE.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != LINK_SHA:
        raise ValueError("Check tools/coda-pairs.csv against the recorded revision")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def intervals(row):
    return np.array(
        [float(row.get(f"ICI{k}") or 0) for k in range(1, min(41, int(row["nClicks"])))]
    )


def key(row):
    return row["REC"], float(row["TsTo"]), int(row["nClicks"])


def credit(row):
    return None if not row["Focal"] else int(float(row["Focal"]))


def matches_original(row, originals):
    gaps = intervals(row)
    found = [r for r in originals[key(row)] if np.max(abs(intervals(r) - gaps)) <= 1e-6 + EPS]
    return len(found) == 1 and (found[0]["Whale"] == "1") == credit(row)


def support(tag, start, end):
    lo, hi = WEAR[tag]
    ok = (start >= lo + 20 - EPS) & (end <= hi - 20 + EPS)
    if tag == "091a":
        ok &= (end < 6432 - 60 - EPS) | (start > 6432 + 60 + EPS)
    return ok


def continuous(tag, t):
    """Elapsed seconds for comparisons, never for indexing the 091a sensor."""
    return t + 11.23 * (t > 6432) if tag == "091a" else t


@dataclass
class Call:
    lines: tuple
    times: tuple
    side: int | None


def calls(root):
    verify_links()
    links = [r for r in rows(LINK_FILE) if r["table"] == "S19A"]
    s19 = dict(enumerate(rows(root / "retagged.csv"), 2))
    s01 = defaultdict(list)
    for r in rows(root / "sperm-whale-dialogues.csv"):
        s01[key(r)].append(r)

    times, stream = {}, defaultdict(list)
    for i, r in s19.items():
        gaps = intervals(r)
        times[i] = float(r["TsTo"]) + np.r_[0.0, gaps[gaps > 0].cumsum()]
        stream[r["Tag"][2:]].extend((t, i) for t in times[i])
    conflicts, marks = set(), {}
    for tag, seq in stream.items():
        seq.sort()
        marks[tag] = np.array([t for t, _ in seq])
        for (t, i), (u, j) in itertools.pairwise(seq):
            if i != j and u - t <= 0.002 + EPS:
                conflicts.update((i, j))

    names = [(int(r["line"]), int(r["other_line"])) for r in links]
    degree = Counter(i for ids in names for i in ids)
    groups = {i: {i} for i in degree}
    for i, j in names:
        merged = groups[i] | groups[j]
        for k in merged:
            groups[k] = merged
    print(
        "S19A links",
        len(links),
        "distinct rows",
        len(degree),
        "component sizes",
        sorted(Counter(map(len, {frozenset(c) for c in groups.values()})).items()),
    )
    raw, cuts, available = defaultdict(Counter), defaultdict(Counter), {}
    for r, ids in zip(links, names):
        v = [s19[i] for i in ids]
        tags = tuple(x["Tag"][2:] for x in v)
        if tags != (r["tag"][2:], r["other_tag"][2:]):
            raise ValueError(ids)
        pair = tags[0] + tags[1][-1]
        cred = [credit(row) for row in v]
        raw[pair]["".join("-" if x is None else str(x) for x in cred)] += 1
        tally = cuts[pair]
        a, b = (times[i] for i in ids)
        clean = (
            3 <= len(a) == len(b) <= 41
            and all(int(x["nClicks"]) == len(a) for x in v)
            and min(np.diff(a).min(), np.diff(b).min()) >= 0.015 - EPS
            and np.max(abs(np.diff(a) - np.diff(b))) <= 0.002 + EPS
            and np.ptp(a - b) <= 0.005 + EPS
        )
        if any(degree[i] > 1 for i in ids) or int(r["part"]):
            tally["ambiguous"] += 1
        elif pair.startswith("133"):
            tally["inventory"] += 1
        elif not clean:
            tally["gaps"] += 1
        elif conflicts.intersection(ids):
            tally["shared"] += 1
        elif not all(support(tag, t[0], t[-1]) for tag, t in zip(tags, (a, b))):
            tally["wear"] += 1
        else:
            side = None
            if set(cred) != {0, 1}:
                tally["credit"] += 1
            elif not all(matches_original(row, s01) for row in v):
                tally["transcription"] += 1
            else:
                side = cred.index(1)
                tally["kept"] += 1
            available.setdefault(tags, []).append(Call(ids, (a, b), side))
    print(
        "pair raw flags 00/01/10/11/0-/1- | drops ambiguous inventory gaps shared wear credit transcription | kept"
    )
    for p in sorted(raw):
        print(
            p,
            *(raw[p][k] for k in ("00", "01", "10", "11", "0-", "1-")),
            "|",
            *(
                cuts[p][k]
                for k in (
                    "ambiguous",
                    "inventory",
                    "gaps",
                    "shared",
                    "wear",
                    "credit",
                    "transcription",
                )
            ),
            "|",
            cuts[p]["kept"],
        )
        assert raw[p].total() == cuts[p].total()
    return available, marks


def regular(root):
    wanted = {('"' + full(t) + '"').encode(): t for t in WEAR}
    out = defaultdict(list)
    with (root / "clall.txt").open("rb") as f:
        if next(f).split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("Unexpected clall columns")
        for line in f:
            if b'"sw1' not in line:
                continue
            _, t, name, _ = line.split()
            if name in wanted:
                out[wanted[name]].append(float(t))
    for tag in WEAR:
        t = np.unique(out[tag])
        if tag == "091a":
            t = np.r_[t[t < 6432 - EPS], t[t > 6443.23 + EPS] - 11.23]
        yield tag, t


def windows(tag, t, marks, n):
    """All eight-mark windows, or disjoint blocks of 48, then exclusion."""
    gaps = np.diff(t)
    cut = (gaps < 0.25 - EPS) | (gaps > 1.5 + EPS)
    if tag == "091a":
        cut |= (t[:-1] < 6432) & (t[1:] > 6432)
    chunks = [
        np.lib.stride_tricks.sliding_window_view(x, n)[:: 1 if n == 8 else n]
        for x in np.split(t, np.flatnonzero(cut) + 1)
        if len(x) >= n
    ]
    if not chunks:
        return np.empty((0, n))
    a = np.vstack(chunks)
    left, right = a[:, 0], a[:, -1]
    clean = np.searchsorted(marks, left - 60 - EPS) == np.searchsorted(
        marks, right + 60 + EPS, side="right"
    )
    return a[clean & support(tag, left, right)]
