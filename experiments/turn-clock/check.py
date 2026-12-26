"""Independent next-start replay from CSV, using exact rational times."""
from collections import Counter, defaultdict, namedtuple
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

FORK = {"sw078a", "sw085a", "sw090b"}
Call = namedtuple("Call", "time line who ticks tag block focal")
Trial = namedtuple("Trial", "day x r o active outcome lag")
Vote = namedtuple("Vote", "stage pick")
STAGES = ("short", "deadline", "started", "template", "usable")
LABELS = ("R", "O", "X", "fourth", "tie", "absent")


def load(file, digest, lf=False):
    raw = file.read_bytes()
    assert sha256(raw.replace(b"\r\n", b"\n") if lf else raw).hexdigest() == digest
    with file.open(encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def inputs(root):
    maor = load(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv",
                "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    cet = load(root / "S01/sperm-whale-dialogues.csv",
               "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    cat = load(root / "S01/DominicaCodas.csv",
               "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    deploy = load(Path("experiments/behaviour-labels/deployments.csv"),
                  "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    days = {m["codaNUM2018"].removesuffix(".0"): m["Date"].replace("/", "-") for m in cat}
    votes = defaultdict(Counter)
    for m in maor:
        key = m["codaNUM2018"].removesuffix(".0")
        if key in days:
            votes[m["Tag"]][days[key]] += 1
    dates = {tag: max(count, key=count.get) for tag, count in votes.items()}
    bounds = {m["tag"]: (F(m["on_whale_s"]), F(m["off_whale_s"])) for m in deploy}
    spans = {tag: bounds["sw"+day[-2:]+"_"+tag[2:]] for tag, day in dates.items()}
    return maor, cet, dates, spans


def calls(raw, drop_one=False):
    for line, m in enumerate(raw, 2):
        n = int(m["nClicks"])
        if n == 1 and drop_one:
            continue
        rec = m["REC"]
        tag = m.get("Tag", rec[:6])
        block = (tag, rec, int(m.get("Bout", -1)))
        ticks = [F(m["TsTo"])]
        for j in range(1, n):
            gap = F(m.get("ICI"+str(j)) or 0)
            if gap <= 0:
                break
            ticks.append(ticks[-1]+gap)
        yield Call(ticks[0], line, int(m["Whale"]), tuple(ticks), tag, block,
                   F(m.get("Focal") or -1))


def trials(seq, dates, spans):
    blocks = defaultdict(list)
    multiplicity = Counter((x.tag, x.time) for x in seq)
    for x in sorted(seq):
        blocks[x.block].append(x)
    for block in blocks.values():
        nearby = Counter(x.time for x in block)
        for i, x in enumerate(block):
            t = x.time
            on, off = spans[x.tag]
            if multiplicity[x.tag, t] != 1 or t-7 < on or t+4 >= off:
                continue
            history = defaultdict(list)
            for y in reversed(block[:i]):
                if y.time <= t-7:
                    break
                if y.who != x.who:
                    history[y.who].append(y)
            if len(history) != 2:
                continue
            recent, older = history.values()
            r, o = recent[0], older[0]
            if nearby[r.time] != 1 or nearby[o.time] != 1:
                continue
            active = "O" if len(older) > len(recent) else "R"
            label, lag = "absent", None
            if i+1 < len(block) and block[i+1].time <= t+4:
                y = block[i+1]
                lag = y.time-t
                label = {r.who: "R", o.who: "O", x.who: "X"}.get(y.who, "fourth")
                if nearby[y.time] > 1:
                    label = "tie"
            yield Trial(dates[x.tag], x, r, o, active, label, lag)


def choose(row, k, delay=F(1, 10)):
    x = row.x
    if len(x.ticks) < k:
        return Vote("short", "R")
    issue = x.ticks[k-1]+delay
    if issue >= x.time+4:
        return Vote("deadline", "R")
    if row.lag is not None and issue >= x.time+row.lag:
        return Vote("started", "R")

    def pattern(call):
        v = [z-call.time for z in call.ticks[:k] if z <= issue]
        if len(v) == k:
            return [a/v[-1] for a in v[1:-1]]

    a, b, c = [pattern(call) for call in (x, row.r, row.o)]
    if b is None or c is None:
        return Vote("template", "R")
    change = sum(abs(v-w)-abs(v-u) for v, w, u in zip(a, c, b))
    return Vote("usable", "O" if change < 0 else "R")


def metrics(row, k):
    stage, pred = choose(row, k)
    y = row.outcome
    return tuple(map(int, (y == "R", y == pred, y == row.active,
                           y == "O" and pred == "O", y == "R" and pred == "O",
                           y == "O" and stage == "usable",
                           y == "O" and stage in ("usable", "template"))))


def show(name, seq, by_day=False):
    print(name, len(seq), *[sum(d.outcome == y for d in seq) for y in LABELS])
    for k in (3, 5):
        counts = Counter(choose(d, k).stage for d in seq)
        scores = defaultdict(list)
        for d in seq:
            scores[d.day].append(metrics(d, k))
        totals = [sum(col) for col in zip(*(metrics(d, k) for d in seq))]
        means, positive, possible = [], 0, 0
        for day, rows in sorted(scores.items()):
            r, m, act, gain, loss, cap, cap_time = dayhits = list(map(sum, zip(*rows)))
            if by_day:
                print(k, day, len(rows), *dayhits)
            means.append([F(z, len(rows)) for z in (m-r, m-act, cap, cap_time)])
            positive += m > r
            possible += cap > 0
        print(name, k, *(counts[s] for s in STAGES), "hits", *totals,
              "days", len(scores), positive, possible,
              "avg", *(f"{float(mean(c)):+.8f}" for c in zip(*means)))


def key(row):
    return row.x.tag, tuple((v.time, v.who) for v in (row.x, row.r, row.o))


def cross(one, two):
    a, b = ({key(d): d for d in seq} for seq in (one, two))
    assert len(a) == len(one) and len(b) == len(two)
    both = a.keys() & b.keys()
    print("common left-only right-only outcome-change", len(both), len(a)-len(both),
          len(b)-len(both), sum(a[i].outcome != b[i].outcome for i in both))
    for k in (3, 5):
        pairs = [(choose(a[i], k), choose(b[i], k)) for i in both]
        print(k, "stage-change usable-change prediction-change",
              sum(x.stage != y.stage for x, y in pairs),
              sum((x.stage == "usable") != (y.stage == "usable") for x, y in pairs),
              sum(x.pick != y.pick for x, y in pairs))
    for name, bank in [("common-S19A", a), ("common-S01", b)]:
        show(name, [bank[i] for i in both])


def recheck(maor, cet, spans):
    """Hold T-3048 fixed while changing the table searched for B's return."""
    ids = defaultdict(set)
    for m in maor:
        if F(m["Focal"] or -1) == 1:
            ids[m["Tag"]].add(int(m["IDN"]))
    base, copies = defaultdict(list), defaultdict(list)
    mult = Counter()
    for a in sorted(calls(maor)):
        base[a.block].append(a)
        mult[a.tag, a.time] += 1
    joins = defaultdict(list)
    for a in sorted(calls(cet)):
        copies[a.block].append(a)
        joins[a.tag, a.time, a.who].append(a)

    def marked(x, alt):
        if alt:
            hits = joins[x.tag, x.time, x.who]
            if len(hits) != 1:
                return None
            x, = hits
        seq = (copies if alt else base)[x.block]
        ys = [r for r in seq if x.time < r.time <= x.time+4]
        event = min((r.time for r in ys if (r.who == 1 if alt else r.focal == 1)), default=None)
        if not alt and any(y.focal == -1 and (event is None or y.time <= event) for y in ys):
            return None
        if event is None:
            if any(x.time+4 < y.time <= x.time+34 for y in seq):
                return (0, 0)
            return None
        return (1, int(sum(y.time <= event for y in ys) == 1))

    starts, repeats = {}, {}
    for seq in base.values():
        for i, x in enumerate(seq):
            owner = ids[x.tag]
            if len(owner) != 1 or owner.intersection({0, 9999}):
                continue
            on, off = spans[x.tag]
            if x.focal != 0 or mult[x.tag, x.time] != 1 or x.time-7 < on or x.time+4 >= off:
                continue
            past = seq[:i]
            others = {y.who for y in past if y.focal == 0}
            if len(others) != 1 or any(y.focal == -1 for y in past):
                continue
            hist = [y for y in past if y.time > x.time-7]
            if not any(y.focal == 0 for y in hist) or hist[-1].focal != 1:
                continue
            b = hist[-1]
            if b.time == hist[-2].time:
                continue
            v = [u for u in b.ticks if u < x.time]
            store = repeats if x.who in others else starts
            store[x] = (len(v), x.time-b.time, x.time-v[-1])
    print("T-3048 eligible", len(starts), len(repeats))
    for alt in (False, True):
        effects = []
        for x, (k, age, gap) in starts.items():
            refs = [r for r, (j, a, g) in repeats.items()
                    if r.tag == x.tag and k == j and abs(a-age) <= F(1, 4) and abs(g-gap) <= F(1, 10)]
            if not refs:
                continue
            cx = marked(x, alt)
            known = [result for r in refs if (result := marked(r, alt)) is not None]
            missing = sum(len(joins[z.tag, z.time, z.who]) != 1 for z in [x]+refs)
            print(x.tag, "S01" if alt else "S19A", "cue Y,Z", cx, "controls", len(refs),
                  "known", len(known), "hits", *map(sum, zip(*known)), "bad S01 joins", missing)
            if cx is not None and known:
                effects.append([F(t)-mean(map(F, v)) for t, v in zip(cx, zip(*known))])
        print("T-3048 mean Y,Z", *[f"{float(mean(z)):+.8f}" for z in zip(*effects)])


def run(root):
    maor, cet, dates, spans = inputs(root)
    base = list(trials(list(calls(maor)), dates, spans))
    print("sample n", *LABELS)
    print("sample k", *STAGES, "hits R rhythm active gained lost cap time-cap",
          "days n gained possible avg vs-R vs-active cap time-cap")
    anchors = {key(row) for row in base if row.x.line in {823, 861, 1239, 1351, 1779, 2954}}
    for name, raw, drop in [("S19A", maor, False), ("S01", cet, False),
                            ("S01-no-single", cet, True)]:
        rows = list(trials(list(calls(raw, drop)), dates, spans))
        show(name, rows, by_day=True)
        fork = [r for r in rows if r.x.tag in FORK]
        show(name+"-FORK", fork, by_day=True)
        if name == "S19A":
            show(name+"-FORK-X", [r for r in fork if r.x.focal == 1])
            show(name+"-FORK-RO", [r for r in fork if 1 in (r.o.focal, r.r.focal)])
            for k in (3, 5):
                for ms in (0, 300):
                    result = [choose(d, k, F(ms, 1000)) for d in rows]
                    print(k, "margin-ms", ms, "usable hits",
                          sum(v.stage == "usable" for v in result),
                          sum(v.pick == d.outcome for v, d in zip(result, rows)))
            common = Counter()
            for d in rows:
                votes = [choose(d, k) for k in (3, 5)]
                if all(v.stage == "usable" for v in votes):
                    common[tuple(int(v.pick == d.outcome) for v in votes)] += 1
            print("both usable, correct at 3 and 5", sorted(common.items()))
        show(name+"-no-March2", [r for r in rows if r.day != "02-03-2015"])
        for d in sorted((r for r in rows if key(r) in anchors), key=lambda d:d.x.line):
            print(name, "anchor", d.x.line, d.x.tag, d.outcome, float(d.lag) if d.lag else "-",
                  *[v.stage+"/"+v.pick for v in [choose(d, 3), choose(d, 5)]])
        if name != "S19A":
            cross(base, rows)
    recheck(maor, cet, spans)


if __name__ == "__main__":
    run(Path(sys.argv[1]))
