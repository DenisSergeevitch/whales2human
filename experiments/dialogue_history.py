"""T-152. Forecast four cumulative click counts from earlier openings. See dialogue-history-plan.md."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path

import numpy as np

S = 10**9
TOL = 2_000_000
TAGS = dict(zip("106a 114b 119b 061b 078a 085a 090a".split(),
                "20140416 20140424 20140429 20150302 20150319 20150326 20150331".split()))
TRANSFER = ("20160412", "20180520", "20180523")
BIRTH = "20230708"
RETAG = "dswp-2014-2016-retagged-maor-2025.csv"
MODELS = "repeat own latest mean ordered swapped"


def ns(t):
    return round(float(t) * S)


@dataclass
class Call:
    row: int
    role: int
    times: list

    @property
    def t(self):
        return self.times[0]

    @property
    def gaps(self):
        return tuple(b-a for a, b in zip(self.times, self.times[1:]))

    @property
    def counts(self):
        return np.array([bisect_right(self.times, self.t+k*S//4)-1 for k in range(1, 5)])


def read(root, transfer):
    records, focal = defaultdict(list), defaultdict(list)
    hashes = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    files = [(sha, name) for sha, name in map(str.split, hashes)
             if name.endswith("dialogues.csv") or (transfer and name.startswith(("S04/", "S05/")))]
    if transfer:
        import xlrd
        files.append(("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", RETAG))

    def store(day, rec, call, keep=True):
        if keep:
            records[day, rec].append(call)
        if day != BIRTH and call.role == 1 and len(call.times) >= 3:
            focal[day, len(call.times)].append((rec[:6], call.gaps))

    for sha, name in files:
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(f"Check release of {name}")
        if name.startswith("S04/"):
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if not set(sheet.col_values(1)[1:]) <= {0, 1}:
                print("excluded nonbinary", path.stem, sheet.nrows-1)
                continue
            keep = path.stem not in ("sw140b_Coda_27", "sw143a_Coda_8")
            if not keep:
                print("excluded disputed", path.stem, sheet.nrows-1)
            day = "20180523" if path.stem.startswith("sw143") else "20180520"
            for j in range(1, sheet.nrows):
                r = sheet.row_values(j)
                store(day, path.stem, Call(j+1, int(r[1]), [ns(t) for t in r[4:] if t != ""]), keep)
            continue
        with path.open(newline="") as stream:
            for i, r in enumerate(csv.DictReader(stream), 2):
                keep = True
                if "SegmentWhale" in r:
                    day, rec, role = BIRTH, r["Recording"], int(r["SegmentWhale"])
                    start = ns(r["TfS"])
                    gaps = [ns(r[f"ICI{k}"]) for k in range(1, 40)]
                    while gaps and gaps[-1] == 0:
                        gaps.pop()
                else:
                    rec = r["REC"]
                    if name == RETAG:
                        if r["Tag"] != "sw103a":
                            continue
                        day = TRANSFER[0]
                        role = 1 if float(r["Focal"]) == 1 else int(r["Whale"])
                    else:
                        tag = rec[2:6]
                        day = next((d for t, d in TAGS.items() if t[:3] == tag[:3]), None)
                        if day is None:
                            continue
                        keep = tag in TAGS
                        role = int(r["Whale"])
                    start = ns(r["TsTo"])
                    gaps = [ns(r[f"ICI{k}"]) for k in range(1, int(float(r["nClicks"])))]
                store(day, rec, Call(i, role, list(accumulate(gaps, initial=start))), keep)
    return records, focal


@dataclass
class Case:
    day: str
    rec: str
    rows: tuple
    timing: list
    counts: np.ndarray
    echo: bool


def close(g, h):
    return all(abs(a-b) <= TOL for a, b in zip(g, h, strict=True))


def select(day, rec, calls, focal, n):
    calls.sort(key=lambda c: c.t)
    starts = [c.t for c in calls]
    tied = Counter(starts)
    marks = sorted((t, c.row) for c in calls for t in c.times)
    times = [t for t, _ in marks]

    def collision(c):
        for t in c.times:
            if t > c.t+S:
                break
            lo, hi = bisect_left(times, t-TOL), bisect_right(times, t+TOL)
            if any(row != c.row for _, row in marks[lo:hi]):
                return True
        return False

    def disputed(c):
        return any(tag != rec[:6] and close(c.gaps, g)
                   for tag, g in focal[day, len(c.times)])

    for j, b in enumerate(calls):
        if day != BIRTH and b.role != 1:
            continue
        if not j or calls[j-1].role == b.role:
            n["no_switch"] += 1
            continue
        a = calls[j-1]
        if not 1_050_000_000 <= b.t-a.t <= 10*S:
            n["lag"] += 1
            continue
        past = calls[bisect_left(starts, b.t-60*S):j]
        other = [c for c in past if c.role == a.role][-3:]
        own = [c for c in past if c.role == b.role][-1:]
        if len(other) < 3 or not own:
            n["history"] += 1
            continue
        window = other + own + [b]
        if any(tied[c.t] > 1 or len(c.times) < 2 or min(c.gaps) <= 0 for c in window):
            n["invalid"] += 1
            continue
        if any(disputed(c) for c in (own[0], b)):
            n["credit"] += 1
            continue
        if any(collision(c) for c in window):
            n["collision"] += 1
            continue
        echo = any(len(x.times) >= 3 and len(y.times) >= 3 and close(x.gaps[:2], y.gaps[:2])
                   for x, y in product(other, [own[0], b]))
        timing = [(b.t-c.t)/S for c in window[:-1]] + [sum(c.t >= b.t-10*S for c in past)]
        n["scored"] += 1
        yield Case(day, rec, tuple(c.row for c in window), timing,
                   np.stack([c.counts for c in window]), echo)


def project_counts(v):
    """Pool adjacent decreasing blocks, then enforce the lower bound."""
    blocks = []
    for x in v:
        blocks.append((x, 1))
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            b, n = blocks.pop()
            a, m = blocks.pop()
            blocks.append(((a*m+b*n)/(m+n), m+n))
    return [max(0., x) for x, n in blocks for _ in range(n)]


def forecast(cases, train, test, project):
    old, middle, last, own, y = np.stack([c.counts for c in cases]).transpose(1, 0, 2)
    timing = np.array([c.timing for c in cases])
    x = np.column_stack((own, timing, last, (old+middle)/2, middle-old))

    def predict(width, swap=False):
        a = x[train, :width]
        z = x[test, :width].copy()
        if swap:
            z[:, -4:] *= -1
        mu, sd = a.mean(0), a.std(0)
        sd[sd == 0] = 1
        a = (a-mu)/sd
        avg = y[train].mean(0)
        w = np.linalg.solve(a.T @ a + 10*np.eye(width), a.T @ (y[train]-avg))
        return avg + (z-mu)/sd @ w

    preds = np.stack([own[test], predict(9), predict(13), predict(17),
                      predict(21), predict(21, True)], axis=1)
    if project:
        preds = np.apply_along_axis(project_counts, -1, preds)
    return preds, ((preds-y[test, None])**2).mean(axis=2)


def vector(x):
    return ",".join(f"{v:.9f}" for v in x)


def score(label, days, cases, details, project):
    print(label, "day n", MODELS, "wins ties losses gain")
    dates = np.array([c.day for c in cases])
    means, guards = [], defaultdict(list)
    omissions = {}
    for day in days:
        test = np.flatnonzero(dates == day)
        if not len(test):
            print(label, day, 0)
            continue
        train = np.flatnonzero((dates != day) & np.isin(dates, list(TAGS.values())))
        largest = Counter(dates[train]).most_common(1)[0][0]
        p, loss = forecast(cases, train, test, project)
        _, refit = forecast(cases, train[dates[train] != largest], test, project)
        gain = loss[:, 2]-loss[:, 4]
        recs = np.array([cases[i].rec for i in test])
        for rec in np.unique(recs):
            keep = recs != rec
            if keep.any():
                omissions[day, rec] = gain[keep].mean()-gain.mean()
        changed = sum(not np.array_equal(*cases[i].counts[:2]) for i in test)
        invalid = ((p < 0).any(2) | (np.diff(p, axis=2) < 0).any(2)).sum(0)
        print("check", day, "records", len(set(recs)), "distinct", changed, "impossible", *invalid)
        means.append(loss.mean(0))
        print(label, day, len(test), vector(means[-1]), (gain > 0).sum(),
              (gain == 0).sum(), (gain < 0).sum(), f"{gain.mean():+.6f}")
        if details:
            for i, pred, err in zip(test, p, loss):
                c = cases[i]
                print("case", day, c.rec, *c.rows, *c.counts[-1], vector(pred.ravel()),
                      vector(err), int(c.echo), c.timing[2])
        for name, delta in (
            ("refit", refit[:, 2]-refit[:, 4]),
            ("no_echo", gain[[not cases[i].echo for i in test]]),
            ("margin", gain[[cases[i].timing[2] >= 1.5 for i in test]]),
        ):
            if len(delta):
                guards[name].append((len(delta), delta.mean()))
            print(name, day, len(delta), f"{delta.mean():+.6f}" if len(delta) else "-",
                  "omit "+largest if name == "refit" else "")
    if not means:
        return
    avg = np.mean(means, axis=0)
    gains = [m[2]-m[4] for m in means]
    print(label, "average", vector(avg), "gain", f"{np.mean(gains):+.6f}")
    if omissions:
        lo, hi = min(omissions, key=omissions.get), max(omissions, key=omissions.get)
        print("omit one test record", len(omissions),
              lo[1], f"{np.mean(gains)+omissions[lo]/len(gains):+.6f}",
              hi[1], f"{np.mean(gains)+omissions[hi]/len(gains):+.6f}")
    if len(gains) > 1:
        drops = [(sum(gains)-g)/(len(gains)-1) for g in gains]
        print("omit one test date", f"{min(drops):+.6f}", f"{max(drops):+.6f}")
    for name, vals in guards.items():
        print(label, name, sum(n for n, _ in vals), len(vals), f"{np.mean([g for _, g in vals]):+.6f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--transfer", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--project", action="store_true", help="post hoc count constraint")
    args = parser.parse_args()
    print("projected" if args.project else "original")
    records, focal = read(args.root, args.transfer)
    cases, totals = [], defaultdict(Counter)
    for (day, rec), calls in sorted(records.items()):
        n = totals[day]
        n["records"] += 1
        n["codas"] += len(calls)
        n["clicks"] += sum(len(c.times) for c in calls)
        n["B"] += sum(day == BIRTH or c.role == 1 for c in calls)
        cases.extend(select(day, rec, calls, focal, n))
    for day, n in totals.items():
        print("flow", day, dict(n))
    score("dev", TAGS.values(), cases, args.details, args.project)
    if args.transfer:
        score("transfer", TRANSFER, cases, args.details, args.project)
        score("birth", [BIRTH], cases, args.details, args.project)


if __name__ == "__main__":
    main()
