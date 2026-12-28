"""Audit T-339 using native minutes. No fitting, shifting or resampling."""
import csv
import gzip
import hashlib
import itertools
import math
import runpy
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = ("199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
          "244a 245a", "254a 255b 255c 255d", "259a 259b")
M = 60_000
EARLY = "Manuscript_mtab_etab.Rd"
LATE = "Supplementary_data.Rdata"
EVENTS = ROOT / "dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz"
PATCH = ROOT / "buzz-key/reference.csv"
HASH = {
    EARLY: "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    LATE: "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    EVENTS.name: "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    PATCH.name: "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61",
}


def inputs(folder):
    for path in (folder / EARLY, folder / LATE, PATCH, EVENTS):
        if hashlib.sha256(path.read_bytes()).hexdigest() != HASH[path.name]:
            raise ValueError(f"Unexpected digest for {path.name}")
    reader = runpy.run_path(str(ROOT / "dc-blackfish-audit/check.py"))
    for path in (folder / EARLY, folder / LATE):
        ws = reader["PureRdaReader"](path.read_bytes()).read_workspace()
        columns, _ = reader["r_df_to_cols"](ws["mtab"])
        old = path.name == EARLY
        base = [v == "Baseline" for v in columns["Session"]] if old else ws["fitBool_baseline"].val
        yield old, columns, base


def ms(x):
    return round(float(x) * 1000)


@dataclass
class Minute:
    row: int
    time: int
    depth: float
    base: bool
    count: float
    old: bool
    repair: bool
    omit: bool = False
    events: list = field(default_factory=list)

    def flag(self, mode):
        if self.repair and mode not in ("original", "drop"):
            return 1
        return int(self.count > 0) if math.isfinite(self.count) else None

    def available(self, mode):
        return self.base and not (self.omit and mode == "drop")

    def matched(self):
        return len(self.events) == self.count if self.old else bool(self.events)


def load(folder):
    workspaces = list(inputs(folder))
    with PATCH.open() as f:
        adds = {i: r["deployment"] for r in csv.DictReader(f) if int(r["add_starts_per_row"])
                for i in range(int(r["first_row"]), int(r["last_row"]) + 1)}
    tags = {k: [] for k in " ".join(GROUPS).split()}
    origins = {}
    for old, c, base in workspaces:
        for i, name in enumerate(c["Tag_ID" if old else "ind"]):
            k = name[-4:]
            if k not in tags:
                continue
            t = ms(c["Start_UTC" if old else "datetime"][i])
            if old:
                offset = t - ms(c["sfromtot"][i])
                assert origins.setdefault(k, offset) == offset
            n = c["nBUZZ" if old else "BUZZ_pres"][i]
            repair = not old and i + 1 in adds
            if repair:
                assert name == adds[i + 1] and n == 0
            tags[k].append(Minute(i + 1, t, c["depth_first"][i], base[i] == 1,
                                  math.nan if n is None else n, old, repair))
    assert sum(m.repair for rows in tags.values() for m in rows) == len(adds) == 257
    for k, rows in tags.items():
        rows.sort(key=lambda r: r.time)
        assert rows and all(y.time - x.time == M for x, y in itertools.pairwise(rows))
        for down, part in itertools.groupby(rows, lambda r: not r.depth < 15):
            dive = list(part)
            if down and sum(r.repair for r in dive) >= 5:
                for r in dive:
                    r.omit = True
        print("tag", k, len(rows), "added", sum(r.repair for r in rows),
              "affected dive", sum(r.omit for r in rows),
              "removed baseline", sum(r.base and r.omit for r in rows))

    counts = Counter()
    with gzip.open(EVENTS, "rt") as f:
        for line, event in enumerate(csv.DictReader(f), 2):
            k = event["ind"][-4:]
            if k not in tags or event["label"] != "BUZZ":
                continue
            rows = tags[k]
            stamp = event["sfromtot" if k in origins else "GMTtime"]
            if stamp in ("", "NA") or not math.isfinite(float(stamp)):
                counts["no start"] += 1
                continue
            start = origins.get(k, 0) + ms(stamp)
            i = (start - rows[0].time) // M
            if not 0 <= i < len(rows):
                counts["outside"] += 1
                continue
            d = event["duration"]
            dur = ms(d) if d not in ("", "NA") and math.isfinite(float(d)) else 0
            counts["linked"] += 1
            rows[i].events.append((start, start + dur if dur > 0 else None, line))
    print("events", dict(counts))
    return tags


def margins(a, b):
    if not (a.matched() and b.matched()) or any(e is None for _, e, _ in a.events):
        return None
    ends = [e for _, e, _ in a.events]
    first = min(t for t, _, _ in b.events)
    return first - max(ends), b.time - max(ends), first - min(ends)


def collect(tags, mode):
    groups = {}
    for group in GROUPS:
        loss, follow = Counter(), Counter()
        rows = []
        for a, b in itertools.permutations(group.split(), 2):
            if b == "255d" or (mode == "depth" and a == "255d"):
                continue
            src, dst = tags[a], tags[b]
            for i, target in enumerate(dst):
                if i < 2:
                    loss["history"] += 1
                    continue
                prev, last = dst[i-2:i]
                h, l, y = (r.flag(mode) for r in (prev, last, target))
                j = (target.time - src[0].time) // M - 1 - (mode == "earlier")
                cue = src[j] if 0 <= j < len(src) else None
                x = cue.flag(mode) if cue else None
                if None in (h, l) or not all(math.isfinite(r.depth) for r in (last, target)):
                    loss["B"] += 1
                    continue
                if y is None:
                    loss["B"] += 1
                if cue is None or x is None or (mode == "depth" and not math.isfinite(cue.depth)):
                    if y is not None:
                        loss["no A" if cue is None else "unknown A"] += 1
                    continue
                ready = all(r.available(mode) for r in (prev, last, cue))
                if ready:
                    follow[x, y is not None and target.available(mode)] += 1
                if y is None:
                    continue
                if not ready or not target.available(mode):
                    loss["baseline"] += 1
                    continue
                step = target.depth - last.depth
                key = (a, b, h, l, target.depth >= 20, (step > 10) - (step < -10))
                if mode == "depth":
                    key += (cue.depth >= 20,)
                rows.append((key, x, y, cue, target))
        marked = sum(r[1] for r in rows)
        keep = len(rows) >= 100 and min(marked, len(rows) - marked) >= 10
        print(group, "eligible", len(rows), "A+", marked, "excluded", dict(loss),
              "follow", dict(follow), "keep", keep)
        if keep:
            groups[group[:3]] = rows
    return groups


def score(rows, examples=False):
    sizes = defaultdict(Counter)
    for key, x, y, a, b in rows:
        sizes[key][x] += 1
    weight = sum(c[0] * c[1] / c.total() for c in sizes.values())
    if not weight:
        raise ValueError("No mixed stratum")
    numerator = 0.
    joint = {}
    for key, x, y, a, b in rows:
        c = sizes[key]
        unit = c[1-x] / c.total()
        numerator += (1 if x else -1) * unit * y
        if x and y:
            m = margins(a, b)
            joint[key[:2], a.row, b.row] = (m, unit)
            if examples and (not m or m[1] <= 0):
                print("case", *key[:2], a.row, b.row, m,
                      "event lines", [e[2] for e in a.events], [e[2] for e in b.events])
    result = {}
    for d in (0, 5000, 15000):
        for i, name in enumerate(("order", "issue", "earliest")):
            before = [w for m, w in joint.values() if m and m[i] < -d]
            possible = [w for m, w in joint.values() if not m or m[i] <= d]
            result[name, d] = (len(before), len(possible),
                               100 * (numerator - sum(possible)) / weight,
                               100 * (numerator - sum(before)) / weight)
    return 100 * numerator / weight, joint, result


def report(label, rows, examples=False):
    rd, joint, bounds = score(rows, examples)
    unknown = sum(m is None for m, _ in joint.values())
    print(label, "N", len(rows), "targets", len({(k[1], b.row) for k, _, _, _, b in rows}),
          "A+", sum(x for _, x, _, _, _ in rows), "both+", len(joint),
          "unmapped", unknown, "RD pp", f"{rd:.6f}")
    if examples:
        print("A,B flags", dict(Counter((x, y) for _, x, y, _, _ in rows)))
        for tag, idx in (("A", 3), ("B", 4)):
            sizes = [len(r[idx].events) for r in rows if r[1] and r[2]]
            print(tag, "listed starts with multiplicity", sum(sizes), "multi", sum(n > 1 for n in sizes))
    for d in (0, 5000, 15000):
        edge = sum(b.time - a.time - M < d for _, _, _, a, b in rows)
        print(f"  D={d//1000} edge={edge}", end="")
        for name in ("order", "issue", "earliest"):
            n, p, low, high = bounds[name, d]
            print(f"  {name} {n}..{p} [{low:.5f},{high:.5f}]", end="")
        print()
    return rd, len(joint)


def main(folder):
    tags = load(folder)
    for mode in ("original", "repair", "drop", "depth", "earlier"):
        print("\n", mode)
        groups = collect(tags, mode)
        pooled = sum(groups.values(), [])
        rd, n = report("all", pooled, mode == "repair")
        if mode == "original":
            assert (len(pooled), n, round(rd, 2)) == (11795, 881, 2.65)
        for group, rows in groups.items():
            report(group, rows)
        if mode == "repair":
            report("omit 254a", [r for r in pooled if "254a" not in r[0][:2]])
            for group in groups:
                report("omit " + group, sum((v for g, v in groups.items() if g != group), []))


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without -O")
    main(Path(sys.argv[1]))
