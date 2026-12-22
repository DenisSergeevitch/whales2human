"""T-22. Forecast the next wearer click when two projected beats almost coincide.

Read local inputs only. Times are integer nanoseconds for boundary comparisons,
not a claim about sensor precision. Source row numbers include the header.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, combinations, groupby, product
from pathlib import Path
from random import Random
from runpy import run_path
from statistics import mean, median

MS = 1_000_000
STEP = 5 * MS
TAGS = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
MAY = ("sw140b", "sw143a")
MANIFEST = Path(__file__).with_name("inputs.sha256")


def ns(value):
    return round(Decimal(str(value)) * 10**9)


@dataclass(frozen=True)
class Call:
    rec: str
    row: int
    role: int
    times: tuple

    @property
    def gaps(self):
        return tuple(b - a for a, b in zip(self.times, self.times[1:]))


FILES = {f: h for h, f in map(str.split, MANIFEST.read_text().splitlines())}


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name]:
        raise ValueError(f"Wrong version of {name}")
    return path


def load(root, birth):
    """Use one recorder per tagged date. Other views only flag disputed wearers."""
    import xlrd

    days = defaultdict(list)
    skipped = Counter()
    name = "S01/sperm-whale-dialogues.csv"
    with checked(root, name).open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[:5] not in {tag[:5] for tag in TAGS}:
                continue
            gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
            times = tuple(accumulate(gaps, initial=ns(r["TsTo"])))
            days[rec[:5]].append(Call(rec, i, int(r["Whale"]), times))

    for name in FILES:
        if not name.startswith("S04/"):
            continue
        path = checked(root, name)
        rec = path.stem
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if "" in sheet.col_values(1)[1:]:
            skipped["no_role"] += sheet.nrows - 1
        elif rec in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            skipped[rec] += sheet.nrows - 1
        else:
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                times = tuple(ns(t) for t in row[4:] if t != "")
                days[rec[:5]].append(Call(rec, i+1, 1 if row[1] == 1 else 2, times))
    print("omitted May rows", dict(skipped))

    if birth:
        path = checked(root, "S05/Haifa_annotations.csv")
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, 40)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                if 0 in gaps:
                    print("internal zero, omit birth row", i)
                    continue
                times = tuple(accumulate(gaps, initial=ns(r["TfS"])))
                days["birth"].append(Call(r["Recording"], i, int(r["SegmentWhale"]), times))
    return days


def disputed(calls):
    bad = set()
    for a, b in combinations([c for c in calls if c.role == 1 and len(c.times) > 1], 2):
        if a.rec[:6] != b.rec[:6] and len(a.times) == len(b.times):
            if all(abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                bad.update((a, b))
    return bad


@dataclass(frozen=True)
class Beat:
    call: Call
    i: int

    @property
    def t(self):
        return self.call.times[self.i]

    @property
    def gap(self):
        return self.t - self.call.times[self.i-1]

    @property
    def due(self):
        return self.t + self.gap

    def following(self, now):
        if self.i+1 < len(self.call.times):
            t = self.call.times[self.i+1]
            if now < t <= now + 500*MS:
                return t
        return None


def forecasts(events, bad, birth):
    """Stream prefixes in arrival order. Don't look for a continuation here."""
    latest, issued = {}, set()
    for now, arrivals in groupby(events, key=lambda x: x.t):
        batch = list(arrivals)
        for x in batch:
            latest[x.call.role] = x
        if len(batch) > 1:
            for role, count in Counter(x.call.role for x in batch).items():
                if count > 1:
                    latest.pop(role)
            continue
        active = [x for x in latest.values() if x.i and 30*MS <= x.gap <= 350*MS
                  and x.due >= now + 30*MS]
        for b in sorted(active, key=lambda x: x.call.row):
            if b.call in issued or b.call in bad or (not birth and b.call.role != 1):
                continue
            candidates = []
            for a in active:
                if a == b or max(a.t, b.t) != now:
                    continue
                if birth and a.call.times[0] >= b.call.times[0]:
                    continue
                if not 2*MS <= abs(b.due - a.due) <= 25*MS:
                    continue
                if min(abs(s-t) for s in (a.t, a.t-a.gap) for t in (b.t, b.t-b.gap)) <= 2*MS:
                    continue
                candidates.append(a)
            if len(candidates) == 1:
                issued.add(b.call)
                yield candidates[0], b, now


def calibration(b, now, calls, bad):
    """Changes at this position in earlier local examples with a similar gap."""
    shifts = []
    for c in calls:
        if c.role != b.call.role or c == b.call or c in bad or len(c.times) <= b.i+1:
            continue
        s, t, u = c.times[b.i-1:b.i+2]
        if now - 60_000*MS <= u <= now and 5 * abs((t-s) - b.gap) <= b.gap:
            shifts.append((u-t) - (t-s))
    return median(shifts) if len(shifts) >= 3 else 0


@dataclass(frozen=True)
class Case:
    day: str
    a: Beat
    b: Beat
    now: int
    first: bool
    offset: float
    target: int | None
    conflict: bool

    @property
    def step(self):
        return STEP if self.b.due > self.a.due else -STEP

    def error(self, adjustment=0):
        return abs(self.b.due + adjustment - self.target) / MS

    def gain(self, step=None):
        return self.error() - self.error(self.step if step is None else step)

    def near(self):
        t = self.a.following(self.now)
        return t is not None and abs(t - self.b.due) <= 25*MS


def sample(days, tags, shift=0):
    rows = []
    for tag in tags:
        birth = tag == "birth"
        day = days[tag[:5]]
        bad = set() if birth else disputed(day)
        records = defaultdict(list)
        for c in day:
            if birth or c.rec[:6] == tag:
                if not c.times or any(g <= 0 for g in c.gaps):
                    raise ValueError(f"Invalid clicks at {c.rec} row {c.row}")
                if shift and c.role != 1:
                    c = Call(c.rec, c.row, c.role, tuple(t + shift*MS for t in c.times))
                records[c.rec].append(c)
        counts = Counter()
        for rec, calls in sorted(records.items()):
            events = sorted((Beat(c, i) for c in calls for i in range(len(c.times))),
                            key=lambda x: x.t)
            counts["clicks"] += len(events)
            counts["rows"] += len(calls)
            counts["roles_B"] += sum(birth or c.role == 1 for c in calls)
            counts["disputed"] += sum(c in bad for c in calls)
            seen = set()
            for a, b, now in forecasts(events, bad, birth):
                target = b.following(now)
                if target and any(x.t == target and x.call != b.call
                                  and x.call.role == b.call.role for x in events):
                    target = None
                conflict = target is not None and any(
                    x.call.role != b.call.role and abs(x.t-target) <= 8*MS for x in events)
                offset = calibration(b, now, calls, bad)
                if b.due + offset - STEP <= now:
                    counts["calibration_fallback"] += 1
                    offset = 0
                rows.append(Case(tag, a, b, now, a.call not in seen, offset, target, conflict))
                seen.add(a.call)
                counts["issued"] += 1
                counts["unknown" if target is None else "scored"] += 1
                if b.i + 1 == len(b.call.times):
                    counts["at_annotated_end"] += 1
        if not shift:
            print(tag, "views", len(day), "files", len(records), dict(counts))
    return rows


def grouped(rows, key):
    groups = defaultdict(list)
    for x in rows:
        groups[key(x)].append(x)
    return list(groups.values())


def by_date(rows):
    return grouped(rows, lambda x: x.day)


def audit_birth_labels(root, rows, details):
    """Post hoc #159 check at the original forecast times. Never reselect or rescore."""
    audit = run_path(str(Path(__file__).with_name("birth_labels.py")))
    path = root / "S05/Haifa_annotations.csv"
    # Keep all spans for reconstruction, including the three rows omitted from scoring.
    records = audit["timings"](path)
    full = audit["labels"](records)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        marked = {i: int(r["SegmentWhale"]) for i, r in enumerate(csv.DictReader(stream), 2)}
    matches = sum(full[i] == label for i, label in marked.items())
    print("S05 full label matches", f"{matches}/{len(marked)}")
    scored = [x for x in rows if x.target is not None]
    changed_b = same = 0
    if details:
        print("changed labels: file A_row B_row cutoff_s full_A full_B cutoff_A cutoff_B")
    for x in scored:
        rec = x.b.call.rec
        a, b = x.a.call.row, x.b.call.row
        prefix = dict(audit["reconstruct"](records[rec], cutoff=x.now))
        changed_b += prefix[b] != full[b]
        same += prefix[a] == prefix[b]
        if details and (prefix[a] != full[a] or prefix[b] != full[b]):
            print(rec, a, b, f"{x.now / 1e9:.9f}", full[a], full[b], prefix[a], prefix[b])
    print("S05 at forecast: B changed", f"{changed_b}/{len(scored)}",
          "A and B same", f"{same}/{len(scored)}")


def displaced(days, rows, details):
    """Post hoc control. Move A's clock before selecting opportunities."""
    shifts = [s for s in range(-500, 501, 50) if s]
    samples = {0: rows}
    for s in shifts:
        samples[s] = sample(days, TAGS+MAY, shift=s)
    common = set.intersection(*({x.day for x in group if x.target is not None}
                                for group in samples.values()))
    print("displacement common dates", sorted(common))
    results = {}
    for s, group in samples.items():
        kept = [x for x in group if x.day in common and x.target is not None]
        results[s] = [mean(mean(x.gain(k*x.step) for x in d) for d in by_date(kept))
                      for k in (1, -1)]
        if details:
            summary(f"shift_{s}", kept)
    for i, name in enumerate(("away", "toward")):
        real = results[0][i]
        decoys = [results[s][i] for s in shifts]
        print(name, f"real {real:+.5f} displaced mean {mean(decoys):+.5f}",
              f"range {min(decoys):+.5f} {max(decoys):+.5f}",
              "as good", sum(g >= real-1e-10 for g in decoys), "/", len(shifts))


def summary(label, rows):
    scored = [x for x in rows if x.target is not None]
    if not scored:
        print(label, "no scores, issued", len(rows))
        return
    dates = by_date(scored)

    def mae(f):
        return mean(mean(f(x) for x in d) for d in dates)

    keep, away, toward = [mae(lambda x: x.error(k*x.step)) for k in (0, 1, -1)]
    wins = sum(x.gain() > 0 for x in scored)
    losses = sum(x.gain() < 0 for x in scored)
    print(label, len(rows), len(scored), sum(x.step < 0 for x in scored),
          sum(x.step > 0 for x in scored), wins, len(scored)-wins-losses, losses,
          f"{keep:.5f} {away:.5f} {toward:.5f} {keep-away:+.5f}")


def movement(root, rows):
    """Post hoc S01 split using W02's speed and release flags before both calls."""
    import numpy as np
    from scipy.io import loadmat

    flags = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260,
             "sw106a": 30655, "sw114b": 23390, "sw119a": 33470}
    groups = {"descending": [], "other": [], "uncovered": []}
    for tag in TAGS:
        year = 14 if tag in TAGS[:3] else 15
        path = checked(root, f"S06/sw{year}_{tag[2:]}prh10.mat")
        data = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
        p = np.asarray(data["p"], dtype=float)
        if tag in flags:
            p = p[:10 * (flags[tag] - 30)]
        if data["fs"] != 10 or p.ndim != 1 or not np.isfinite(p).all():
            raise ValueError(f"{tag}: expected finite 10 Hz pressure")
        p[0] = p[1]
        for x in rows:
            if x.day != tag:
                continue
            start = min(x.a.call.times[0], x.b.call.times[0])
            i = round(start / (100*MS)) - 10
            if i < 54 or i >= len(p):
                groups["uncovered"].append(x)
                continue
            speed = (median(p[i-4:i+1]) - median(p[i-54:i-49])) / 5
            groups["descending" if speed >= .9 else "other"].append(x)
    for label, group in groups.items():
        summary("S01_" + label, group)


def rotate(scored, gain):
    """Cyclic shifts retain the sign sequence within file and B click position."""
    n = Counter(x.day for x in scored)
    costs = []
    for group in grouped(scored, lambda x: (x.b.call.rec, x.b.i)):
        signs = [x.step for x in group]
        if len(set(signs)) == 1:
            continue
        weight = 1 / (len(n) * n[group[0].day])
        costs.append([weight * sum(x.gain(signs[i-k])-x.gain()
                                   for i, x in enumerate(group)) for k in range(len(group))])
    rng = Random(20261220)
    draws = [sum(rng.choice(block) for block in costs) for _ in range(1999)]
    hits = sum(x >= -1e-10 for x in draws)
    print("mixed blocks", len(costs), "movable", sum(map(len, costs)),
          f"mean rotated gain {gain+mean(draws):+.5f} upper tail {(hits+1)/2000:.4f}")


def evaluate(rows, details, birth=False):
    print("sample issued scored earlier later wins ties losses keep away toward gain_ms")
    for d in by_date(rows):
        summary(d[0].day, d)
    if not birth:
        summary("S01", [x for x in rows if x.day in TAGS])
        summary("S04", [x for x in rows if x.day in MAY])
    summary("total", rows)
    scored = [x for x in rows if x.target is not None]
    if not scored:
        return
    summary("lead60", [x for x in rows if min(x.b.due, x.a.due)-x.now >= 60*MS])
    summary("first_A", [x for x in rows if x.first])
    summary("no_conflict", [x for x in rows if not x.conflict])
    dates = by_date(scored)
    gains = [mean(x.gain() for x in d) for d in dates]
    print("unique issued A", len({x.a.call for x in rows}), "scored files",
          len({x.b.call.rec for x in scored}), "pooled gain", f"{mean(x.gain() for x in scored):+.5f}")
    print("calibrated nonzero", sum(x.offset != 0 for x in scored),
          "keep/away/toward", *(f"{mean(mean(x.error(x.offset+k*x.step) for x in d) for d in dates):.5f}"
                               for k in (0, 1, -1)))
    print("A continuation among issued/scored",
          *(sum(x.a.following(x.now) is not None for x in group) for group in (rows, scored)))
    summary("A_near", [x for x in rows if x.near()])
    for sign in (-1, 1):
        bound = mean(mean(sign * 5 if x.target is None else x.gain() for x in d)
                     for d in by_date(rows))
        print("all continued, missing gain", sign*5, "bound", f"{bound:+.5f}")
    if len(dates) > 1:
        omit = [(sum(gains)-g)/(len(gains)-1) for g in gains]
        hits = sum(sum(a*b for a, b in zip(signs, gains)) >= sum(gains)-1e-10
                   for signs in product([-1, 1], repeat=len(gains)))
        print(f"omit range {min(omit):+.5f} {max(omit):+.5f}, date tail {hits}/{2**len(gains)}")
    rotate(scored, mean(gains))
    if details:
        print("file A_row A_click B_row B_click A_due B_due step target gain conflict")
        for x in rows:
            outcome = "unknown - -" if x.target is None else (
                f"{(x.target-x.now)/MS:.5f} {x.gain():+.5f} {int(x.conflict)}")
            print(x.b.call.rec, x.a.call.row, x.a.i+1, x.b.call.row, x.b.i+1,
                  f"{(x.a.due-x.now)/MS:.5f} {(x.b.due-x.now)/MS:.5f}", x.step//MS, outcome)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--birth", action="store_true", help="separate S05 check")
    parser.add_argument("--birth-labels", action="store_true",
                        help="audit S05 overlap labels at forecast time (implies --birth)")
    parser.add_argument("--movement", action="store_true", help="split S01 by prior descent using S06")
    parser.add_argument("--details", action="store_true", help="all predictions in ms from forecast")
    args = parser.parse_args()
    data = load(args.root, args.birth or args.birth_labels)
    tagged = sample(data, TAGS+MAY)
    evaluate(tagged, args.details)
    displaced(data, tagged, args.details)
    if args.movement:
        movement(args.root, tagged)
    if args.birth or args.birth_labels:
        birth = sample(data, ("birth",))
        evaluate(birth, args.details, birth=True)
        if args.birth_labels:
            audit_birth_labels(args.root, birth, args.details)
