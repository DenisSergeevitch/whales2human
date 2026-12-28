"""Retrospective count of opportunities on S06. No cross-tag clock joins."""
import argparse
import ast
import csv
import datetime as dt
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.io import loadmat

SKIPS = {"sw15_091a": 6432, "sw15_078c": 16346}
W02 = {"106", "114", "119", "061", "078", "085", "090"}
FUNNEL = "visits history shallow clear stable eligible".split()
SCORES = "windows hits unique early late strict_unique first first_strict".split()


def pinned_text(path, digest):
    raw = path.read_text(encoding="utf8")
    if hashlib.sha256(raw.encode()).hexdigest() != digest:
        raise ValueError(path)
    return raw


def check(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path)


def date(tag):
    return dt.datetime.strptime(tag[2:8], "%y_%j").date()


def metadata(root):
    labels = root / "experiments/behaviour-labels"
    manifest = pinned_text(labels / "inputs.sha256",
                           "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f")
    bounds = pinned_text(labels / "deployments.csv",
                         "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    reader = pinned_text(root / "tools/s06.py",
                         "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225")
    tables = {node.targets[0].id: ast.literal_eval(node.value)
              for node in ast.parse(reader).body if isinstance(node, ast.Assign)
              and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("FAULTS", "END")}
    wear = {}
    for r in csv.DictReader(bounds.splitlines()):
        tag = r["tag"]
        off = int(r["off_whale_s"])
        wear[tag] = (int(r["on_whale_s"])+30, min(off, tables["END"].get(tag, off))-30)
    files = {n[:9]: (n, h) for h, n in map(str.split, manifest.splitlines())}
    assert len(files) == 27 and files.keys() == wear.keys()
    return files, wear, tables["FAULTS"]


def seconds(path, tag, wear, faults):
    data = loadmat(path, variable_names=["fs", "p"], squeeze_me=True)
    p = np.asarray(data["p"], dtype=float)
    fs = float(data["fs"])
    t = np.arange(len(p)) / fs
    starts = np.ceil(np.arange(int(len(p) / fs)+1)*fs).astype(int)
    a, b = wear[tag]
    worn = (t[starts[:-1]] >= a) & (t[starts[1:]-1] <= b)
    for lo, hi in faults.get(tag, []):
        p[(t >= lo-1) & (t <= hi+1)] = np.nan
    p[~np.isfinite(p)] = np.nan
    y = np.full(len(worn), np.nan)
    width = np.diff(starts)
    for n in np.unique(width):
        use = worn & (width == n)
        y[use] = np.median(p[starts[:-1][use, None] + np.arange(n)], axis=1)
    if tag in SKIPS:
        y[SKIPS[tag]] = np.nan
    return y, int(worn.sum())


def runs(mask):
    bounds = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return bounds.reshape(-1, 2)


@dataclass
class Visit:
    tag: str
    start: int
    left: bool
    stage: int
    times: np.ndarray
    signal: int | None

    def summary(self):
        c = Counter(FUNNEL[:self.stage])
        c["windows"] = len(self.times)
        if self.signal is not None and len(self.times):
            lag = self.signal - self.times
            c["hits"] = int((lag <= 10).sum())
            c["unique"] = int(c["hits"] > 0)
            c["early"] = int((lag <= 3).sum())
            c["late"] = c["hits"] - c["early"]
            c["strict_unique"] = int(c["late"] > 0)
            c["first"] = int(lag[0] <= 10)
            c["first_strict"] = int(4 <= lag[0] <= 10)
        return c


def evaluate(tag, y, start, stop, end, left):
    # All slice bounds use zero-based bins. Decisions are labeled by bin end.
    d = y[start:stop]
    triplets = windows(np.diff(d), 3)
    cross = np.flatnonzero(((d[3:]-d[:-3]) >= 1.5) & (triplets.min(axis=1) >= .2))
    u = int(start + cross[0] + 4) if cross.size else None
    times = np.arange(start+60, stop+1)
    v = Visit(tag, start, left, 1, times, u)
    if not len(times):
        return v
    shallow = windows(d, 60).max(axis=1) <= 5
    quiet = np.ptp(windows(d, 10)[50:], axis=1) <= 1
    keep = np.ones_like(times, dtype=bool)
    for test in (True, shallow, True if u is None else times < u, quiet, times+10 <= end):
        keep &= test
        if not keep.any():
            break
        v.stage += 1
    v.times = times[keep]
    return v


def visits(tag, y):
    for a, b in runs(np.isfinite(y)):
        deep = [a+i+5 for i, j in runs(y[a:b] > 10) if j-i >= 5]
        reset = a
        for i, j in runs(y[a:b] <= 5):
            if j-i < 5 or a+i < reset:
                continue
            start = a+i
            left = not deep or deep[0] > start
            reset = next((v for v in deep if v > start), b)
            yield evaluate(tag, y, start, reset, b, left)


def total(group):
    c = Counter()
    for v in group:
        c.update(v.summary())
    return c


def report(label, group, keys):
    c = total(group)
    ratio = f"{c['hits']/c['unique']:.4f}" if c["unique"] else "-"
    print(label, *(c[k] for k in keys), ratio)
    return None if not c["unique"] else c["hits"] >= 2*c["unique"]


def duplicate_check(group):
    one = [(v.tag, v.start, t, v.signal) for v in group for t in v.times]
    def count(rows):
        hits = [(tag, start, u) for tag, start, t, u in rows if u is not None and u <= t+10]
        return len(rows), len(hits), len({r[:2] for r in rows}), len(set(hits))
    raw, hits, n, unique = count(one)
    assert count(one + one) == (2*raw, 2*hits, n, unique)
    c = total(group)
    assert (raw, hits, n, unique) == tuple(c[k] for k in ("windows", "hits", "eligible", "unique"))


def control():
    y = np.r_[np.zeros(65), .6*np.arange(1, 31)]
    v, = visits("flat", y)
    assert v.signal == 68 and v.times.tolist() == list(range(60, 67))
    duplicate_check([v])
    y[40] = np.nan
    assert not total(visits("masked", y))["eligible"]


def groups(root, tags):
    names = pinned_text(root / "experiments/tag-names/names.txt",
                        "aa088902cd98251b018f4a6e6162dda44c80771527352b36bd1c3e003a1692b3")
    ids = {t: t for t in tags}
    for line in names.splitlines():
        if line.startswith("sw"):
            t, _, wearer, _, status, candidate = line.split()[:6]
            if wearer.isdigit():
                ids[t] = wearer
            elif status == "NAMED":
                ids[t] = candidate
    blocks = {}
    days = sorted({date(t) for t in tags})
    for i, d in enumerate(days):
        if not i or (d-days[i-1]).days > 3:
            label = str(d)
        blocks[d] = label
    assert len(days) == 14 and len(set(blocks.values())) == 11
    return {t: blocks[date(t)] for t in tags}, ids


def audit(root, folders):
    files, wear, faults = metadata(root)
    all_visits = []
    print("tag date full worn valid segments", *FUNNEL, *SCORES, "ratio")
    for tag, (name, digest) in sorted(files.items()):
        path, = [d / name for d in folders if (d / name).exists()]
        check(path, digest)
        y, worn = seconds(path, tag, wear, faults)
        valid = np.isfinite(y)
        prefix = f"{tag} {date(tag)} {len(y)} {worn} {int(valid.sum())} {len(runs(valid))}"
        rows = list(visits(tag, y))
        report(prefix, rows, FUNNEL + SCORES)
        all_visits.extend(rows)
    duplicate_check(all_visits)
    print("\nscope", *FUNNEL, *SCORES, "ratio")
    tests = [report("all", all_visits, FUNNEL + SCORES)]
    for label, mask in (("W02", lambda v: v.tag[5:8] in W02),
                        ("remaining", lambda v: v.tag[5:8] not in W02),
                        ("no-young", lambda v: v.tag[-4:] not in ("115a", "133b")),
                        ("known-entry", lambda v: not v.left)):
        report(label, [v for v in all_visits if mask(v)], FUNNEL + SCORES)
    c = total(all_visits)
    print("right-censored visits lost", c["stable"] - c["eligible"])
    hist = Counter(v.summary()["hits"] for v in all_visits if len(v.times))
    print("positive windows per eligible visit", sorted(hist.items()))
    for axis, bins in zip(("block", "possible-wearer"), groups(root, files)):
        print("\ndrop-" + axis, "eligible", *SCORES, "ratio")
        for k in sorted(set(bins.values())):
            omit = sorted(t for t in bins if bins[t] == k)
            kept = [v for v in all_visits if v.tag not in omit]
            tests.append(report(k, kept, ["eligible"] + SCORES))
            print("  omitted", ",".join(omit))
    print("controls flat, masked and duplicate passed")
    print("ABSTAIN" if None in tests else "PASS" if all(tests) else "FAIL")
    return list(files), [(v.tag, int(v.times[0])) for v in all_visits if len(v.times)]


def availability(root, paths, tags, decisions):
    keys = {"sw" + t[-4:]: t for t in tags}
    assert len(keys) == 27
    inputs = (root / "experiments/inputs.sha256").read_text().splitlines()
    tables = []
    print("\nlisting only, earliest eligible decisions")
    print("source tags_with_rows missing_tags present missing withheld listed unlisted")
    for source, path, key in zip(("S01", "S19A"), paths,
                                  ("S01/sperm-whale-dialogues.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv")):
        digest, = [line.split()[0] for line in inputs if line.endswith(" " + key)]
        check(path, digest)
        marks = defaultdict(set)
        with path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                rec = row["REC"][:6]
                if source == "S19A":
                    assert row["Tag"] == rec
                tag = keys[rec]
                bucket = marks[tag]
                if row["TsTo"]:
                    t = Decimal(row["TsTo"])
                    if t.is_finite():
                        if tag == "sw16_133a" and source == "S01":
                            t -= Decimal("7446.3355")
                        bucket.add(t)
        flags = []
        for tag, t in decisions:
            if tag not in marks:
                flag = "missing"
            elif tag == "sw15_078c" and t >= 16346:
                flag = "withheld"
            else:
                flag = "listed" if any(t-60 <= p < t for p in marks[tag]) else "unlisted"
            flags.append(flag)
        c = Counter(flags)
        print(source, len(marks), len(tags)-len(marks), len(flags)-c["missing"],
              c["missing"], c["withheld"], c["listed"], c["unlisted"])
        tables.append(flags)
    print("S01 S19A decisions")
    for (x, y), n in sorted(Counter(zip(*tables)).items()):
        print(x, y, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="repository root with pinned tables")
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retag", type=Path)
    parser.add_argument("folders", nargs="+", type=Path, help="folders with S06 originals")
    opt = parser.parse_args()
    control()
    tags, decisions = audit(opt.root, opt.folders)
    availability(opt.root, (opt.dialogues, opt.retag), tags, decisions)
