"""Can #296's published crops supply #466's two marked clicks in time?"""
import argparse
import hashlib
import json
import math
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import mean

import xlrd

S = 10**9
Q = S//4
MS = S//1000
MARGIN = 150_000
PIN = "bb2698721e3af5fe7b25a5b64c2acdf8cb73839872645abdea2f66538970811e"
RULES = "marks cover-all cover-now picks-all picks-now".split()


def load_sheets(root):
    manifest = Path(__file__).with_name("inputs.sha256").read_text()
    wanted = {name: h for h, name in map(str.split, manifest.splitlines())
              if name.startswith("S04/sw143a_Coda_")}
    sheets = {}
    for k in range(1, 10):
        f = root / f"sw143a_Coda_{k}.xls"
        if hashlib.sha256(f.read_bytes()).hexdigest() != wanted["S04/"+f.name]:
            raise ValueError(f"Unrecognized S04 sheet {k}")
        sheet = xlrd.open_workbook(f).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) != {0, 1} or k == 8:
            print("exclude", k, sheet.nrows-1, "disputed" if k == 8 else "one role")
            continue
        other, wearer = {}, {}
        for line in range(2, sheet.nrows+1):
            row = sheet.row_values(line-1)
            seq = tuple(round(v*S) for v in row[4:] if v != "")
            if len(seq) < 2 or seq[0] < 0 or sorted(set(seq)) != list(seq):
                raise ValueError((k, line, "invalid click times"))
            (wearer if row[1] else other)[line] = seq
        for a, b in product(other.values(), wearer.values()):
            if any(abs(u-v) <= 2*MS for u, v in product(a, b)):
                raise ValueError((k, "role collision"))
        sheets[k] = other, wearer
        print("include", k, len(other), len(wearer))
    sizes = [sum(map(len, rows)) for rows in zip(*sheets.values())]
    if len(sheets) != 5 or sizes != [43, 75]:
        raise ValueError("Check #466 input counts")
    return sheets


def load_crops(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("Expected #296 seed 137 sw143a at 5094822c")
    records = json.loads(raw)
    crops = defaultdict(list)
    tp = fp = fn = 0
    for w in records:
        # Reproduce the benchmark in relative seconds. No deduplication for F1.
        truth = list(w["truth_clicks_s"])
        for p in sorted(w["pred_clicks_s"]):
            j = min(range(len(truth)), key=lambda i: abs(p-truth[i]), default=None)
            if j is not None and abs(p-truth[j]) <= .015:
                truth.pop(j)
                tp += 1
            else:
                fp += 1
        fn += len(truth)
        start = round(w["t0_s"]*S)
        picks = tuple(start+round(v*S) for v in w["pred_clicks_s"])
        k = int(w["stem"].split("_")[-1])
        crops[k].append((start, start+3*S, picks))
    f1 = 2*tp/(2*tp+fp+fn)
    print("benchmark", len(records), tp, fp, fn, f"{f1:.6f}")
    if len(records) != 172 or round(f1, 4) != .9691:
        raise ValueError("Check #296 before using its detections")
    return crops


def availability(seq, crops):
    """Earliest completion of evidence for each possible latest mark, in ns."""
    earlier = []
    for t in seq:
        # At each mark include ideal picks first, then actual model outputs.
        options = [[], []]
        for start, finish, picks in crops:
            if start <= t < finish:
                options[0].append((t, finish))
                options[1].extend((p, finish) for p in picks if abs(p-t) <= 15*MS)
        yield tuple(min((max(a, b) for prev in earlier for u, a in prev[m]
                         for v, b in options[m] if u < v), default=math.inf)
                    for m in range(2))
        earlier.append(options)


@dataclass
class Slot:
    sheet: int
    origin: int
    target: int
    candidate: int
    weight: float
    when: int
    cues: dict

    @property
    def event(self):
        return self.candidate == self.origin

    def flags(self, margin=0):
        cover, pick = [min((v[i] for v in self.cues.values()), default=math.inf)
                       for i in range(2)]
        return (bool(self.cues), cover < math.inf, cover <= self.when+margin,
                pick < math.inf, pick <= self.when+margin)


def comparisons(sheets, lead, crops=None):
    for k, (other, wearer) in sheets.items():
        ids = sorted(wearer, key=lambda i: wearer[i][0])
        waits = {i: (j, wearer[j][0]-wearer[i][-1]) for i, j in zip(ids, ids[1:])}
        if not all(Q < length <= 60*S for _, length in waits.values()):
            raise ValueError("Unexpected wait length")
        support = {i: list(availability(seq, crops[k])) for i, seq in other.items()} if crops else {}
        for origin, (target, elapsed) in waits.items():
            group = []
            for candidate, (_, length) in waits.items():
                if length < elapsed:
                    continue
                t = wearer[candidate][-1]+elapsed-lead
                b = sum(0 < t-seq[-1] < 60*S for seq in wearer.values())
                a, cues = 0, {}
                for i, seq in other.items():
                    n = bisect_left(seq, t)
                    if n < 2:
                        continue
                    age = t-seq[n-1]
                    a += 2*S <= age < 60*S
                    if Q <= age < 2*S:
                        cues[i, n] = support[i][n-1] if crops else (math.inf, math.inf)
                weight = (1+a)**.180 * (1+b)**-.204
                group.append(Slot(k, origin, target, candidate, weight, t, cues))
            yield group


def gain(group, flags):
    denom = sum(s.weight for s in group)
    fraction = sum(s.weight*f for s, f in zip(group, flags))/denom
    event = next(f for s, f in zip(group, flags) if s.event)
    return math.log((.781 if event else 1)/(1-.219*fraction))


def check(groups, lead):
    labels = [[bool(s.cues) for s in g] for g in groups]
    original = mean(gain(g, f) for g, f in zip(groups, labels))
    counts = (len(groups), sum(map(len, groups)), sum(map(sum, labels)),
              sum(len(set(f)) > 1 for f in labels), sum(s.event and bool(s.cues) for g in groups for s in g))
    print("baseline", lead//MS, *counts, f"{original:.6f}")
    if (counts[:2] != (70, 667) or (not lead and counts[2:] != (127, 35, 10))
            or round(original, 6) != (-.004254 if lead else .002279)):
        raise ValueError("Reconcile #466 before testing support")


def report(groups, lead, details):
    slots = [s for g in groups for s in g]
    for actual in (True, False):
        warned = [s for s in slots if s.cues and (s.event or not actual)]
        key = "events" if actual else "slots"
        print("counts", lead, key, *(sum(x) for x in zip(*(s.flags() for s in warned))),
              "unique", len({(s.sheet, i, n) for s in warned for i, n in s.cues}))
        print("cross", lead, key, *sorted(Counter("".join(str(int(y)) for y in s.flags())
                                                 for s in warned).items()))
        for s in warned:
            if actual or (details and not s.event):
                for (i, n), (cover, pick) in sorted(s.cues.items()):
                    print("cue", lead, s.sheet, s.origin, s.target, s.candidate, i, n,
                          cover-s.when, pick-s.when)
    for margin in (-MARGIN, 0, MARGIN):
        flags = [[s.flags(margin) for s in group] for group in groups]
        for j, rule in enumerate(RULES):
            if margin and not rule.endswith("now"):
                continue
            scores = []
            for g, labels in zip(groups, flags):
                f = [z[j] for z in labels]
                scores.append((g[0].sheet, gain(g, f), sum(f),
                               next(int(v) for v, s in zip(f, g) if s.event)))
            for k in [0]+sorted({s.sheet for s in slots}):
                sub = [v for v in scores if not k or v[0] == k]
                rest = [v for v in scores if v[0] != k]
                print("score", lead, margin, rule, k, len(sub), sum(v[2] for v in sub),
                      sum(v[3] for v in sub), f"{mean(v[1] for v in sub):.9f}",
                      f"{mean(v[1] for v in rest):.9f}" if k else "-")
    if details:
        for s in slots:
            print("slot", lead, s.sheet, s.origin, s.target, s.candidate,
                  f"{s.weight:.12f}", *(int(x) for x in s.flags()))


def intervals(seq, n, cutoff):
    """Alternative pairs of intervals for window completion, inclusive integer ends."""
    def bounds(t):
        return max(3*S, t+1), min(t+3*S, cutoff)

    last = bounds(seq[n-1])
    if last[0] > last[1]:
        return
    prior = []
    for t in seq[:n-1]:
        lo, hi = bounds(t)
        if lo > hi:
            continue
        if prior and lo <= prior[-1][1]+1:
            prior[-1] = prior[-1][0], hi
        else:
            prior.append((lo, hi))
    for earlier in prior:
        yield earlier, last


def minimum(choices):
    """One choice per feasible slot. Selected disjoint intervals certify each minimum."""
    best = None
    for selection in product(*choices):
        ends = []
        constraints = {interval for pair in selection for interval in pair}
        for lo, hi in sorted(constraints, key=lambda x: x[1]):
            if not ends or ends[-1] < lo:
                ends.append(hi)
        if best is None or len(ends) < len(best):
            best = ends
    return best


def schedules(sheets, crops, both):
    for k, (other, _) in sheets.items():
        cases = [(lead, s) for lead, groups in both.items() for g in groups
                 for s in g if s.sheet == k and s.cues]
        budget = len(crops[k])
        options = [list(pair for i, n in s.cues
                        for pair in intervals(other[i], n, s.when)) for _, s in cases]
        feasible = [p for p in options if p]
        opt = minimum(feasible)
        fixed = [j*3*S for j in range(1, budget+1)]
        print("budget", k, budget, len(cases), len(cases)-len(feasible),
              math.prod(map(len, feasible)), len(opt))
        for (lead, s), choices in zip(cases, options):
            def covered(ends):
                def seen(t):
                    return any(e-3*S <= t < e <= s.when for e in ends)
                return any(seen(other[i][n-1]) and any(map(seen, other[i][:n-1]))
                           for i, n in s.cues)

            if covered(opt) != bool(choices):
                raise ValueError("Completion certificate failed")
            print("schedule", lead, k, s.origin, s.candidate, int(s.event),
                  int(s.flags()[2]), int(covered(fixed)), int(bool(choices)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheets", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--schedule", action="store_true", help="Compare budgets on the two cutoffs jointly")
    args = parser.parse_args()
    sheets = load_sheets(args.sheets)
    for lead in (0, Q):
        check(list(comparisons(sheets, lead)), lead)
    crops = load_crops(args.predictions)
    both = {lead//MS: list(comparisons(sheets, lead, crops)) for lead in (0, Q)}
    for lead, groups in both.items():
        report(groups, lead, args.details)
    if args.schedule:
        schedules(sheets, crops, both)
