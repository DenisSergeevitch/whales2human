"""Can the ordering of A's first two gaps forecast B's next reversal?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from math import ceil, log
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

HERE = Path(__file__).resolve().parent
DEV = "106a 114b 119a 061b 078a 085a 090a".split()
LATER = "091a 097a 100b 103a 115b 133a 134a".split()
SEC = 10**9  # integer arithmetic, not measurement precision
MS = SEC // 1000
# W02 file times (bend.py) and extended T-207 disputed numbers (depthsign.py)
FLAGS = dict(zip(DEV[:6], (30655, 23390, 33470, 26830, 35600, 34260)))
DISPUTED = {*range(7284, 7289), *range(7452, 7455), *range(7564, 7570),
            *range(8533, 8545), *range(8566, 8574), *range(8610, 8627)}


def checked(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong version of {path.name}")
    return path


def ns(x):
    return round(Decimal(x or 0) * SEC)


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    role: int
    t: int
    gaps: tuple
    pulse: tuple
    disputed: bool

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def ok(self):
        return len(self.gaps) >= 2 and all(10*MS <= x <= 600*MS for x in self.gaps[:2])

    @property
    def third(self):
        return self.t + sum(self.gaps[:2])

    @property
    def diff(self):
        return self.gaps[1] - self.gaps[0]

    @property
    def sign(self):
        return (self.diff > 0) - (self.diff < 0)


def read(root, tags):
    records, labels, ids, units = defaultdict(list), defaultdict(list), {}, {}
    for row in csv.reader((HERE/"lead-runs/inputs.tsv").read_text().splitlines(), delimiter="\t"):
        source, digest, name, _ = row
        if source not in ("S19A", "S01"):
            continue
        with checked(root/name, digest).open(encoding="utf-8-sig", newline="") as f:
            for i, r in enumerate(csv.DictReader(f), 2):
                rec, role, t = r["REC"], int(r["Whale"]), ns(r["TsTo"])
                if source == "S01":
                    labels[rec, t].append(role)
                    continue
                k = int(r["nClicks"])
                c = Call(i, rec, role, t, tuple(ns(r.get(f"ICI{j}")) for j in range(1, k)),
                         tuple(ns(r[f"IPI{j}"]) for j in range(1, 4)),
                         int(r["codaNUM2018"]) in DISPUTED)
                if c.tag in tags:
                    assert r["Tag"] == rec[:6] and role > 0
                    assert float(r["Focal"]) == (role == 1) == (int(r["IDN"]) != 0)
                    if role == 1:
                        assert ids.setdefault(c.tag, r["IDN"]) == r["IDN"]
                        assert units.setdefault(c.tag, r["Unit"]) == r["Unit"]
                records[rec].append(c)
    for block in records.values():
        block.sort(key=lambda x: (x.t, x.line))
    return records, labels, ids, units


def sensor(root, tag):
    rows = (HERE/"frame-qc/files.tsv").read_text().splitlines()
    (record,) = [r for r in rows if r[5:9] == tag]
    name, digest, *_ = record.split()
    fields = ["p", "pitch", "roll", "head"]
    m = loadmat(checked(root/"S06"/name, digest), variable_names=["fs", *fields], squeeze_me=True)
    fs = float(m["fs"])
    assert fs == (12.5 if tag == "134a" else 10)
    trace = np.column_stack([m[k] for k in fields])
    stop = min(len(trace)/fs, FLAGS.get(tag, float("inf"))) - 30
    return trace, fs, round(stop*SEC)


def motion(trace, fs, t):
    def second(end):
        i, j = (ceil(v*fs/SEC) for v in (end-SEC, end))
        if i < 0 or j > len(trace) or not np.isfinite(trace[i:j]).all():
            return None
        data = trace[i:j].astype(float)
        data[:, 2:] = np.unwrap(data[:, 2:], axis=0)
        return np.median(data, axis=0)
    now, old = second(t), second(t-5*SEC)
    if now is None or old is None:
        return None
    change = now - old
    return (*now[:3], *change[:2], abs((change[3]+np.pi) % (2*np.pi)-np.pi))


def issue(calls, i, sensors, offset=0):
    """Only marks through A3. Later context is used separately to audit the call."""
    if not i or calls[i-1].role != 1:
        return "no_prior"
    b, a = calls[i-1:i+1]
    if b.disputed or a.disputed:
        return "disputed"
    if not b.ok or not a.ok or not b.sign or not a.sign:
        return "gaps"
    if a.t-b.t > 8*SEC or a.t-b.third < 100*MS:
        return "spacing"
    if (i > 1 and calls[i-2].t == b.t) or (i+1 < len(calls) and calls[i+1].t <= a.third):
        return "competing"
    trace, fs, stop = sensors
    state = motion(trace, fs, a.t-offset)
    if state is None or a.third >= stop:
        return "sensors"
    previous = next((c for c in reversed(calls[:i-1]) if c.role == 1), None)
    earlier = 0
    if (previous and a.t-previous.t <= 20*SEC and previous.ok
            and previous.third <= a.t and not previous.disputed):
        earlier = previous.sign
    activity = Counter(c.role == 1 for c in calls[:i] if c.t >= a.t-10*SEC)
    rel = b.diff/(b.third-b.t)
    return (log((b.third-b.t)/SEC), rel, abs(rel), b.sign, log((a.third-a.t)/SEC),
            abs(a.diff)/(a.third-a.t), (a.t-b.t)/SEC, activity[True], activity[False],
            earlier, *state)


@dataclass(frozen=True)
class Turn:
    b: Call
    a: Call
    target: Call
    x: tuple

    @property
    def d(self):
        return int(self.a.sign != self.b.sign)

    @property
    def y(self):
        return int(self.target.sign * self.b.sign < 0)

    @property
    def lines(self):
        return self.b.line, self.a.line, self.target.line


def follow(block, i, stop):
    a = block[i]
    c = next((c for c in block[i+1:] if c.role == 1), None)
    if c is None or c.t-a.third > 8*SEC:
        return "missing"
    if c.t-a.third < 100*MS:
        return "early"
    if sum(r.t == c.t for r in block) != 1:
        return "tied"
    if c.disputed:
        return "disputed"
    if not c.ok:
        return "gaps"
    if c.third >= stop:
        return "coverage"
    return c


def build(root, records, tags, offset=0):
    turns = []
    for tag in tags:
        sensors = sensor(root, tag)
        counts, after = Counter(), Counter()
        for rec, block in records.items():
            if rec[2:6] != tag:
                continue
            counts.update(rec=1, calls=len(block), clicks=sum(1+len(c.gaps) for c in block))
            for i, a in enumerate(block):
                if a.role == 1:
                    continue
                x = issue(block, i, sensors, offset)
                if isinstance(x, str):
                    counts[x] += 1
                    continue
                b = block[i-1]
                # Replay blind to all starts after A3, and to all tails and pulse fields.
                prefix = [replace(c, gaps=c.gaps[:2] if c.third <= a.third else (), pulse=())
                          for c in block[:i+1]]
                assert issue(prefix, i, sensors, offset) == x
                swapped = replace(prefix[-1], gaps=prefix[-1].gaps[::-1])
                assert swapped.sign == -a.sign
                assert issue(prefix[:-1]+[swapped], i, sensors, offset) == x
                target = follow(block, i, sensors[2])
                after[int(a.sign != b.sign), target if isinstance(target, str) else "ok"] += 1
                if isinstance(target, Call):
                    turns.append(Turn(b, a, target, x))
        if not offset:
            print("funnel", tag, dict(counts), dict(after))
    return sorted(turns, key=lambda t: (t.a.tag, t.a.t, t.a.line))


def fit(train, test, width):
    """Date-balanced logistic ridge. No held-out rows enter scaling or fitting."""
    counts = Counter(t.a.tag for t in train)
    w = np.array([len(train)/len(counts)/counts[t.a.tag] for t in train])
    x = np.array([t.x[:width] for t in train])
    y = np.array([t.y for t in train])
    avg = np.average(x, weights=w, axis=0)
    sd = np.sqrt(np.average((x-avg)**2, weights=w, axis=0))
    sd[sd < 1e-12] = 1

    def design(z):
        return np.column_stack((np.ones(len(z)), (z-avg)/sd))

    X = design(x)
    beta = np.zeros(X.shape[1])
    ridge = np.diag([0] + [10]*len(avg))
    for _ in range(50):
        p = expit(X @ beta)
        grad = X.T @ (w*(p-y)) + ridge @ beta
        if max(abs(grad)) < 1e-9:
            break
        h = X.T @ ((w*p*(1-p))[:, None]*X) + ridge
        beta -= np.linalg.solve(h, grad)
    else:
        raise ArithmeticError("Logistic fit did not converge")
    return expit(design(np.array([t.x[:width] for t in test])) @ beta)


def crossfit(turns, groups, width=16):
    out = {}
    for tag in sorted({t.a.tag for t in turns}):
        train = [t for t in turns if t.a.tag in DEV and groups[t.a.tag] != groups[tag]]
        test = [t for t in turns if t.a.tag == tag]
        out.update(zip(test, fit(train, test, width), strict=True))
    return out


def pulses(t):
    ipi = []
    for c in (t.b, t.a, t.target):
        v = c.pulse  # integer billionths of a millisecond
        if not SEC <= min(v) <= max(v) <= 7*SEC or max(v)-min(v) > 300*MS:
            return "unrated"
        ipi.append(median(v))
    for i, label in enumerate(("A+target", "B+B", "B+A")):
        x, y = ipi[i-1], ipi[i-2]
        if abs(x-y) <= 50*MS and min(abs(ipi[i]-x), abs(ipi[i]-y)) > 100*MS:
            return label
    return "ambiguous"


def screens(rows, records, labels):
    used, flags = set(), defaultdict(set)
    other = defaultdict(list)
    marks = defaultdict(list)
    for rec, block in records.items():
        for c in block:
            if c.role == 1:
                other[c.tag[:3], len(c.gaps)].append(c)
            now = c.t
            marks[rec].append((c.role, now))
            for v in c.gaps:
                if v <= 0:  # no inferred marks past a missing interval
                    break
                now += v
                marks[rec].append((c.role, now))

    def dual(c):
        return any(u.tag != c.tag and all(abs(i-j) <= 2*MS for i, j in zip(c.gaps, u.gaps))
                   for u in other[c.tag[:3], len(c.gaps)])

    for t in rows:
        b, a, c = t.b, t.a, t.target
        f = flags[t]
        if not used.intersection(t.lines):
            used.update(t.lines)
            f.add("disjoint")
        if min(abs(b.diff), abs(a.diff)) > 2*MS:
            f.add("2ms")
        if min(a.t-b.third, c.t-a.third) >= 250*MS:
            f.add("250ms")
        if not any(abs(v-u) <= 10*MS for r in (b, a, c)
                   for u in (r.t, r.t+r.gaps[0], r.third)
                   for role, v in marks[r.rec] if role != r.role):
            f.add("clear")
        if all(labels[r.rec, r.t] == [r.role] for r in (b, a, c)):
            f.add("S01")
        if min(*b.gaps, *c.gaps) > 0 and not dual(b) and not dual(c):
            f.add("no_dual")
        if pulses(t) == "B+B":
            f.add("pulses")
    return flags


def rotations(rows):
    groups = defaultdict(list)
    for t in rows:
        groups[t.a.rec, t.a.role].append(t)
    alt = {}
    for group in groups.values():
        for t in group:
            alternatives = [u for u in group if u != t]
            if alternatives:
                alt[t] = mean(u.a.sign != t.b.sign for u in alternatives)
    return alt


def report(name, pred, detail=False, rows=False):
    if not pred:
        print(name, 0)
        return
    tags = Counter(t.a.tag for t in pred)
    displaced = rotations(pred)
    stats = []
    for t, p in pred.items():
        q = .9*p+.1*t.d
        r = displaced.get(t, t.d)
        # Mean of losses over all other positions, not loss at their mean.
        shifted = (1-r)*(.9*p-t.y)**2 + r*(.9*p+.1-t.y)**2
        stats.append([(p-t.y)**2, (q-t.y)**2, shifted, (t.d-p)*(t.y-p), (t.d-p)**2])
        if rows:
            print("case" if name == "main" else "local-case", t.a.tag, *t.lines, t.d, t.y, p, q, shifted, pulses(t))
    weights = np.array([1/(len(tags)*tags[t.a.tag]) for t in pred])
    z = np.array(stats)
    base, cue, shift, _, _ = weights @ z
    d = np.array([t.d for t in pred])
    print(name, len(pred), int(d.sum()), sum(t.y for t in pred),
          *(f"{x:.8f}" for x in (base, cue, shift, base-cue, shift-cue)))
    if not detail:
        return
    for mask in (np.ones_like(d), 1-d, d):
        b, c = (weights*mask) @ z[:, 3:]
        w = np.clip(b/c, 0, 1) if c else 0
        print("best weight, gain contribution", w, 2*w*b-w*w*c)
    print("D,Y", dict(Counter((t.d, t.y) for t in pred)),
          "pulses", dict(Counter(pulses(t) for t in pred)),
          "unique calls", len({i for t in pred for i in t.lines}),
          "excerpts", len({t.a.rec for t in pred}))
    for tag in tags:
        report(tag, {t:p for t, p in pred.items() if t.a.tag == tag})
        report("omit-"+tag, {t:p for t, p in pred.items() if t.a.tag != tag})
    report("movable", {t:pred[t] for t in displaced})


def local_rate(t, records):
    before = [c.sign for c in records[t.a.rec] if c.role == 1 and not c.disputed
              and c.ok and c.sign and c.third < t.a.t][-10:]
    return (1 + sum(i != j for i, j in zip(before, before[1:]))) / (1+len(before))


def challenge(pred, all_turns, ids, records):
    groups = defaultdict(list)
    dates = Counter(t.a.tag for t in pred)
    for t in pred:
        groups[t.a.rec, t.a.role].append(t)
    rng = np.random.default_rng(1089)
    null = np.zeros(99999)
    movable = 0
    for key in sorted(groups):
        ts = groups[key]
        a = np.array([t.a.sign for t in ts])
        b = np.array([t.b.sign for t in ts])
        p = np.array([pred[t] for t in ts])
        y = np.array([t.y for t in ts])
        movable += len(ts) * (len(set(a)) > 1)
        losses = [np.mean((.9*p + .1*(np.roll(a, j) != b) - y)**2) for j in range(len(ts))]
        draw = rng.integers(0, len(ts), len(null))
        null += np.array(losses)[draw] * len(ts) / dates[ts[0].a.tag] / len(dates)
    summary = []
    for t, p in pred.items():
        local = local_rate(t, records)
        rate = mean(mean(u.y for u in all_turns if u.a.tag == tag)
                    for tag in sorted({u.a.tag for u in all_turns if u.a.tag in DEV})
                    if ids[tag] != ids[t.a.tag])
        summary.append([(v-t.y)**2 for v in (p, .9*p+.1*t.d, .9*p+.05, rate, local)])
    losses = np.average(summary, axis=0, weights=[1/dates[t.a.tag] for t in pred])
    print("history cue half-vote train-rate local", *losses)
    print("pooled", *np.mean(summary, axis=0))
    print("mixed rows, rotation rank, 2.5/97.5 pct", movable,
          (1+np.sum(null <= losses[1]+1e-12))/100000, *np.quantile(null, [.025, .975]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    parser.add_argument("--later", action="store_true", help="Include already-used later dates")
    args = parser.parse_args()
    tags = DEV+LATER if args.later else DEV
    records, labels, ids, units = read(args.root, tags)
    turns = build(args.root, records, tags)
    earlier = build(args.root, records, tags, SEC)
    print("panel n disagree reversed history cue rotated gain vs-rotation")
    scores = {"main": crossfit(turns, ids), "unit": crossfit(turns, units),
              "no-March2": crossfit([t for t in turns if t.a.tag != "061b"], ids),
              "early-state": crossfit(earlier, ids), "no-state": crossfit(turns, ids, 10)}
    scores["local"] = {t:local_rate(t, records) for t in turns}
    for panel in ([DEV, LATER] if args.later else [DEV]):
        for name, score in scores.items():
            pred = {t:p for t, p in score.items() if t.a.tag in panel}
            detail = name in ("main", "local")
            report(name, pred, detail, detail and args.rows)
            if detail:
                challenge(pred, turns, ids, records)
                flags = screens(pred, records, labels)
                for k in ("disjoint", "2ms", "250ms", "clear", "S01", "no_dual", "pulses"):
                    subset = {t:p for t, p in pred.items() if k in flags[t]}
                    report(k, subset)
                    if subset and k in ("disjoint", "pulses"):
                        challenge(subset, turns, ids, records)


if __name__ == "__main__":
    main()
