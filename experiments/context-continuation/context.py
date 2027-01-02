"""H11 and H13. See plan.md in this folder for the two distinct clocks."""

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from functools import lru_cache
from itertools import pairwise
import json
from math import log, log2
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent)] + [str(Path(__file__).resolve().parents[1] / d) for d in ("anticipated-ending", "second-gap-surprise")]
import surprise as s
import forecast as fc
from structure import shape
from ending import allowed

HALF = 500000


def count(a):
    return sum(a.t < t <= a.t + HALF for t in a.marks[3:])


def prefix(a, seq):
    if len(a.gaps) < 2 or not all(15000 <= x <= 600000 for x in a.gaps[:2]):
        return False
    if a.tag in fc.FLAGS and a.t + HALF >= (fc.FLAGS[a.tag] - 30) * s.SEC:
        return False
    for b in seq:
        if b.row == a.row or b.start > a.t:
            continue
        if any(
            a.start - s.TOL <= t <= a.t and min(abs(t - m) for m in a.marks[:3]) <= s.TOL
            for t in b.marks
        ):
            return False
        if (
            0 < a.start - b.start <= s.SEC
            and len(b.gaps) >= 2
            and b.t <= a.t
            and s.similar(a.gaps[:2], b.gaps[:2])
        ):
            return False
    return True


@dataclass(frozen=True)
class Event:
    b: s.Call
    u: s.Call
    recent: tuple

    def features(self):
        return (
            log(mean(self.u.gaps) / s.SEC),
            log(len(self.u.gaps)),
            log((self.b.start - self.u.start) / s.SEC),
            int(shape(self.b.gaps) == shape(self.u.gaps)),
            self.recent[1],
        )


@dataclass(frozen=True)
class Trial:
    event: Event
    other: Event | s.Call

    @property
    def tag(self):
        return self.event.b.tag


def select(calls, sizes):
    flags = s.disputes(calls)
    events, library, turns = [], [], []
    counts = {tag: Counter() for tag in s.DEV + s.TEST}
    for rec, block in s.group((c for c in calls if c.tag in counts), lambda c: c.rec).items():
        seq = sorted(block, key=lambda c: (c.start, c.row))
        n = counts[seq[0].tag]
        onsets = Counter(c.start for c in seq)
        wear = Counter(c.start for c in seq if c.role == 1)
        complete = [c for c in seq if len(c.gaps) == sizes[c.row] and c.row not in flags]
        good = {
            c.row
            for c in complete
            if len(c.gaps) >= 2 and not fc.released(c) and all(15000 <= x <= 600000 for x in c.gaps)
        }
        triples = [c for c in complete if prefix(c, seq)]
        library.extend(triples)
        ids = {c.row for c in triples}
        n["prefix_B"] += sum(c.role == 1 for c in triples)
        n["prefix_A"] += sum(c.role != 1 for c in triples)
        for i, b in enumerate(seq):
            if b.role != 1:
                continue
            n["wearer"] += 1
            if onsets[b.start] != 1:
                n["tie"] += 1
                continue
            prev = [u for u in seq[:i] if u.role == 1]
            if not prev or wear[prev[-1].start] != 1 or b.start - prev[-1].start > 30 * s.SEC:
                n["no prior"] += 1
                continue
            u = prev[-1]
            recent = [a for a in seq[:i] if b.start - a.start <= 10 * s.SEC]
            nw = sum(c.role == 1 for c in recent)
            e = Event(b, u, (nw, len(recent) - nw))
            if b.row in good and u.row in good and u.marks[-1] < b.start:
                events.append(e)
                n["H11 event"] += 1
            else:
                n["H11 invalid"] += 1
            a = seq[i - 1]
            if a.role == 1 or b.start - a.start > 10 * s.SEC or onsets[a.start] != 1:
                n["no immediate A"] += 1
            elif any(x.row not in ids for x in [a, u, b]):
                n["invalid triple"] += 1
            elif max(a.t, u.t) + 600000 > b.start:
                n["late history"] += 1
            elif i + 1 < len(seq) and seq[i + 1].start <= b.t:
                n["overlap"] += 1
            else:
                turns.append(Trial(e, a))
                n["H13"] += 1
    pairs = []
    for group in s.group(events, lambda e: (e.b.rec, shape(e.b.gaps))).values():
        for earlier, later in pairwise(group):
            pairs.append(Trial(later, earlier))
            counts[later.b.tag]["H11"] += 1
    return events, library, {"H11": pairs, "H13": turns}, counts


class Cues:
    def __init__(self, events, library):
        self.events = events
        self.library = library
        self.xy = {c.row: tuple(map(log, c.gaps[:2])) for c in library}

    @lru_cache(None)
    def table(self, tags):
        rows = [(shape(e.u.gaps), shape(e.b.gaps)) for e in self.events if e.b.tag in tags]
        return Counter(rows), Counter(u for u, b in rows), Counter(b for u, b in rows), len(rows)

    def bits(self, e, tags):
        joint, past, marg, n = self.table(tags)
        u, b = shape(e.u.gaps), shape(e.b.gaps)
        p = (marg[b] + 0.5) / (n + 0.5 * (len(marg) + 1))
        q = (joint[u, b] + 4 * p) / (past[u] + 4)
        return -log2(p), -log2(q)

    @lru_cache(None)
    def reference(self, tags, wearer):
        group = [c for c in self.library if c.tag in tags and (c.role == 1) == wearer]
        return mean(map(count, group))

    @lru_cache(None)
    def neighbors(self, c):
        u, v = self.xy[c.row]

        def distance(z):
            x, y = self.xy[z.row]
            return round((x - u) ** 2 + (y - v) ** 2, 12), z.row

        return sorted(
            [z for z in self.library if (z.role == 1) == (c.role == 1) and z.tag in s.DEV],
            key=distance,
        )

    @lru_cache(None)
    def expected(self, c, tags):
        if tags != allowed(tags, c.tag):
            raise ValueError("Held out date or wearer in count prediction")
        picked = []
        for z in self.neighbors(c):
            if z.tag in tags:
                picked.append(count(z))
                if len(picked) == 32:
                    break
        return mean(picked), self.reference(tags, c.role == 1)

    def design(self, r, pool):
        tags = allowed(pool, r.tag)
        e, a = r.event, r.other
        b, u = e.b, e.u
        meta = dict(tag=b.tag, rec=b.rec, B=b.row, U=u.row)
        if isinstance(a, Event):
            diff = tuple(x - y for x, y in zip(e.features(), a.features()))
            surprise = self.bits(e, tags)[1] - self.bits(a, tags)[1]
            meta.update(
                earlier=a.b.row,
                earlier_U=a.u.row,
                role=1,
                naive=0.0,
                subset=int(not e.features()[3] and not a.features()[3]),
            )
            return diff + (surprise,), log(sum(b.gaps) / sum(a.b.gaps)), meta
        pa, ma = self.expected(a, tags)
        pb, mb = self.expected(b, tags)
        x = tuple(log(v / s.SEC) for c in (u, a, b) for v in c.gaps[:2])
        x += (
            count(u),
            log((b.start - a.start) / s.SEC),
            log((b.start - u.start) / s.SEC),
            *e.recent,
            pa,
            pb,
        )
        meta.update(
            A=a.row,
            role=a.role,
            naive=pb,
            mean_B=mb,
            mean_A=ma,
            expected_A=pa,
            count_A=count(a),
            subset=int(a.t + 800000 <= b.start),
        )
        return x + (count(a) - pa,), count(b), meta


def fit(cues, rows, tags, paired):
    xy = [cues.design(r, tags)[:2] for r in rows if r.tag in tags]
    if paired:
        xy = xy + [(tuple(-a for a in x), -y) for x, y in xy]
    x, y = zip(*xy)
    return s.ridge([r[:-1] for r in x], y)[0], s.ridge(x, y)


def run(cues, rows, dev, paired):
    scored = []
    for tag in dev + s.TEST:
        train = allowed(dev, tag)
        base, (full, _) = fit(cues, rows, train, paired)
        sample = [cues.design(r, train) for r in rows if r.tag == tag]

        def clip(v):
            return v if paired else max(0.0, v)

        for group in s.group(sample, lambda v: (v[2]["rec"], v[2]["role"])).values():
            values = [x[-1] for x, y, m in group]
            for i, (x, y, m) in enumerate(group):
                m.update(y=y, cue=x[-1], base=clip(base(x[:-1])), full=clip(full(x)))
                if not paired:
                    m["shift"] = (
                        mean(
                            (clip(full(x[:-1] + (v,))) - y) ** 2
                            for j, v in enumerate(values)
                            if i != j
                        )
                        if len(set(values)) > 1
                        else None
                    )
                scored.append(m)
    return scored, fit(cues, rows, dev, paired)[1][1]


def comparison(rows, base="base", full="full", target="y"):
    if not rows:
        return {"n": 0}

    def loss(row, k):
        if k == "shift" or target is None:
            return row[k]
        return (row[k] - row[target]) ** 2

    dates = {}
    for tag, group in fc.by_date(rows).items():
        a, b = [mean(loss(r, k) for r in group) for k in (base, full)]
        dates[tag] = dict(n=len(group), base=a, full=b)
    a, b = [mean(d[k] for d in dates.values()) for k in ("base", "full")]
    gains = [d["base"] - d["full"] for d in dates.values()]
    deleted = [(sum(gains) - v) / (len(gains) - 1) for v in gains] if len(gains) > 1 else []
    return dict(
        n=len(rows),
        base=a,
        full=b,
        gain=100 * (1 - b / a) if a else None,
        wins=sum(g > 0 for g in gains),
        dates=dates,
        delete=[min(deleted), max(deleted)] if deleted else [],
    )


def analyze(path, out):
    calls = s.read(path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        sizes = {i: int(r["nClicks"]) - 1 for i, r in enumerate(csv.DictReader(stream), 2)}
    events, library, trials, counts = select(calls, sizes)
    model = Cues(events, library)
    out.mkdir(parents=True, exist_ok=True)
    stats = dict(selection=counts)
    for name, rows in trials.items():
        paired = name == "H11"
        omit = min(s.DEV, key=lambda t: (-counts[t][name], t))
        data, slope = run(model, rows, s.DEV, paired)
        refit, refit_slope = run(model, rows, tuple(t for t in s.DEV if t != omit), paired)
        fc.write(out / (name + ".csv"), data)
        fc.write(out / (name + "-refit.csv"), refit)
        stats[name] = dict(slope=slope, omit=omit, refit_slope=refit_slope)
        print(name, "slope", slope, "without", omit, refit_slope)
        for panel, tags in fc.PANELS:
            group = [r for r in data if r["tag"] in tags]
            part = dict(
                primary=comparison(group),
                simple=comparison(group, "naive"),
                subset=comparison([r for r in group if r["subset"]]),
                refit=comparison([r for r in refit if r["tag"] in tags]),
                segments=len({r["rec"] for r in group}),
            )
            if paired:
                bits = []
                for e in events:
                    if e.b.tag in tags:
                        p, q = model.bits(e, allowed(s.DEV, e.b.tag))
                        bits.append(dict(tag=e.b.tag, p=p, q=q))
                part.update(
                    logloss=comparison(bits, "p", "q", None),
                    informative=sum(abs(r["cue"]) > 1e-12 for r in group),
                    distinct=len({r[k] for r in group for k in ("earlier", "B")}),
                )
            else:
                part.update(
                    shift=comparison([r for r in group if r["shift"] is not None], "shift"),
                    A=comparison(group, "mean_A", "expected_A", "count_A"),
                    B=comparison(group, "mean_B", "naive"),
                )
            print(
                panel,
                {
                    k: {key: x for key, x in v.items() if key not in ("dates", "delete")}
                    if isinstance(v, dict)
                    else v
                    for k, v in part.items()
                },
            )
            print(
                "largest added error",
                max(group, key=lambda r: (r["full"] - r["y"]) ** 2 - (r["base"] - r["y"]) ** 2),
            )
            stats[name][panel] = part
    (out / "summary.json").write_text(json.dumps(stats, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    analyze(args.input, args.out)
