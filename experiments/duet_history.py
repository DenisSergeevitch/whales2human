"""T02. Test the three-to-five second cross-role association at B's onset."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

import xlrd

from .azores_turn import DEV, EXTRA, HASH, S, checked, ns

MS = S // 1000


def bounds(name, n, wrong):
    # Of e wrong own forecasts, k are also wrong for the other voice.
    print(name, "n", n, "cue misses", wrong)
    for e in range(n+1):
        lo, hi = max(0, e+wrong-n), min(e, wrong)
        gains = [(5*(e-k)-3*(wrong-k))/(16*n) for k in (hi, lo)]
        if e == 0 or min(gains) <= 0 <= max(gains) or e == wrong+1:
            print("own misses", e, "possible savings", *gains)


@dataclass
class Call:
    row: int
    b: bool
    time: list
    ipi: float
    label: bool | None
    blocked: bool = False
    surplus: bool = False
    contested: bool = False

    @property
    def t(self):
        return self.time[0]

    @property
    def end(self):
        return self.time[-1]

    @property
    def split(self):
        if len(self.time) != 5:
            return False
        a, b, c, d = [v-u for u, v in zip(self.time, self.time[1:])]
        return (200*MS <= min(a, b) <= max(a, b) <= 320*MS
                and 100*MS <= min(c, d) <= max(c, d) <= 200*MS
                and 5*(a+b) >= 7*(c+d))


def load(root):
    data = defaultdict(list)
    copies = defaultdict(list)
    with checked(root, EXTRA).open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            day = next((v for k, v in DEV.items() if k[:3] == tag[:3]), None)
            if tag == "103a":
                day = "20160412"
            if not day:
                continue
            n = int(r["nClicks"])
            gaps = []
            for j in range(1, min(n, 41)):
                gap = ns(r["ICI"+str(j)])
                if gap <= 0:
                    break
                gaps.append(gap)
            ts = list(accumulate(gaps, initial=ns(r["TsTo"])))
            ipi = [float(r["IPI"+str(j)] or 0) for j in range(1, min(n+1, 41))]
            c = Call(i, float(r["Focal"]) == 1, ts, median([v for v in ipi if v > 0] or [0]),
                     r["guy_coda_type"] == "1+1+3", len(ts) != n)
            c.surplus = any(float(r["IPI"+str(j)] or 0) > 0 for j in range(n+1, 41))
            if c.surplus:
                print("extra pulse", tag, i)
            if c.blocked:
                print("incomplete", tag, i)
            elif c.b and n >= 4:
                for key, prev, other in copies[day, n]:
                    if tag != key and max(abs(x-y) for x, y in zip(gaps, other)) <= 2*MS:
                        prev.blocked = c.blocked = True
                copies[day, n].append((tag, c, gaps))
            if tag in DEV or tag == "103a":
                data[day, r["REC"]].append(c)
    for rel in sorted(HASH):
        if not (rel.startswith("S04/") and rel.endswith(".xls")):
            continue
        path = checked(root, rel)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (path.stem in ("sw140b_Coda_27", "sw143a_Coda_8")
                or not set(sheet.col_values(1)[1:]) <= {0, 1}):
            print("omit", path.stem, sheet.nrows-1)
            continue
        day = "20180520" if path.stem.startswith("sw140") else "20180523"
        for i in range(1, sheet.nrows):
            row = sheet.row_values(i)
            ts = [ns(t) for t in row[4:] if t != ""]
            assert ts == sorted(set(ts)) and len(ts) == row[0]
            data[day, path.stem].append(Call(i+1, bool(row[1]), ts, float(row[3] or 0), None))
    for (day, rec), calls in sorted(data.items()):
        marks = [(t, c.row) for c in calls for t in c.time]
        for c in calls:
            if any(j != c.row and abs(c.t-t) <= 2*MS for t, j in marks):
                c.blocked = True
            c.contested = any(j != c.row and abs(u-t) <= 2*MS for u in c.time for t, j in marks)
            if c.b and any(d.b and c is not d and max(c.t, d.t) <= min(c.end, d.end)
                           for d in calls):
                c.contested = True
        yield day, rec, sorted(calls, key=lambda x: (x.t, x.row))


@dataclass
class Case:
    rec: str
    cue: Call
    last: Call
    target: Call
    history: list
    overlap: bool

    def features(self, labels):
        def form(c):
            return c.label if labels else c.split
        return (form(self.cue), form(self.last), form(self.target),
                .5 + form(self.last) + sum(map(form, self.history)), 2+len(self.history))

    def separated(self):
        a, b = self.cue.ipi, self.target.ipi
        return min(a, b) > 0 and round(abs(a-b), 8) > .10


def select(rec, calls, counts):
    counts.update(files=1, rows=len(calls), blocked=sum(c.blocked for c in calls))
    for i, b in enumerate(calls):
        if not b.b:
            continue
        past = calls[:i]
        h = next((c for c in reversed(past) if c.b), None)
        a = next((c for c in reversed(past) if not c.b and 3*S <= b.t-c.t <= 5*S), None)
        if b.blocked:
            counts["target blocked"] += 1
        elif h is None or b.t-h.t > 9*S:
            counts["no history"] += 1
        elif a is None:
            counts["no cue"] += 1
        elif any(c.blocked and c.t >= min(h.t, a.t) for c in past):
            counts["history blocked"] += 1
        elif max(h.end, a.end) > b.t-S//2:
            counts["unfinished"] += 1
        else:
            history = []
            for c in reversed(past):
                if c.blocked or b.t-c.t > 30*S:
                    break
                if c is not a and c.end <= b.t-S//2 and sum(x.b == c.b for x in history) < 3:
                    history.append(c)
            overlap = any(not c.b and not c.blocked and c.t <= b.end and b.t <= c.end
                          for c in calls)
            counts["eligible"] += 1
            yield Case(rec, a, h, b, history, overlap)


def score(cases, labels):
    losses = []
    by_file = defaultdict(list)
    for c in cases:
        a, h, y, num, den = c.features(labels)
        p, q = .25+.5*h, .25+.5*a
        losses.append([(x-y)**2 for x in (.5, q, p, (p+q)/2, num/den, (num+a)/(den+1),
                                          (num+h)/(den+1), num/(den+1))])
        by_file[c.rec].append((a, h, y))
    rot = []
    for group in by_file.values():
        if len(group) < 2:
            continue
        for i, (a, h, y) in enumerate(group):
            observed = (.25+.25*(a+h)-y)**2
            null = mean((.25+.25*(x+h)-y)**2 for j, (x, _, _) in enumerate(group) if j != i)
            rot.append(null-observed)
    return list(map(mean, zip(*losses))), rot


def report(title, groups, labels=False, details=False):
    totals, rotations = {}, []
    print(title)
    for day, cases in sorted(groups.items()):
        if not cases:
            print(day, 0)
            continue
        scores, rot = score(cases, labels)
        totals[day] = scores
        if rot:
            rotations.append(mean(rot))
        table = Counter()
        for c in cases:
            a, h, y, num, den = c.features(labels)
            table[a, y] += 1
            if a != h:
                table["A" if a == y else "B"] += 1
            if details:
                print("case", day, c.rec, c.cue.row, c.last.row, c.target.row, int(a), int(h),
                      int(y), num, den, int(c.overlap), int(c.separated()),
                      *[int(z.contested) for z in (c.cue, c.last, c.target)])
        print(day, len(cases), "11 10 01 00 A B", *[table[k] for k in
              ((1, 1), (1, 0), (0, 1), (0, 0), "A", "B")], "loss", *rounded(scores),
              "rot", len(rot), round(mean(rot), 7) if rot else None)
    if not totals:
        return
    print("equal dates", len(totals), *rounded(map(mean, zip(*totals.values()))),
          "rot save", mean(rotations) if rotations else None)
    if len(totals) > 1:
        for day in totals:
            rem = [v for k, v in totals.items() if k != day]
            print("omit", day, *rounded(mean(v[j]-v[j+1] for v in rem) for j in (2, 4)))


def rounded(values):
    return [round(x, 7) for x in values]


def challenge(group):
    cases = sum(group.values(), [])
    for field in ("cue", "target"):
        pairs = [(r.label, r.split) for c in cases if (r := getattr(c, field)).label is not None]
        print(field, "named and W03", Counter(pairs))
    for label, fn in [
        ("no contested marks", lambda c: not (c.cue.contested or c.last.contested
                                              or c.target.contested)),
        ("strict pulse", lambda c: c.separated() and not (c.cue.surplus or c.target.surplus)),
        ("no extra fields", lambda c: not (c.cue.surplus or c.target.surplus)),
    ]:
        report(label, {k: list(filter(fn, v)) for k, v in group.items()})
    deleted = []
    for rec in sorted({c.rec for c in cases}):
        rest = [[c for c in v if c.rec != rec] for v in group.values()]
        avg = list(map(mean, zip(*(score(v, False)[0] for v in rest if v))))
        deleted.append((avg[2]-avg[3], avg[4]-avg[5]))
    print("delete file", len(deleted), "ranges", [(min(x), max(x)) for x in zip(*deleted)])


def waveform_check(root, days):
    # Reuse the #108 screen verbatim, selecting the lagged cue as its entrant.
    from types import SimpleNamespace
    from .early_entry import audio

    data, rows, gains = defaultdict(dict), [], []
    for day, cases in days.items():
        for c in cases:
            a, h, y, _, _ = c.features(False)
            if day.startswith("2018") and a != h:
                for r in (c.cue, c.target):
                    data[day, c.rec][r.row] = (r.b, r.time)
                rows.append(SimpleNamespace(day=day, rec=c.rec, entrant=c.cue.row,
                                            target=c.target.row, y=y))
                gains.append((.25+.5*h-y)**2 - .25)
    audio(root, data, rows, gains)


def main(root, details, dev, audio):
    # Binary reductions of Schulz Tables 5.4 and 5.6. See manual tally in report.
    bounds("Group of Seven", 69, 5)
    bounds("Unit T", 125, 8)
    counts, days = defaultdict(Counter), defaultdict(list)
    for day, rec, calls in load(root):
        if day not in DEV.values() and dev:
            continue
        days[day].extend(select(rec, calls, counts[day]))
    for day in sorted(counts):
        print(day, dict(counts[day]))
    for title, chosen in (("initial", True), ("later", False)):
        group = {k: v for k, v in days.items() if (k in DEV.values()) == chosen}
        if not group:
            continue
        report(title, group, details=details)
        for label, fn in [
            ("overlap", lambda c: c.overlap),
            ("outside", lambda c: not c.overlap),
            ("pulse", lambda c: c.separated()),
            ("five", lambda c: len(c.cue.time) == len(c.target.time) == 5),
            ("already matched", lambda c: c.last.end < c.cue.t and c.last.split == c.cue.split),
            ("prior disagreed", lambda c: c.last.end < c.cue.t and c.last.split != c.cue.split),
        ]:
            report(title+" "+label, {k: list(filter(fn, v)) for k, v in group.items()})
        report(title+" named type", {k: v for k, v in group.items() if k < "2018"}, True)
        challenge(group)
    if audio:
        waveform_check(root, days)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args()
    main(args.root, args.details, args.dev, args.audio)
