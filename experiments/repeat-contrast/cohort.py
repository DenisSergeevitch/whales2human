"""Rebuild consecutive pairs and the risk set from two pinned tables."""
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path.cwd()
IN = ROOT / "input"
NS = 10**9
JOINT = 150_000_000
WINDOW = 3*NS
WAIT = WINDOW + JOINT
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAG_SHA = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def read(name, digest):
    raw = (IN / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"{name}: wrong SHA-256")
    return csv.DictReader(raw.decode("utf-8-sig").splitlines())


def ns(x):
    return round(float(x or 0) * NS)


@dataclass
class Call:
    row: int
    tag: str
    date: str
    name: str
    t: int
    end: int
    n: int
    icis: tuple
    focal: int
    kind: str
    rec: str
    bout: str
    disputed: bool = False

    def valid(self):
        return self.n == 5 and min(self.icis[:4]) > 0 and not any(self.icis[4:])

    @property
    def contrast(self):
        return math.log(sum(self.icis[:2]) / sum(self.icis[2:4]))


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load():
    bounds = {r["tag"]: (ns(r["on_whale_s"]), ns(r["off_whale_s"]))
              for r in read("deployments.csv", TAG_SHA)}
    flags = Counter()
    seen, disputed_pool, tags = set(), defaultdict(list), defaultdict(list)
    for i, r in enumerate(read("S19A.csv", SHA), 2):
        tag = r["Tag"]
        d, m, y = r["Date"].split("-")
        month = {"מרץ": "03", "מאי": "05"}.get(m, m)
        start = ns(r["TsTo"])
        intervals = tuple(ns(r[f"ICI{k}"]) for k in range(1, 41))
        key = (tag, start, intervals)
        flags["rows"] += 1
        if key in seen:
            flags["duplicates"] += 1
            continue
        seen.add(key)
        call = Call(i, tag, f"{y}-{month}-{d}", r["Name"], start,
                    start + max(ns(r["Duration"]), sum(intervals)),
                    int(float(r["nClicks"])), intervals,
                    int(float(r["Focal"])) if r["Focal"] else -1, r["guy_coda_type"],
                    r["REC"], r["Bout"])
        tags[tag].append(call)
        if call.focal == 1:
            disputed_pool[call.date, call.n].append(call)
    assert flags["duplicates"] == 0
    flags["tags"] = len(tags)
    for pool in disputed_pool.values():
        for a, b in itertools.combinations(pool, 2):
            if a.tag != b.tag and all(abs(x-y) <= 2_000_000 for x, y in zip(a.icis, b.icis)):
                a.disputed = b.disputed = True
    sessions, inventory = {}, []
    for tag in sorted(tags):
        v = sorted(tags[tag], key=lambda c: (c.t, c.row))
        assert len({c.date for c in v}) == 1
        date = v[0].date
        own = [c for c in v if c.focal == 1]
        flags["focal"] += len(own)
        flags["disputed_focal"] += sum(c.disputed for c in own)
        name = f"sw{date[2:4]}_{tag[2:]}"
        on, off = bounds[name]
        inventory.append(dict(date=date, tag=tag, first_mark=v[0].t/NS, last_end=max(c.end for c in v)/NS,
                              on_s=on/NS, off_s=off/NS, rows=len(v), focal=len(own),
                              disputed=sum(c.disputed for c in own), recs=len({c.rec for c in v}),
                              split="exploratory" if own else "no_focal_flag"))
        if not own:
            flags["rows_without_focal_tag"] += len(v)
            continue
        assert {c.focal for c in v} <= {0, 1}
        reach, k = -10**20, 0
        for c in v:
            if c.t - reach > 60*NS:
                k += 1
                sessions[f"{tag}.{k:03}"] = []
            sessions[f"{tag}.{k:03}"].append(c)
            reach = max(reach, c.end)
    flags["sessions_with_focal_tag"] = len(sessions)
    flags["adjacent_focal_all"] = sum(max(0, r["focal"]-1) for r in inventory)
    windows = {r["tag"]: (ns(r["on_s"]), ns(r["off_s"])) for r in inventory}
    return sessions, windows, flags, inventory



def clean_type(c):
    return c.kind == "1+1+3" and c.valid()


def overlaps(c, others):
    return any(o.t <= c.end and o.end >= c.t for o in others)


def build():
    sessions, windows, counts, inventory = load()
    base, anchors = [], []
    flow = Counter()
    for sid, calls in sessions.items():
        own = [c for c in calls if c.focal == 1]
        other = [c for c in calls if c.focal == 0]
        on, off = windows[calls[0].tag]
        for j,a in enumerate(own):
            if a.disputed or a.t < on or a.end > off or not clean_type(a):
                continue
            b = own[j+1] if j+1 < len(own) else None
            g = b.t-a.end if b is not None else None
            pre = [c for c in calls if max(a.t-10*NS,on) <= c.t < a.t]
            heard = sum(c.focal == 0 for c in pre)
            own_recent = len(pre)-heard
            a_overlap = overlaps(a, other)
            t = a.end+WINDOW
            deadline = a.end+WAIT
            x = int(not any(a.end < c.t <= t for c in other))
            # Risk set is formed before looking at B's type or rhythm.
            flow["eligible_A"] += 1
            if not heard:
                flow["no_recent_other"] += 1
            elif a_overlap:
                flow["overlap_A_after_recent"] += 1
            elif b is not None and g <= WAIT:
                flow["early_return"] += 1
            elif deadline > off or not any(deadline < c.t <= off for c in calls):
                flow["no_followup_marker_or_off_tag"] += 1
            else:
                if b is None or g > 30*NS:
                    branch = "no_return_by_30"
                elif b.disputed or b.end > off:
                    branch = "uncertain_B"
                elif not clean_type(b):
                    branch = "other_type_or_count"
                else:
                    branch = "repeat"
                anchors.append(dict(a=a.row, date=a.date, tag=a.tag, session=sid, x=x, status=branch))
                flow["risk_set"] += 1
            if (b is None or not 0 < g <= 30*NS or b.disputed or b.end > off
                    or not clean_type(b)):
                continue
            assert a.name == b.name
            old = int(not any(a.t+JOINT < c.t < b.t-JOINT for c in other))
            late = any(t < c.t < b.t-JOINT for c in other)
            long_enough = g > WAIT
            main = long_enough and heard > 0 and not a_overlap
            # X is undefined in the short-gap cases, never treat them as negatives.
            base.append(dict(date=a.date, tag=a.tag, name=a.name, session=sid, a=a.row, b=b.row,
                             start=a.t/NS, a_end=a.end/NS, b_start=b.t/NS, gap=g/NS,
                             duration=sum(a.icis[:4])/NS, elapsed=(a.t-calls[0].t)/NS,
                             pre_own=own_recent, pre_other=heard, ov_a=int(a_overlap),
                             ov_b=int(overlaps(b,other)), old=old,
                             x=x if long_enough else None, late=int(late) if long_enough else None,
                             same_fragment=int(a.rec == b.rec and a.bout == b.bout),
                             ca=a.contrast, cb=b.contrast, y=b.contrast-a.contrast, main=int(main)))
    assert flow["eligible_A"] == sum(flow.values())-flow["eligible_A"]
    assert {q["a"] for q in anchors if q["status"]=="repeat"} == {q["a"] for q in base if q["main"]}
    assert len(base) == 647 and sum(q["old"] for q in base) == 276
    assert sum(not q["ov_a"] and not q["ov_b"] for q in base) == 170
    long = [r for r in base if r["x"] is not None]
    recent = [r for r in long if r["pre_other"] > 0]
    primary = [r for r in recent if r["main"]]
    used, separate = set(), []
    for r in primary:
        if not used.intersection((r["a"],r["b"])):
            separate.append(r)
            used.update([r["a"],r["b"]])
    for q in inventory:
        q["first_pairs"] = sum(r["tag"]==q["tag"] for r in base)
        q["primary_pairs"] = sum(r["tag"]==q["tag"] for r in primary)
        q["no_mark"] = sum(r["x"] for r in primary if r["tag"]==q["tag"])
    risk = []
    for value in (1,0):
        chosen = [r for r in anchors if r["x"] == value]
        kinds = Counter(r["status"] for r in chosen)
        risk.append(dict(x=value, total=len(chosen),
                         **{k:kinds[k] for k in ("no_return_by_30","uncertain_B","other_type_or_count","repeat")}))
    variants = [
        ("time_only",long,"x","new"),
        ("recent",recent,"x","new"),
        ("main",primary,"x","new"),
        ("no_overlap_B",[r for r in primary if not r["ov_b"]],"x","new"),
        ("no_later_starts",[r for r in primary if not r["late"]],"x","new"),
        ("same_rec_bout",[r for r in primary if r["same_fragment"]],"x","new"),
        ("disjoint",separate,"x","new"),
        ("reduced",primary,"x","small"),
        ("old_flag",primary,"old","new")]
    write_csv("pairs.csv",base)
    write_csv("anchors.csv",anchors)
    write_csv("risk.csv",risk)
    write_csv("inventory.csv",sorted(inventory,key=lambda q:(q["date"],q["tag"])))
    return base, primary, variants, dict(source=dict(counts),
                                        preselection=dict(flow), risk=risk)
