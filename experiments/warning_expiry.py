"""T02 #405. Reconstruct #398's incoming alerts and compare their timing."""
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, pairwise, product
from math import comb
from pathlib import Path
from statistics import mean

NS = 10**9
MS = 10**6
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {"106", "114", "119", "061", "078", "085", "090"}
# Release times and 30 s guard as in #398, revision 51ba3e9.
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}


def log(*args):
    print(*args, file=sys.stderr)


@dataclass(frozen=True)
class Call:
    tag: str
    rec: str
    line: int
    uid: int
    wearer: bool
    valid: bool
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]


def read(path, disputed):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S19A table")
    views = defaultdict(set)
    candidates = defaultdict(list)
    calls = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = row["Tag"][2:]
            date = datetime.strptime(row["Date"][-4:]+tag[:3], "%Y%j").date()
            views[date].add(tag)
            fields = ["TsTo"] + ["ICI"+str(k) for k in range(1, min(int(row["nClicks"]), 41))]
            clicks = tuple(accumulate(round(Decimal(row[key])*NS) for key in fields))
            wearer = int(row["Whale"]) == 1
            valid = row["Focal"] == ("1.0" if wearer else "0.0")
            calls[tag].append(Call(tag, row["REC"], line, int(row["codaNUM2018"]),
                                   wearer, valid, clicks))
            if wearer and valid and 4 <= int(row["nClicks"]) <= 41:
                gaps = tuple(b-a for a, b in pairwise(clicks))
                candidates[date, len(gaps)].append((tag, line, gaps))
    # Post hoc credit audit across all recorders before choosing a view.
    links = 0
    for same in candidates.values():
        for (a, i, x), (b, j, y) in combinations(same, 2):
            if a != b and all(abs(s-t) <= 2*MS for s, t in zip(x, y)):
                disputed.update((i, j))
                links += 1
    log("possible dual credits", links, "pairs touching", len(disputed), "rows")
    for day in sorted(views):
        tag = min(views[day])
        yield tag, calls[tag]


def category(d):
    return "E" if d < 0 else "U" if d <= 250*MS else "L"


@dataclass(frozen=True)
class Trial:
    a: Call
    lines: tuple
    due: int
    wait: int
    early: int | None
    ongoing: bool
    between: bool
    ambiguity: bool

    @property
    def group(self):
        return category(self.due)

    @property
    def soon(self):
        return int(self.wait <= 250*MS)

    def export(self):
        print(self.a.tag, self.a.line, *self.lines, self.due, self.wait, self.group,
              self.early if self.early is not None else "NA", self.soon,
              int(self.ongoing), int(self.between), int(self.ambiguity), sep="\t")


def select(tag, data, counts):
    marks = sorted(t for call in data for t in call.clicks)
    end = (RELEASE.get(tag, 10**9)-30)*NS
    blocks = defaultdict(list)
    for r in data:
        blocks[r.rec].append(r)

    def isolated(t, margin):
        return bisect_right(marks, t+margin)-bisect_left(marks, t-margin) == 1

    for seq in blocks.values():
        seq.sort(key=lambda r: (r.t, r.uid))
        for i, a in enumerate(seq):
            if a.wearer:
                continue
            counts["incoming"] += 1
            now = a.t + 10*MS
            if not a.valid or now >= end or not isolated(a.t, 10*MS):
                counts["label, release or onset"] += 1
                continue
            history = [b for b in seq[:i] if b.wearer and b.valid]
            if len(history) < 2:
                counts["short history"] += 1
                continue
            first, last = history[-2:]
            interval = last.t-first.t
            if not NS <= interval <= 8*NS or a.t-last.t > 8*NS:
                counts["interval or age"] += 1
                continue
            # No clipping of a negative prediction at the decision.
            due = last.t+interval-now
            counts["eligible"] += 1
            b = next((r for r in seq[i+1:] if r.wearer and r.t > now), None)
            if b is None or b.t-now > 6*NS:
                counts["no marked return in horizon"] += 1
                continue
            if not b.valid or b.t >= end or not isolated(b.t, 2*MS):
                counts["unclear target"] += 1
                continue
            counts["scored"] += 1
            early = int(b.t < a.clicks[1]) if len(a.clicks) > 1 and a.clicks[1] > now else None
            yield b.uid, Trial(a, (first.line, last.line, b.line), due, b.t-now, early,
                               any(max(r.clicks) >= a.t for r in history),
                               any(now < r.t < b.t for r in seq),
                               any(not isolated(r.t, 2*MS) for r in (first, last)))


def bucket(rows, group, endpoint):
    return [x for r in rows if r.group in group and (x := getattr(r, endpoint)) is not None]


def contrast(rows, endpoint):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r.a.tag].append(r)
    daily = {}
    null = {Fraction(): Fraction(1)}
    for tag, part in sorted(by_day.items()):
        u, e = (bucket(part, g, endpoint) for g in "UE")
        if not u or not e:
            continue
        daily[tag] = mean(map(Fraction, u))-mean(map(Fraction, e))
        # Supplement: exact reference under uniform relabelling within date,
        # preserving the two group sizes and total positive outcomes.
        n, m, hits = len(u), len(e), sum(u)+sum(e)
        update = defaultdict(Fraction)
        for j in range(max(0, hits-m), min(n, hits)+1):
            diff = Fraction(j, n)-Fraction(hits-j, m)
            prob = Fraction(comb(n, j)*comb(m, hits-j), comb(n+m, hits))
            for prior, weight in null.items():
                update[prior+diff] += weight*prob
        null = update
    if not daily:
        return None, []
    observed = sum(daily.values())
    signs = [sum(x) for x in product(*[(v, -v) for v in daily.values()])]
    tail = sum(x >= observed for x in signs)
    shuffle = sum(prob for diff, prob in null.items() if diff >= observed)
    log(endpoint, "dates", len(daily), "mean", f"{float(mean(daily.values())):+.6f}",
        "sign tail", tail, "/", len(signs), "relabel tail", f"{float(shuffle):.6f}")
    omit = [(observed-v)/(len(daily)-1) for v in daily.values()] if len(daily) > 1 else []
    if omit:
        log("omit", *(f"{tag} {float(value):+.6f}" for tag, value in zip(daily, omit)))
    return mean(daily.values()), omit


def describe(label, rows, detail=False):
    def counts(group):
        a, b = (bucket(rows, group, key) for key in ("early", "soon"))
        return f"{sum(a)}/{len(a)} {sum(b)}/{len(b)}"
    log(label, *(counts(g) for g in ("U", "E", "UE", "L")))
    if detail:
        early, omit = contrast(rows, "early")
        fixed, _ = contrast(rows, "soon")
        return early, omit, fixed


def main(path):
    counts, unique = Counter(), {}
    disputed = set()
    for tag, data in read(path, disputed):
        counts["all starts"] += len(data)
        for target, trial in select(tag, data, counts):
            if target not in unique or trial.a.t < unique[target].a.t:
                unique[target] = trial
    rows = sorted(unique.values(), key=lambda r: r.a.line)
    log(counts, "distinct", len(rows))
    known = [bucket(rows, g, "early") for g in ("UE", "L")]
    if ([counts[k] for k in ("eligible", "scored")] != [639, 493] or len(rows) != 402
            or [(sum(v), len(v)) for v in known] != [(21, 61), (21, 341)]):
        raise ValueError("Check parent denominators before interpreting this split")
    for r in rows:
        r.export()
    alerts = [r for r in rows if r.group != "L"]
    log("REC labels", len({r.a.rec for r in rows}), "alert REC labels",
        len({r.a.rec for r in alerts}))
    log("alerts by (before2, fixed)", Counter((r.early, r.soon) for r in alerts))
    log("tag, then before2/n and fixed/n for upcoming, expired, pooled, later")
    tags = Counter(r.a.tag for r in rows if r.group != "L")
    for tag in sorted({r.a.tag for r in rows}):
        describe(tag, [r for r in rows if r.a.tag == tag])
    for label, flag in [("development", True), ("other dates", False)]:
        describe(label, [r for r in rows if (r.a.tag[:3] in DEV) == flag])
    early, omit, fixed = describe("all", rows, True)
    enough = len(omit) >= 3 and min(len(bucket(rows, g, "early")) for g in "UE") >= 10
    log("verdict", "inconclusive" if not enough or fixed is None else
        "pass" if early >= Fraction(1, 10) and fixed > 0 and min(omit) > 0 else "fail")
    largest = tags.most_common(1)[0][0]
    describe("without "+largest, [r for r in rows if r.a.tag != largest], True)
    screened = [r for r in rows if not (r.ongoing or r.between or r.ambiguity)]
    describe("screened", screened, True)
    for name, source in (("credit audit", rows), ("both screens", screened)):
        describe(name, [r for r in source if disputed.isdisjoint(r.lines)], True)
    block = Counter(r.a.rec for r in rows if r.group != "L").most_common(1)[0][0]
    describe("without excerpt "+block, [r for r in rows if r.a.rec != block], True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
