"""One forecast per wearer start, after an independent recount of #269."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate
from math import log, log1p
from pathlib import Path
from statistics import mean, pstdev
from types import SimpleNamespace

import numpy as np
import xlrd

from .early_entry import DAYS, EXTRA, HASH, MS, S, audio, checked, ns

DIALOGUE = "S01/sperm-whale-dialogues.csv"
ORIGINAL = "106a 114b 119a 061b 078a 085a 090a".split()


def fit(x, y, test):
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    z = (x - mu)/sd
    # Centring leaves the intercept unpenalized. Append an identity for ridge 1.
    beta = np.linalg.lstsq(np.vstack([z, np.eye(x.shape[1])]),
                           np.r_[y-y.mean(), np.zeros(x.shape[1])], rcond=None)[0] / sd
    return y.mean()+(test-mu) @ beta, beta


def reproduce(root):
    """Match the original exposure unit before switching to distinct targets."""
    files = defaultdict(list)
    with checked(root, DIALOGUE).open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[2:6] not in ORIGINAL:
                continue
            n = int(r["nClicks"])
            gaps = [float(r["ICI"+str(j)]) for j in range(1, n)]
            t, d = float(r["TsTo"]), sum(gaps)
            ok = n >= 3 and 0 < min(gaps) and max(gaps) <= 1
            files[rec].append(SimpleNamespace(t=t, end=t+d, row=i, role=r["Whale"],
                                              x=log(d/(n-1)) if ok else None))
    pairs = []
    for rec, calls in sorted(files.items()):
        calls.sort(key=lambda c: (c.t, c.row))
        for a in calls:
            others = [c for c in calls if c.role != a.role]
            if a.x is None or any(a.t <= c.t <= a.end or c.t < a.end < c.end for c in others):
                continue
            b = next((c for c in others if a.end < c.t <= a.end+10), None)
            if not b or b.x is None:
                continue
            last = [c for c in others if c.role == b.role and 0 < a.t-c.t <= 60]
            if not last or last[-1].x is None:
                continue
            recent = [c for c in calls if 0 < a.t-c.t <= 30]
            own = sum(c.role == a.role for c in recent)
            shared = [c.x for c in recent if c.x is not None]
            x = [last[-1].x, log1p(min(a.t-c.t for c in others if c.t < a.t)),
                 len(recent)-own, own, log(b.t-a.end)]
            pairs.append((rec[2:6], a.row, b.row, b.x, x, a.x, mean(shared) if shared else None))
    for use_mean in [False, True]:
        p = [r for r in pairs if not use_mean or r[6] is not None]
        tags = np.array([r[0] for r in p])
        y = np.array([r[3] for r in p])
        x = np.array([r[4]+([r[6]] if use_mean else [])+[r[5]] for r in p])
        multiplicity = Counter(Counter(r[2] for r in p).values())
        print("#269", "with mean" if use_mean else "original", len(p),
              "unique targets", sum(multiplicity.values()), "multiplicities", dict(multiplicity))
        gains = []
        for tag in ORIGINAL:
            test = tags == tag
            losses = []
            for v in [x[:, :-1], x]:
                pred, _ = fit(v[~test], y[~test], v[test])
                losses.append(np.mean((y[test]-pred)**2))
            gains.append(losses[0]-losses[1])
            print(tag, test.sum(), len({r[2] for r in p if r[0] == tag}),
                  *np.round(losses, 7), round(gains[-1], 7))
        print("equal date gain", mean(gains))


@dataclass
class Call:
    row: int
    role: int
    marks: list
    blocked: bool = False
    contested: bool = False

    @property
    def t(self):
        return self.marks[0]

    @property
    def tempo(self):
        return log((self.marks[-1]-self.t)/(S*(len(self.marks)-1)))


def read(root, dev):
    files, copies = defaultdict(list), defaultdict(list)
    for path in ([DIALOGUE] if dev else [DIALOGUE, EXTRA]):
        with checked(root, path).open(newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                tag = r["REC"][2:6]
                if path == EXTRA:
                    if r["Tag"] != "sw103a":
                        continue
                    day = "20160412"
                    assert (r["Whale"] == "1") == (float(r["Focal"]) == 1)
                else:
                    day = next((v for k, v in DAYS.items() if k[:3] == tag[:3]), None)
                    if not day:
                        continue
                gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
                c = Call(i, int(r["Whale"]), list(accumulate(gaps, initial=ns(r["TsTo"]))))
                if path == DIALOGUE:
                    if c.role == 1 and len(gaps) >= 3:
                        peers = copies[day, len(gaps)]
                        for other, prev, v in peers:
                            if tag != other and max(abs(x-y) for x, y in zip(v, gaps)) <= 2*MS:
                                prev.blocked = c.blocked = True
                        peers.append((tag, c, gaps))
                    if tag not in DAYS:
                        continue
                files[day, r["REC"]].append(c)
    if not dev:
        for path in sorted(HASH):
            if not (path.startswith("S04/") and path.endswith(".xls")):
                continue
            f = checked(root, path)
            sheet = xlrd.open_workbook(str(f)).sheet_by_index(0)
            if (f.stem in ("sw140b_Coda_27", "sw143a_Coda_8")
                    or not set(sheet.col_values(1)[1:]) <= {0, 1}):
                print("omit", f.stem, sheet.nrows-1)
                continue
            day = "20180520" if f.stem.startswith("sw140") else "20180523"
            for j in range(1, sheet.nrows):
                r = sheet.row_values(j)
                ts = [ns(t) for t in r[4:] if t != ""]
                assert len(ts) == r[0]
                files[day, f.stem].append(Call(j+1, int(r[1]), ts))
    for (day, rec), calls in sorted(files.items()):
        marks = [(t, c.row) for c in calls for t in c.marks]
        for c in calls:
            gaps = [v-u for u, v in zip(c.marks, c.marks[1:])]
            if (len(gaps) < 2 or not 0 < min(gaps) <= max(gaps) <= S
                    or any(j != c.row and abs(t-c.t) <= 2*MS for t, j in marks)):
                c.blocked = True
            if day.startswith("2018"):
                c.contested = any(j != c.row and abs(u-t) <= 2*MS for t, j in marks for u in c.marks)
                if c.role == 1 and any(z.role == 1 and z is not c and
                                       max(c.t, z.t) <= min(c.marks[-1], z.marks[-1]) for z in calls):
                    c.contested = True
        yield day, rec, sorted(calls, key=lambda c: (c.t, c.row))


@dataclass
class Case:
    day: str
    rec: str
    a: list
    b: list
    target: Call

    def features(self):
        a, b = self.a[-1], self.b[-1]
        x = [c.tempo for c in self.b]
        return [b.tempo, mean(x), pstdev(x), log(len(b.marks)), len(self.a), len(x),
                log((self.target.t-a.t)/S), log((self.target.t-b.t)/S),
                a.tempo, mean(c.tempo for c in self.a[:-1])]


def select(day, rec, calls, counts):
    counts.update(files=1, rows=len(calls), blocked=sum(c.blocked for c in calls))
    for i, target in enumerate(calls):
        if target.role != 1:
            continue
        if target.blocked:
            counts["target blocked"] += 1
            continue
        t = target.t
        a, b = [], []
        for c in reversed(calls[:i]):
            if c.t < t-30*S or c.blocked:
                break
            if c.marks[-1] <= t-S//2:
                (b if c.role == 1 else a).append(c)
        if min(len(a), len(b)) < 2:
            counts["short history"] += 1
            continue
        counts["eligible"] += 1
        yield Case(day, rec, a[::-1], b[::-1], target)


NAMES = "repeat own latest older background constant rotated"


def predict(train, test):
    x = np.array([c.features() for c in train+test])
    y = np.array([c.target.tempo for c in train])
    data, hold = x[:len(train)], x[len(train):]
    predictions = [hold[:, 0]]
    for cols in [slice(8), slice(9), [*range(8), 9], slice(10)]:
        pred, beta = fit(data[:, cols], y, hold[:, cols])
        predictions.append(pred)
    # Mean loss over every nonzero within-file rotation. Scores need no
    # exchangeability assumption. File means deliberately include later rows.
    actual = np.array([c.target.tempo for c in test])
    errors = (np.array(predictions).T-actual[:, None])**2
    constant = np.zeros(len(test))
    shifted = np.full(len(test), np.nan)
    groups = defaultdict(list)
    for i, c in enumerate(test):
        groups[c.day, c.rec].append(i)
    for ids in groups.values():
        u = hold[ids, -1]
        z = pred[ids]-beta[-1]*u-actual[ids]
        constant[ids] = (z+beta[-1]*u.mean())**2
        if len(ids) > 1:
            shifted[ids] = np.mean([(z+beta[-1]*np.roll(u, k))**2 for k in range(1, len(ids))], 0)
    return np.column_stack([errors, constant, shifted]), np.array(predictions).T, beta[-1]


def summarize(label, cases, loss, mask):
    days = np.array([c.day for c in cases])
    rows = []
    for day in sorted(set(days[mask])):
        v = loss[(days == day) & mask]
        rows.append(v[:, :6].mean(0))
    if not rows:
        print(label, "empty")
        return
    avg = np.mean(rows, 0)
    print(label, mask.sum(), "dates", len(rows), "errors", *np.round(avg, 7),
          "gain vs own/latest", *np.round(avg[1:3]-avg[4], 7))
    return avg[1:3]-avg[4]


def report(train, cases, details, root, refit=False):
    days = np.array([c.day for c in cases])
    files = np.array([c.rec for c in cases])
    losses, preds = [], []
    for day in sorted(set(days)):
        group = [c for c in cases if c.day == day]
        fit_rows = [c for c in train if c.day != day]
        v, p, slope = predict(fit_rows, group)
        print(day, len(group), len(set(c.rec for c in group)), "slope", round(slope, 6),
              "errors", *np.round(v[:, :6].mean(0), 7))
        losses.extend(v)
        preds.extend(p)
    loss = np.array(losses)
    assert list(days) == sorted(days)
    print(NAMES)
    all_rows = np.ones(len(cases), bool)
    same = np.array([len(c.b[-1].marks) == len(c.target.marks) for c in cases])
    one = np.array([len({x.role for x in c.a}) == 1 for c in cases])
    for name, mask in [("all", all_rows), ("one A role", one),
                       ("same B count", same), ("different B count", ~same)]:
        summarize(name, cases, loss, mask)
    ok = np.isfinite(loss[:, -1])
    eligible = [loss[(days == d) & ok, 4:].mean(0) for d in sorted(set(days[ok]))]
    if eligible:
        print("rotatable", sum(ok), "dates", len(eligible), "background constant rotated",
              *np.round(np.mean(eligible, 0), 7))
    for day in sorted(set(days)):
        summarize("without "+day, cases, loss, days != day)
        if refit:
            remain = [c for c in cases if c.day != day]
            reduced = []
            for other in sorted(set(days)-{day}):
                fit_rows = [c for c in remain if c.day != other]
                hold = [c for c in remain if c.day == other]
                reduced.extend(predict(fit_rows, hold)[0])
            summarize("refit without "+day, remain, np.array(reduced), np.ones(len(remain), bool))
    for f in sorted(set(files)):
        summarize("omit "+f, cases, loss, files != f)
    gains = loss[:, 2]-loss[:, 4]
    data, rows, savings = defaultdict(dict), [], []
    for i, c in enumerate(cases):
        if details or i in (np.argmin(gains), np.argmax(gains)):
            print("case", c.day, c.rec, c.target.row, ",".join(str(k.row) for k in c.a),
                  ",".join(str(k.row) for k in c.b), c.target.tempo, *preds[i], gains[i])
        if root and c.day.startswith("2018"):
            if any(k.contested for k in c.a+c.b+[c.target]):
                print("contested", c.rec, c.target.row)
            older = c.a[-2]
            for k in (older, c.target):
                data[c.day, c.rec][k.row] = (k.role == 1, k.marks)
            rows.append(SimpleNamespace(day=c.day, rec=c.rec, entrant=older.row,
                                        target=c.target.row, y=c.target.tempo < c.b[-1].tempo))
            savings.append(gains[i])
    if rows:
        audio(root, data, rows, savings)


def main(root, dev, details, check):
    reproduce(root)
    counts, train, later = defaultdict(Counter), [], []
    for day, rec, calls in read(root, dev):
        group = train if day in DAYS.values() else later
        group.extend(select(day, rec, calls, counts[day]))
    for day, count in sorted(counts.items()):
        print("counts", day, dict(count))
    print("development")
    report(train, train, details, None, True)
    if not dev:
        print("later")
        report(train, later, details, root if check else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--audio", action="store_true")
    args = parser.parse_args()
    main(args.root, args.dev, args.details, args.audio)
