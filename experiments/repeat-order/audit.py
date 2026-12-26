"""Reconstruct T-1280 and locate B's prior coda relative to A's pair."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import repeat_dose as parent
import exchange_core as core

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ORDER = ("before", "between", "after", "overlap")


@dataclass(frozen=True)
class Mark:
    line: int
    role: str
    bout: str
    kind: str
    start: float
    end: float
    gaps: tuple


@dataclass
class Case:
    tag: str
    w: Mark
    v: Mark
    u: Mark
    x: Mark
    controls: list
    order: str
    same_bout: bool
    adjacent: bool

    @property
    def repeat(self):
        return int(self.w.kind == self.v.kind)

    @property
    def match(self):
        return int(self.x.kind == self.v.kind)


def read(path, complete=False):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("S19A checksum mismatch")
    streams = defaultdict(list)
    counts = Counter()
    for i, row in enumerate(csv.DictReader(raw.decode().splitlines()), 2):
        tag, rec = row["Tag"], row["REC"]
        if tag not in core.DEV + core.LATER:
            counts["other view"] += 1
            continue
        if complete and int(row["nClicks"]) > 41:
            counts["truncated"] += 1
            continue
        start = float(row["TsTo"])
        gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, min(41, int(row["nClicks"]))))
        end = start + sum(gaps)
        if end <= start or (tag == "sw106a" and end >= 30655):
            counts["duration or release"] += 1
            continue
        section = (start >= 15000) + (start >= 24000) if rec == "sw061b00" else 0
        kind = row["guy_coda_type"].strip()
        mark = Mark(i, row["Whale"], row["Bout"], "" if "NOISE" in kind.upper()
                    else kind, start, end, gaps)
        streams[tag, rec, section].append(mark)
    print("Loader exclusions", dict(counts))
    return streams


def reconstruct(streams, tags):
    cases, excluded = [], Counter()
    for tag in tags:
        groups = [s for (t, _, _), s in streams.items() if t == tag]
        typed = [m for s in groups for m in s if m.kind]
        for group in groups:
            # Scan backwards by end time, with the parent tie break.
            latest = sorted(group, key=lambda m: (-m.end, m.start, m.line))
            for x in group:
                if not x.kind:
                    excluded["untyped"] += 1
                    continue
                u = next((m for m in latest if m.kind and m.role == x.role
                          and x.start-30 <= m.end <= x.start), None)
                if not u:
                    excluded["no U"] += 1
                    continue
                v = next((m for m in latest if m.role != x.role
                          and x.start-15 <= m.end <= x.start-.5), None)
                if not v or not v.kind or v.kind == u.kind:
                    excluded["no typed conflict"] += 1
                    continue
                if len(v.gaps) == len(x.gaps) and all(
                        abs(a-b) < .002 for a, b in zip(v.gaps, x.gaps)):
                    excluded["twin"] += 1
                    continue
                w = next((m for m in latest if m.role == v.role and m.kind
                          and v.start-15 <= m.end <= v.start), None)
                if not w:
                    excluded["no W"] += 1
                    continue
                ref = Counter(m.kind for m in typed if abs(m.start-x.start) > 60)
                if ref.total() < 10:
                    excluded["few controls"] += 1
                    continue
                z = [ref[m.kind]/ref.total() for m in (v, u)]
                if u.end <= w.start:
                    order = "before"
                elif u.start >= w.end and u.end <= v.start:
                    order = "between"
                elif u.start >= v.end:
                    order = "after"
                else:
                    order = "overlap"
                same = w.bout == v.bout == u.bout == x.bout
                adjacent = sum(m.role == x.role and u.start <= m.start <= x.start
                               for m in group) == 2
                cases.append(Case(tag, w, v, u, x, z, order, same, adjacent))
    print("Sequential exclusions", dict(excluded))
    return cases


def verify(data, tags, cases, path):
    original = parent.events(data, tags)
    expected = {e["row"]: (t, e["c"], e["y"], e["z"])
                for t in tags for e in original[t]}
    assert len(cases) == sum(map(len, original.values())) == len(expected)
    assert expected == {c.x.line: (c.tag, c.repeat, c.match, c.controls) for c in cases}
    # Second order check: use intervals in the parent stream and count
    # A marks completed before U, unless U intersects either.
    with open(path, newline="") as source:
        bouts = {i: row["Bout"] for i, row in enumerate(csv.DictReader(source), 2)}
    counts = Counter()
    strict = {}
    for t in tags:
        for stream in data[t]:
            for x in stream:
                if x["row"] not in expected:
                    continue
                own = [m for m in stream if m["role"] == x["role"]
                       and m["type"] and m["e"] <= x["s"]]
                u = max(own, key=lambda m: m["e"])
                v = max((m for m in stream if m["role"] != x["role"]
                         and m["e"] <= x["s"]-.5), key=lambda m: m["e"])
                w = max((m for m in stream if m["role"] == v["role"]
                         and m["type"] and m["e"] <= v["s"]), key=lambda m: m["e"])
                slot = sum(m["e"] <= u["s"] for m in (w, v))
                if any(max(u["s"], m["s"]) < min(u["e"], m["e"]) for m in (w, v)):
                    slot = 3
                counts[t, ORDER[slot], w["type"] == v["type"], x["type"] == v["type"]] += 1
                if slot == 0 and len({bouts[m["row"]] for m in (w, v, u, x)}) == 1:
                    intervening = [m for m in stream if m["role"] == x["role"]
                                   and m not in (u, x) and u["s"] <= m["s"] <= x["s"]]
                    if not intervening:
                        strict[x["row"]] = (t, bouts[x["row"]], x["role"], v["role"],
                                            u["type"], v["type"])
    assert set(strict) == {c.x.line for c in cases
                           if c.order == "before" and c.same_bout and c.adjacent}
    # Count support again by intersecting sets of histories.
    sets = [{key for i, key in strict.items() if expected[i][1] == r} for r in (1, 0)]
    print("Independent strict check: rows, distinct histories, common to both arms",
          len(strict), len(sets[0] | sets[1]), len(sets[0] & sets[1]))
    assert counts == Counter((c.tag, c.order, c.repeat, c.match) for c in cases)
    print("Verified parent rows, arms, outcomes, controls and order counts", len(cases))


def arms(rows):
    return " ".join(f"{sum(c.match for c in rows if c.repeat == r)}/"
                    f"{sum(c.repeat == r for c in rows)}" for r in (1, 0))


def slope(rows):
    fit = core.ols([([1, c.repeat, *c.controls], c.match) for c in rows])
    return fit[1] if fit else None


def residuals(rows, attr):
    pairs = [([1, *c.controls], getattr(c, attr)) for c in rows]
    beta = core.ols(pairs)
    return [y - sum(a*b for a, b in zip(x, beta)) for x, y in pairs]


def support(rows):
    cells = defaultdict(list)
    for c in rows:
        cells[c.tag, c.x.bout, c.u.role, c.v.role, c.u.kind, c.v.kind].append(c)
    mixed = [g for g in cells.values() if len({c.repeat for c in g}) == 2]
    if not mixed:
        print(f"cells 0/{len(cells)} mixed, no comparison")
        return
    obs = sum(c.match*c.repeat for g in mixed for c in g)
    exp = sum((Fraction(sum(c.repeat for c in g)*sum(c.match for c in g), len(g))
               for g in mixed), Fraction())
    print(f"cells {len(mixed)}/{len(cells)} mixed, {arms([c for g in mixed for c in g])}, "
          f"repeat hits {obs} expected {float(exp):.4f}")


def report(tags, rows):
    print("Matches/total, repeated then changed. Full slope", f"{slope(rows):+.6f}")
    r, y = residuals(rows, "repeat"), residuals(rows, "match")
    denom = sum(a*a for a in r)
    assert abs(sum(a*b for a, b in zip(r, y))/denom - slope(rows)) < 1e-9
    print("all", arms(rows))
    for order in ORDER:
        part = [c for c in rows if c.order == order]
        term = sum(a*b for a, b, c in zip(r, y, rows) if c.order == order)/denom
        print(order, arms(part), f"contribution {term:+.6f}")
    changed = [c for c in rows if c.order == "between" and not c.repeat]
    print("Between, U matched W after conditioning on U != V, changed arm",
          sum(c.u.kind == c.w.kind for c in changed), "/", len(changed))
    before = [c for c in rows if c.order == "before"]
    same = [c for c in before if c.same_bout]
    strict = [c for c in same if c.adjacent]
    print("Before slope", slope(before), "same bout", arms(same), "also adjacent", arms(strict))
    support(strict)
    print("Without 061b", end=" ")
    support([c for c in strict if c.tag != "sw061b"])
    print("Tag | before | between | after | overlap | before slope excluding tag | strict support")
    for t in tags:
        parts = [arms([c for c in rows if c.tag == t and c.order == k]) for k in ORDER]
        dropped = slope([c for c in before if c.tag != t])
        print(t, *parts, None if dropped is None else round(dropped, 6), sep=" | ", end=" | ")
        support([c for c in strict if c.tag == t])
    print("First examples by X line, order repeat match W V U X")
    seen = set()
    for c in sorted(rows, key=lambda c: c.x.line):
        key = (c.order, c.repeat, c.match)
        if key not in seen:
            print(*key, c.w.line, c.v.line, c.u.line, c.x.line)
            seen.add(key)


if __name__ == "__main__":
    streams = read(sys.argv[1])
    original = core.load(sys.argv[1])
    for name, tags in [("Development", core.DEV), ("Later", core.LATER)]:
        print(name)
        rows = reconstruct(streams, tags)
        verify(original, tags, rows, sys.argv[1])
        report(tags, rows)
    print("Development excluding the truncated mark")
    complete = read(sys.argv[1], complete=True)
    report(core.DEV, reconstruct(complete, core.DEV))
