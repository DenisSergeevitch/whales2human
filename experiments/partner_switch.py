"""T-158. Paired forecasts after similar openings. See partner-switch-plan.md."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, combinations, product
from pathlib import Path
from statistics import mean, median

MS = 10**6
S = 1000*MS
DEV = dict(zip("106a 114b 119b 061b 078a 085a 090a".split(),
               "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
EXTRA, BIRTH = "20160412", "20230708"
RETAG = "dswp-2014-2016-retagged-maor-2025.csv"
META, HAIFA = "codamd.csv", "S05/Haifa_annotations.csv"
HASH = {
    RETAG: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    META: "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    HAIFA: "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}


def rows(root, name):
    f = root / name
    if sha256(f.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Check release of {name}")
    with f.open(newline="") as stream:
        yield from enumerate(csv.DictReader(stream), 2)


def ns(s):
    return round(float(s)*S)


@dataclass
class Call:
    row: int
    rec: str
    role: int
    t: int
    gaps: tuple
    pulse: int | None = None  # nanoseconds
    name: str = ""
    disputed: bool = False
    sender: str = ""
    complete: bool = True

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def gap(self):
        return min(self.gaps[0], S//2)/MS


def load(root, transfer):
    meta = {r["codanum"]: r for _, r in rows(root, META)}
    records = defaultdict(list)
    dates = {tag[:3]: day for tag, day in DEV.items()}
    if transfer:
        dates["103"] = EXTRA
    for i, r in rows(root, RETAG):
        day = dates.get(r["Tag"][2:5])
        if not day:
            continue
        role = int(r["Whale"])
        if r["Tag"] != r["REC"][:6] or (role == 1) != (r["Focal"] == "1.0"):
            raise ValueError(f"Check tag and role at {i}")
        n = int(float(r["nClicks"]))
        gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, min(n, 41)))
        ipi = [float(r[f"IPI{k}"] or 0) for k in (1, 2, 3)]
        pulse = round(median(ipi)*MS) if all(0 < x < 65535 for x in ipi) else None
        m = meta.get(r["codaNUM2018"])
        named = (role == 1 and r["IDN"] not in ("0", "9999", "") and m
                 and m["focal"] == "True" and m["whale"] == r["Name"])
        records[day, r["REC"]].append(Call(i, r["REC"], role, ns(r["TsTo"]),
                                            gaps, pulse, r["Name"] if named else "", complete=n <= 41))
    if transfer:
        for i, r in rows(root, HAIFA):
            gaps = [ns(r[f"ICI{k}"]) for k in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            rec = r["Recording"]
            records[BIRTH, rec].append(Call(i, rec, int(r["SegmentWhale"]), ns(r["TfS"]),
                                           tuple(gaps)))
    return records


def credit(day, calls):
    """Generous screen first, then clock and pulse checks. No extra scoring views."""
    focal, by_tag, links = defaultdict(list), defaultdict(list), defaultdict(list)
    for c in calls:
        by_tag[c.tag].append(c)
        if c.role == 1 and c.complete and len(c.gaps) >= 3:
            focal[len(c.gaps)].append(c)

    def matches(c):
        if not c.complete:
            return []
        return [f for f in focal[len(c.gaps)] if f.tag != c.tag and
                all(abs(x-y) <= 2*MS for x, y in zip(c.gaps, f.gaps))]

    for c in calls:
        if c.role == 1:
            c.disputed = bool(matches(c))
    for c in calls:
        if c.role != 1:
            candidates = matches(c)
            if len(candidates) == 1:
                f = candidates[0]
                if f.name and not f.disputed:
                    links[c.tag, f.tag].append((c, f))
    for pairs in links.values():
        shift = median(c.t-f.t for c, f in pairs)
        aligned = [(c, f) for c, f in pairs if abs(c.t-f.t-shift) <= S]
        if len(aligned) >= 3:
            for c, f in aligned:
                if c.pulse and f.pulse and abs(c.pulse-f.pulse) <= MS//10:
                    c.sender = f.name
    for tag, group in sorted(by_tag.items()):
        loose = Counter(f.tag for (b, a), pairs in links.items() if b == tag for c, f in pairs)
        strict = Counter(c.sender for c in group if c.sender)
        print("credit", day, tag, "rows", len(group), "other", sum(c.role != 1 for c in group),
              "named_B", sum(bool(c.name) for c in group), "disputed", sum(c.disputed for c in group),
              "candidate_A", sum(c.role != 1 and c.complete and len(c.gaps) >= 3 for c in group),
              "links", dict(loose), "screened", sorted(strict.values()))
    return {c.row: pairs for pairs in links.values() for c, _ in pairs}, by_tag


def audit(calls, details, links, by_tag):
    """Post hoc diagnostic within one REC. Pairs can share calls."""
    counts = Counter()
    for a, b in combinations((c for c in calls if c.sender), 2):
        if a.sender != b.sender or abs(a.t-b.t) > 180*S:
            continue
        tight = (abs(a.pulse-b.pulse) <= MS//20 and
                 max(abs(x-y) for x, y in zip(a.gaps[:2], b.gaps[:2])) <= 50*MS)
        counts["pairs"] += 1
        counts["tight"] += int(tight)
        if a.role != b.role:
            counts["split"] += 1
            counts["tight_split"] += int(tight)
            if details:
                print("split", a.rec, a.row, b.row, int(tight))
        if not tight:
            continue
        # Estimate offset without either test call. Keep all original scores.
        pairs = links[a.row]
        source = {c.row: f for c, f in pairs}
        offsets = [c.t-f.t for c, f in pairs if c is not a and c is not b]
        if len(offsets) < 3 or source[a.row] is source[b.row]:
            continue

        def distance(c, f):
            return max(abs(x-y) for x, y in zip(c.gaps, f.gaps, strict=True))

        def unique(c):
            f = source[c.row]
            return distance(c, f) <= MS//5 and sum(
                d.role != 1 and d.complete and len(d.gaps) == len(f.gaps)
                and distance(d, f) <= 2*MS for d in by_tag[c.tag]) == 1

        if not (unique(a) and unique(b)):
            continue
        for seconds in (0, -30, 30):
            offset = median(offsets) + seconds*S
            residuals = [abs(c.t-source[c.row].t-offset)/MS for c in (a, b)]
            if max(residuals) <= 50:
                counts[f"clock_{seconds}"] += 1
                counts[f"split_{seconds}"] += int(a.role != b.role)
                if details:
                    print("clock", seconds, a.rec, a.row, b.row, source[a.row].row,
                          source[b.row].row, int(a.role != b.role), len(offsets), *residuals)
    return counts


@dataclass
class Turn:
    a: Call
    b: Call

    def distance(self, ref):
        return tuple(abs(x-y) for x, y in zip(self.a.gaps[:2], ref.a.gaps[:2]))


def turns(day, calls, flow):
    """Keep earlier answers even if they had no usable history themselves."""
    calls.sort(key=lambda c: c.t)
    starts = Counter(c.t for c in calls)
    marks = sorted((t, c.row) for c in calls for t in accumulate(c.gaps, initial=c.t))
    times = [t for t, _ in marks]

    def collision(c, n):
        for t in accumulate(c.gaps[:n-1], initial=c.t):
            lo, hi = bisect_left(times, t-2*MS), bisect_right(times, t+2*MS)
            if any(row != c.row for _, row in marks[lo:hi]):
                return True
        return False

    def valid(c, n):
        return starts[c.t] == 1 and len(c.gaps) >= n-1 and min(c.gaps[:n-1]) > 0

    last = {}
    for j, b in enumerate(calls):
        if day != BIRTH and b.role != 1:
            continue
        prior, last[b.role] = last.get(b.role), b
        flow["B"] += 1
        if not j or calls[j-1].role == b.role:
            flow["no_switch"] += 1
            continue
        a = calls[j-1]
        if not valid(a, 3) or not valid(b, 2):
            flow["invalid"] += 1
            continue
        if b.t-a.t > 10*S or b.t-a.t-sum(a.gaps[:2]) < 50*MS:
            flow["time"] += 1
            continue
        if b.disputed or collision(a, 3) or collision(b, 2):
            flow["credit_or_collision"] += 1
            continue
        if not (prior and valid(prior, 2) and b.t-prior.t <= 180*S and
                prior.t+prior.gaps[0] < b.t and not prior.disputed and not collision(prior, 2)):
            prior = None
        flow["turn"] += 1
        yield Turn(a, b), prior


def predict(day, events, direct, flow, details):
    history = defaultdict(list)
    for turn, prior in events:
        a, b = turn.a, turn.b
        if direct and not (b.name and a.sender and a.sender != b.name):
            flow["unassigned"] += 1
            continue
        refs = history[b.name if direct else b.role]
        options = [r for r in refs if b.t-r.b.t <= 180*S and r.b.t+r.b.gaps[0] < a.t]
        refs.append(turn)
        if not prior or (direct and prior.name != b.name):
            flow["prior"] += 1
            continue
        best = {}

        def rank(r):
            return sum(turn.distance(r)), -r.b.t

        for r in sorted(options, key=rank):
            if max(turn.distance(r)) <= 50*MS:
                same = (r.a.sender == a.sender) if direct else (r.a.role == a.role)
                best.setdefault(same, r)
        if len(best) < 2:
            flow["only_same" if True in best else "only_other" if best else "neither"] += 1
            continue
        x, y = best[True], best[False]
        analogues = [x, y, min((x, y), key=rank)]
        predictions = [(prior.gap+r.b.gap)/2 for r in analogues] + [prior.gap]
        errors = [abs(p-b.gap) for p in predictions]
        near = bool(a.pulse and x.a.pulse and abs(x.a.pulse-a.pulse) <= MS//20)
        far = bool(a.pulse and y.a.pulse and abs(y.a.pulse-a.pulse) >= MS//10)
        pulse = near and far
        if day != BIRTH:
            flow["pulse_same_near"] += int(near)
            flow["pulse_other_far"] += int(far)
            flow["missing_pulse"] += int(not (a.pulse and x.a.pulse and y.a.pulse))
        flow["reuse_same"] += int(prior is x.b)
        flow["reuse_other"] += int(prior is y.b)
        guards = (x.b.t <= y.b.t, all(max(turn.distance(r)) <= 20*MS for r in (x, y)),
                  b.t-a.t-sum(a.gaps[:2]) >= 500*MS, pulse)
        flow["scored"] += 1
        if details:
            print("case", "tag" if direct else "role", day, b.rec, a.row, b.row, prior.row,
                  x.a.row, x.b.row, y.a.row, y.b.row, b.gap, *predictions,
                  *(round(e, 6) for e in errors), *map(int, guards))
        yield day, b.rec, errors, guards + (prior is not x.b and prior is not y.b,)


def daily(data):
    groups = defaultdict(list)
    for day, _, errors, _ in data:
        groups[day].append(errors)
    return {d: [mean(z) for z in zip(*v)] for d, v in groups.items()}


def savings(data):
    return [other-same for same, other, *_ in daily(data).values()]


def fmt(values):
    return " ".join(f"{v:.6f}" for v in values)


def report(label, data):
    if not data:
        print(label, "no contrasts")
        return
    recs = {(d, r) for d, r, _, _ in data}
    print(label, "date n same other closest repeat wins ties losses")
    for day, row in list(daily(data).items()) + [("average", list(map(mean, zip(*daily(data).values()))))]:
        changes = [round(e[1]-e[0], 6) for d, _, e, _ in data if day in (d, "average")]
        print(label, day, len(changes), fmt(row), sum(v > 0 for v in changes),
              changes.count(0), sum(v < 0 for v in changes))
    g = savings(data)
    tail = sum(sum(s*v for s, v in zip(signs, g)) >= sum(g)-1e-10
               for signs in product((-1, 1), repeat=len(g)))
    print("gain_ms", fmt([mean(g)]), "records", len(recs), "sign_tail", tail, "/", 2**len(g))
    if len(g) > 1:
        drops = [(sum(g)-x)/(len(g)-1) for x in g]
        print("drop_date", fmt([min(drops), max(drops)]))
    if len(recs) > 1:
        drops = [mean(savings([c for c in data if c[:2] != key])) for key in recs]
        print("drop_record", fmt([min(drops), max(drops)]))
    for k, guard in enumerate(("not_newer", "tight", "margin", "pulse")):
        selected = [c for c in data if c[3][k]]
        delta = savings(selected)
        print(guard, len(selected), len(delta), fmt([mean(delta)]) if delta else "-")
    separate = [c for c in data if c[3][-1]]
    if separate:
        print("no_reuse", len(separate), fmt(map(mean, zip(*daily(separate).values()))),
              "gain", fmt([mean(savings(separate))]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    records = load(args.root, args.transfer)
    sets = {"development": list(DEV.values())}
    if args.transfer:
        sets.update(extra=[EXTRA], birth=[BIRTH])
    for name, days in sets.items():
        results = defaultdict(list)
        for day in days:
            groups = [calls for (d, _), calls in records.items() if d == day]
            if day != BIRTH:
                links, by_tag = credit(day, [c for calls in groups for c in calls])
                check = Counter()
                for calls in groups:
                    check.update(audit(calls, args.details, links, by_tag))
                print("label_audit", day, dict(check))
            flow, counts = Counter(), defaultdict(Counter)
            for calls in groups:
                if day in DEV.values() and calls[0].tag not in DEV:
                    continue
                flow["records"] += 1
                flow["series"] += len(calls)
                flow["marks"] += sum(len(c.gaps)+1 for c in calls)
                events = list(turns(day, calls, flow))
                for label in (["role", "tag"] if day != BIRTH else ["role"]):
                    results[label].extend(predict(day, events, label == "tag",
                                                  counts[label], args.details))
            print("flow", day, dict(flow))
            for label, count in counts.items():
                print("selection", day, label, dict(count))
        for label, data in results.items():
            report(name+"-"+label, data)


if __name__ == "__main__":
    main()
