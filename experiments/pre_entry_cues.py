"""Recover paired S19A openings with the wearer entry and later marks hidden."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MS, S = 10**6, 10**9


def ns(x):
    return round(Decimal(x or "0") * S)


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    focal: str
    marks: tuple
    complete: bool

    @property
    def start(self):
        return self.marks[0]


def read(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S19A at aab40e2b")
    streams = defaultdict(lambda: defaultdict(list))
    with path.open(encoding="utf-8", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            n, tag = int(r["nClicks"]), r["Tag"]
            marks = [ns(r["TsTo"])]
            for k in range(1, min(n, 41)):
                d = ns(r[f"ICI{k}"])
                if d <= 0:
                    break
                marks.append(marks[-1] + d)
            day = r["Date"][-4:] + "-" + tag[2:5]
            streams[day][tag].append(Row(i, tag, r["Focal"], tuple(marks), len(marks) == n))
    return streams


def links(left, right, full):
    """Full #762 targets or prefix-only references, unique in the supplied pools."""
    def gaps(row):
        t = row.marks if full else row.marks[:4]
        if len(t) >= 4 and (not full or row.complete):
            return tuple(y-x for x, y in zip(t, t[1:]))
    other = [(y, gaps(y)) for y in right]
    edges = []
    for a in left:
        g = gaps(a)
        if g:
            for b, h in other:
                if h and len(g) == len(h) and all(abs(x-y) <= 2*MS for x, y in zip(g, h)):
                    edges.append((a, b))
    degree = Counter(r for edge in edges for r in edge)
    return [(a, b) for a, b in edges if degree[a] == degree[b] == 1]


def fits(c, d, lag, k, width):
    delta = [y-x for x, y in zip(c.marks[:k], d.marks[:k])]
    return abs(delta[0]-lag) <= width*MS and max(delta)-min(delta) <= 4*MS


def sample(streams):
    """Reimplement the 2 ms reference in #762 (dc007ca4), including both local gates."""
    targets, cases = 0, []
    for day, tags in sorted(streams.items()):
        for left, right in combinations(tags.values(), 2):
            edges = links(left, right, True)
            for a, b in edges:
                if {a.focal, b.focal} != {"1.0", "0.0"}:
                    continue
                if not any(x != a and abs(x.start-a.start) <= 60*S and abs(y.start-b.start) <= 60*S
                           and abs(x.start-a.start-y.start+b.start) <= 100*MS for x, y in edges):
                    continue
                if a.focal == "0.0":
                    a, b = b, a
                targets += 1
                cues = [z for z in tags[a.tag] if z.focal == "0.0" and 0 < a.start-z.start <= S]
                if not cues:
                    continue
                c = max(cues, key=lambda z: z.start)
                if sum(z.start == c.start for z in cues) != 1:
                    continue
                k = len(c.marks)
                ds = [z for z in tags[b.tag] if 0 < b.start-z.start <= S and c.complete
                      and z.complete and k >= 3 and len(z.marks) == k
                      and fits(c, z, b.start-a.start, k, 50)]
                cases.append((day, a, b, c, ds[0] if len(ds) == 1 else None))
    counts = (targets, len(cases), sum(d is not None for *_, d in cases),
              sum(d.focal == "1.0" for *_, d in cases if d))
    if counts != (140, 32, 21, 12):
        raise ValueError(counts)
    print("targets, entries, references, reciprocal", *counts)
    return sorted(cases, key=lambda x: (x[0], x[1].start, x[1].tag, x[1].line))


def clock(left, right, c, ta, tb):
    u = [x for x in left if c.start-x.start <= 60*S and len(x.marks) >= 4
         and x.marks[3] < min(c.start, ta)]
    v = [x for x in right if tb-x.start <= 60*S and len(x.marks) >= 4
         and x.marks[3] < tb-1100*MS]
    prior = sorted(links(u, v, False), key=lambda e: -e[0].start)
    if not prior or (len(prior) > 1 and prior[0][0].start == prior[1][0].start):
        return None
    return prior[0]


def predict(c, right, ta, tb, lag, k=3, width=50):
    if len(c.marks) < k or (ta is not None and c.marks[k-1] >= ta):
        return "late-A"
    if lag is None:
        return "no-clock"
    pool = [d.line for d in right if len(d.marks) >= k and (tb is None or d.marks[k-1] < tb)
            and fits(c, d, lag, k, width)]
    return pool[0] if len(pool) == 1 else ("multiple" if pool else "none")


def last_start(rows, cutoff):
    past = [r for r in rows if r.start < cutoff]
    if not past:
        return "none"
    top = max(r.start for r in past)
    best = [r.line for r in past if r.start == top]
    return best[0] if len(best) == 1 else "multiple"


def scores(case, tags):
    _, a, b, c, d = case
    left, right = tags[a.tag], tags[b.tag]
    t, u = a.start, b.start
    pair = clock(left, right, c, t-100*MS, u)
    lag = pair[1].start-pair[0].start if pair else None

    def test(k=3, guard=100, width=50, offset=lag):
        return predict(c, right, t-guard*MS, u-guard*MS, offset, k, width)

    guesses = dict(onset=test(1), two=test(2), main=test(), entryLag=test(offset=u-t),
                   uncensored=predict(c, right, None, None, lag), guard0=test(guard=0),
                   guard200=test(guard=200), width100=test(width=100))
    decoys = sum(isinstance(test(offset=lag-j*S), int) for j in range(1, 11)) if pair else 0
    f = Counter(clock=int(bool(pair)), decoys=decoys)
    # Post hoc baseline. B's truncation point already reveals the entry window.
    guesses["lastB"] = last_start(right, u-100*MS)
    guesses["gatedB"] = guesses["lastB"] if c.start < t-100*MS else "late-A"
    if lag is not None and c.start < t-100*MS:
        shifts = [test(1, offset=lag-j*S) for j in range(1, 11)]
        f.update(shifted=len(shifts), unique=sum(isinstance(v, int) for v in shifts),
                 correct=shifts.count(d.line) if d else 0)
    if d:
        on = guesses["onset"] == d.line
        for key in ("lastB", "gatedB"):
            other = guesses[key] == d.line
            f["gain-"+key] = int(on and not other)
            f["loss-"+key] = int(other and not on)
        for k in (0, 1, 2, -1):
            visible = c.marks[k] < t-100*MS and d.marks[k] < u-100*MS
            f["visible" + ("last" if k == -1 else str(k+1))] = int(visible)
        f["five"] = int(len(c.marks) == 5)
        f["all_at_match"] = int(guesses["main"] == d.line and f["visiblelast"])
        f["decoy_trials"] = 10 * int(lag is not None and c.marks[2] < t-100*MS)
        for key, x in guesses.items():
            f[key] = int(x == d.line)
            f["wrong-"+key] = int(isinstance(x, int) and x != d.line)
    return f, guesses, pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    streams = read(args.csv)
    rows, windows, missing = [], defaultdict(list), Counter()
    cases = sample(streams)
    if args.details:
        print("day entries(A,B) cues(A,B) B-credit [anchor] onset two main entryLag",
              "uncensored guard0 guard200 width100 decoys lastB gatedB")
    for case in cases:
        day, a, b, c, d = case
        f, g, pair = scores(case, streams[day])
        if args.details:
            print(day, a.line, b.line, c.line, d.line if d else "-", d.focal if d else "-",
                  [x.line for x in pair] if pair else [], *list(g.values())[:8], f["decoys"],
                  g["lastB"], g["gatedB"])
            if d:
                leads = [(z.start - w.marks[k])/MS for z, w in ((a, c), (b, d))
                         for k in (0, 1, 2, -1)]
                print("leads-ms", a.line, *leads)
        if not d:
            missing.update({k: int(isinstance(v, int)) for k, v in g.items()})
            missing.update(f)
            continue
        separate = all(abs(x.start-t) >= S for x in (a, b) for t in windows[x.tag])
        if separate:
            for x in (a, b):
                windows[x.tag].append(x.start)
        rows.append((day, d.focal, separate, f, g["main"]))
    print("no unique full reference, returns only", dict(missing))
    print("group n clock visible(1,2,3,last) correct", *g)
    cols = ["clock", "visible1", "visible2", "visible3", "visiblelast", *g]
    dates = sorted({r[0] for r in rows})
    groups = {"all": rows, "reciprocal": [r for r in rows if r[1] == "1.0"],
              "disjoint": [r for r in rows if r[2]]}
    for day in dates:
        groups[day] = [r for r in rows if r[0] == day]
        groups["omit-"+day] = [r for r in rows if r[0] != day]
    extra = ["gain-lastB", "loss-lastB", "gain-gatedB", "loss-gatedB", "shifted", "unique", "correct"]
    for name, group in groups.items():
        sums = sum((r[3] for r in group), Counter())
        print(name, len(group), *(sums[k] for k in cols))
        if name in ("all", "reciprocal") or args.details:
            print("  wrong among returns", {k: sums["wrong-"+k] for k in g})
            print("  five marks", sums["five"], "all visible at main hit", sums["all_at_match"],
                  "three-mark decoy returns / eligible", sums["decoys"], "/", sums["decoy_trials"])
            print("  onset check", {k: sums[k] for k in extra})
    print("main abstentions", dict(Counter(r[-1] for r in rows if isinstance(r[-1], str))))


if __name__ == "__main__":
    main()
