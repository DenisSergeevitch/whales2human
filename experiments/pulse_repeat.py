"""Disjoint IPI contrasts on annotated A-B-A returns. Python 3.11+, stdlib."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {"sw106a": "2014-04-16", "sw114a": "2014-04-24", "sw119a": "2014-04-29",
         "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
         "sw090a": "2015-03-31"}
LIMIT = D("0.10")


def rows(path: Path, digest: str):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong release for {path.name}, see SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as file:
        for i, row in enumerate(csv.DictReader(file), 1):
            if row["REC"][:6] in DATES:
                yield i, row


def onset(row):
    return D(row["TsTo"])


def gap(row, k):
    return D(row[f"ICI{k}"] or 0)


def pulse(row, k):
    return D(row[f"IPI{k}"] or 0)


def valid(value):
    return value.is_finite() and 1 <= value <= 7


def contrast(left, right, k):
    """Signed difference of two means and the larger within-call range."""
    a, b, c, d = (pulse(r, i) for r in (left, right) for i in (k, k + 1))
    if not all(map(valid, (a, b, c, d))):
        return None, None
    return (c + d - a - b) / 2, max(abs(a - b), abs(c - d))


def opening(pair):
    """Only REC/onset-linked rows, ICI1, IPI1 and IPI2. No length filter."""
    (a, u), (z, v) = pair
    if any(gap(x, 1) <= 0 or gap(x, 1) != gap(y, 1) for x, y in pair):
        return "first gap", None, None
    if onset(a) + gap(a, 1) > onset(z) + gap(z, 1):
        return "not visible", None, None
    delta, spread = contrast(u, v, 1)
    if delta is None:
        return "opening IPI", None, None
    return ("flag" if abs(delta) > LIMIT else "unflagged"), delta, spread


def outcome(pair):
    if any(int(r["nClicks"]) < 4 for both in pair for r in both):
        return "short", None
    if any(gap(x, i) <= 0 or gap(x, i) != gap(y, i)
           for x, y in pair for i in (2, 3)):
        return "later gaps", None
    delta, _ = contrast(pair[0][1], pair[1][1], 3)
    return ("measured" if delta is not None else "later IPI"), delta


def verdict(early, late):
    if abs(late) <= D("0.05"):
        return "close"
    if abs(late) <= LIMIT:
        return "middle"
    return "hit" if early * late > 0 else "opposite"


def gaps(row):
    return tuple(gap(row, i) for i in range(1, int(row["nClicks"])))


def overrun(row):
    return any(valid(pulse(row, i)) for i in range(int(row["nClicks"]) + 1, 41))


def strict_marks(pair, triple):
    for x, y in pair:
        n = int(x["nClicks"])
        if int(y["nClicks"]) != n or gaps(x) != gaps(y):
            return False
        if any(valid(pulse(y, i)) != (i <= n) for i in range(1, 41)):
            return False
    return all(onset(x) + sum(gaps(x)) < onset(y) for x, y in zip(triple, triple[1:]))


@dataclass(frozen=True)
class Trial:
    rec: str
    role: int
    ids: tuple[int, int, int]
    early: D
    spread: D
    late: D
    strict: bool
    overrun: bool

    @property
    def day(self):
        return DATES[self.rec[:6]]

    @property
    def ends(self):
        return self.ids[0], self.ids[2]

    @property
    def flag(self):
        return abs(self.early) > LIMIT

    @property
    def hit(self):
        return verdict(self.early, self.late) == "hit"


def evaluate(source, marks):
    groups = defaultdict(list)
    for i, row in source.items():
        groups[row["REC"]].append(i)
    counts, paths, trials = Counter(), {}, []
    for rec, ids in sorted(groups.items()):
        ids.sort(key=lambda i: (onset(source[i]), i))
        starts = Counter(onset(source[i]) for i in ids)
        for key in zip(ids, ids[1:], ids[2:]):
            triple = [source[i] for i in key]
            a, _, z = triple
            roles = [int(x["Whale"]) for x in triple]
            if min(roles) <= 0 or not roles[0] == roles[2] != roles[1]:
                counts["other roles"] += 1
                continue
            if any(starts[onset(x)] > 1 for x in triple):
                counts["tied"] += 1
                continue
            if onset(z) - onset(a) > 16:
                counts["late return"] += 1
                continue
            ends = key[0], key[2]
            matches = [marks.get((rec, onset(x)), []) for x in (a, z)]
            if any(len(h) != 1 for h in matches):
                status = "missing" if not all(matches) else "multiple"
                counts[status] += 1
                paths[ends] = status
                continue
            pair = [(a, matches[0][0]), (z, matches[1][0])]
            status, early, spread = opening(pair)
            counts[status] += 1
            paths[ends] = status
            if early is None:
                continue
            reason, late = outcome(pair)
            counts[status, reason] += 1
            paths[ends] += "/" + (verdict(early, late) if late is not None and status == "flag"
                                   else reason)
            if late is not None:
                trials.append(Trial(rec, roles[0], key, early, spread, late,
                                    strict_marks(pair, triple),
                                    any(overrun(y) for _, y in pair)))
    return trials, counts, paths, groups


def substitutes(t, trials, large_only=False):
    """One outcome per alternative pair, irrespective of its opening direction."""
    return [verdict(t.early, s.late) == "hit" for s in trials
            if t.rec == s.rec and t.role == s.role and set(t.ends).isdisjoint(s.ends)
            and (not large_only or abs(s.late) > LIMIT)]


def disjoint(trials):
    used = set()
    for t in trials:  # REC then onset, including unflagged trials
        if used.isdisjoint(t.ids):
            used.update(t.ids)
            yield t


def rates(name, flags, controls=None):
    by_day = defaultdict(list)
    for t in flags:
        by_day[t.day].append(t)
    scores, gains = [], []
    print(name, sum(t.hit for t in flags), "/", len(flags), "dates", len(by_day),
          "REC", len({t.rec for t in flags}), "A calls", len({i for t in flags for i in t.ends}))
    for day in sorted(by_day):
        group = by_day[day]
        scores.append(mean(t.hit for t in group))
        line = f"{day} {sum(t.hit for t in group)}/{len(group)}"
        if controls is not None:
            null = mean(mean(controls[t]) for t in group)
            gains.append(scores[-1] - null)
            line += f" substitute {null:.6f}"
        print(line)
    for label, values in (("precision", scores), ("gain", gains)):
        if values:
            omitted = [mean(values[:i] + values[i+1:]) for i in range(len(values))
                       if len(values) > 1]
            span = f"{min(omitted):.6f} to {max(omitted):.6f}" if omitted else "NA"
            print(label, f"{mean(values):.6f}", "delete one", span)
    if gains:
        print("substitute", f"{mean(scores) - mean(gains):.6f}")


def visible_before(x, y, deadline):
    visible = [t for t in accumulate(gaps(x), initial=onset(x)) if t <= deadline]
    return len(visible) >= 2 and visible[-1] < onset(y)


def prior_flags(source, marks, groups):
    """Reconstruct #176 after scoring, including its original whole-call selection."""
    windows, linked, old = [], 0, set()
    for rec, ids in groups.items():
        starts = Counter(onset(source[i]) for i in ids)
        for key in zip(ids, ids[1:], ids[2:], ids[3:]):
            calls = [source[i] for i in key]
            a, b, c, d = calls
            if not (a["Whale"] == c["Whale"] != b["Whale"] == d["Whale"]):
                continue
            if any(starts[onset(r)] != 1 or not gaps(r) for r in calls):
                continue
            deadline = onset(c) + gap(c, 1)
            if onset(c) - onset(a) > 16 or not 0 < onset(d) - deadline <= 5:
                continue
            if not visible_before(a, b, deadline) or not visible_before(b, c, deadline):
                continue
            windows.append(key)
            medians = []
            for x in calls:
                hits = marks.get((rec, onset(x)), [])
                if len(hits) != 1 or x["nClicks"] != hits[0]["nClicks"] or gaps(x) != gaps(hits[0]):
                    break
                values = [pulse(hits[0], i) for i in range(1, 41)]
                good = [v for v in values if v.is_finite() and v > 0 and v != 65535]
                if len(good) < 3:
                    break
                medians.append(median(good))
            if len(medians) == 4:
                linked += 1
                for i in (0, 1):
                    if abs(medians[i] - medians[i+2]) > LIMIT:
                        old.add((key[i], key[i+2]))
    ids = "".join(",".join(map(str, w)) + "\n" for w in sorted(windows))
    expected = "985dcf4f103ed2815475af9726ba799135ff06539b3f1c42df35befb9940d149"
    if hashlib.sha256(ids.encode()).hexdigest() != expected or (linked, len(old)) != (75, 27):
        raise ValueError("Prior samples differ from #24 or #176")
    return old


def run(dialogues, retagged, details):
    source = dict(rows(dialogues, S01))
    marks = defaultdict(list)
    for _, r in rows(retagged, S19A):
        marks[r["REC"], onset(r)].append(r)
    trials, counts, paths, groups = evaluate(source, marks)
    flags = [t for t in trials if t.flag]
    controls = {t: substitutes(t, trials) for t in flags}
    all_marks = [r for group in marks.values() for r in group]
    print("S01", len(source), "REC", len(groups), "S19A", len(all_marks),
          "overruns", sum(map(overrun, all_marks)))
    print("Screen", dict(counts))
    print("Candidates", len(paths), "scorable", len(trials), "flags touching overrun",
          sum(t.overrun for t in flags))
    print("date candidates issued scorable-flags")
    for tag, day in DATES.items():
        labels = [p for (i, _), p in paths.items() if source[i]["REC"][:6] == tag]
        print(day, len(labels), sum(p.startswith("flag/") for p in labels),
              sum(t.day == day for t in flags))
    print("Outcomes", dict(Counter(verdict(t.early, t.late) for t in flags)))
    n, hits = counts["flag"], sum(t.hit for t in flags)
    print(f"Pooled bounds with missing flags {hits}/{n} to {hits + n - len(flags)}/{n}")
    rates("Primary", flags)
    rates("Same REC and role", [t for t in flags if controls[t]], controls)
    rates("No reuse", [t for t in disjoint(trials) if t.flag])
    rates("Stable", [t for t in flags if t.spread <= D("0.30")])
    rates("Strict marks", [t for t in flags if t.strict])
    large = {t: substitutes(t, trials, large_only=True) for t in flags if abs(t.late) > LIMIT}
    rates("Post hoc direction only", [t for t in large if large[t]], large)
    old = prior_flags(source, marks, groups)
    print("#176", dict(Counter(paths[k] for k in sorted(old))))
    if details:
        print("S01 endpoints, path, delta12, delta34 (ms), substitute hits/count, prior status")
        measured = {t.ends: t for t in trials}
        for key, path in sorted(paths.items()):
            t = measured.get(key)
            extra = ""
            if t:
                other = controls.get(t, [])
                extra = f" {t.early} {t.late} {sum(other)}/{len(other)}"
            print(*key, path + extra, "#176" if key in old else "-")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dialogues", type=Path)
    parser.add_argument("retagged", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.dialogues, args.retagged, args.details)
