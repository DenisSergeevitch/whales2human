"""T02, #394. Compare two fixed returns on the same next annotated start."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean

import xlrd

S = 10**9
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
LATER = ["sw103a", "sw140", "sw143"]
S19 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def log(*args):
    print(*args, file=sys.stderr)


def ns(v):
    return round(Decimal(str(v)) * S)


@dataclass(frozen=True)
class Call:
    num: int
    role: int
    t: int
    span: int  # zero unless clicks 1, 2, 3 are strictly increasing


def read(root):
    files = {"S19A/retag.csv": S19}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, key = line.split()
        if key.startswith("S04/") or key == "S01/sperm-whale-dialogues.csv":
            files[key] = digest
    if len(files) != 29:
        raise ValueError("Expected two tables and 27 May worksheets")
    recs = defaultdict(list)
    for key, digest in files.items():
        path = root / key
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Checksum mismatch for " + key)
        if path.suffix == ".xls":
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
                log("omit disputed", path.stem, sheet.nrows-1)
                continue
            if not set(sheet.col_values(1)[1:]) <= {0, 1}:
                log("omit labels", path.stem, sheet.nrows-1)
                continue
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                t = [ns(x) for x in row[4:] if x != ""]
                span = t[2]-t[0] if len(t) >= 3 and t[0] < t[1] < t[2] else 0
                recs[path.stem].append(Call(i+1, int(row[1]), t[0], span))
        else:
            with path.open(encoding="utf-8-sig", newline="") as f:
                for num, row in enumerate(csv.DictReader(f), 2):
                    rec = row["REC"]
                    use = rec[:6] in DEV if key.startswith("S01") else row["Tag"] == "sw103a"
                    if use:
                        x, y = (ns(row["ICI1"]), ns(row["ICI2"])) if int(row["nClicks"]) >= 3 else (0, 0)
                        recs[rec].append(Call(num, int(row["Whale"]), ns(row["TsTo"]),
                                               x+y if min(x, y) > 0 else 0))
    return recs


@dataclass(frozen=True)
class Forecast:
    rec: str
    lines: tuple
    y: int
    order: int
    age: int
    due: int | None
    count: float
    old: float

    @property
    def changed(self):
        return self.due is not None and self.due < 0

    @property
    def new(self):
        return self.count if self.changed else self.old

    @property
    def gain(self):
        return (self.old-self.y)**2 - (self.new-self.y)**2

    @property
    def band(self):
        return min(self.age // (3*S), 2)

    def export(self):
        print(self.rec, *self.lines, self.y, self.order, self.age,
              self.due if self.due is not None else "NA", int(self.changed),
              *(f"{x:.12f}" for x in (self.count, self.old, self.new, self.gain)),
              self.band, sep="\t")


def predict(rec, rows, i, freq):
    a = rows[i]
    if freq[a.t] != 1 or not 0 < a.span <= 900_000_000:
        return "opening/tie"
    past = [r for r in rows[:i] if a.t-r.t <= 30*S]
    if any(freq[r.t] != 1 for r in past):
        return "tied history"
    own = [r for r in past if r.role == a.role]
    others = [r for r in past if r.role != a.role]
    if not own or not others:
        return "no A or B"
    prev, b = own[-1], others[-1]
    if any(not 0 < r.span < a.t-r.t for r in (prev, b)):
        return "prior opening"
    recent = past[-5:] + [a]
    p = (1+sum(r.role == b.role for r in recent))/(2+len(recent))
    earlier = [r for r in others[:-1] if r.role == b.role]
    due, order = None, 0
    if earlier:
        due = (b.t-earlier[-1].t) - (a.t-b.t)
        a_due = a.t-prev.t
        order = int(due < a_due) - int(due > a_due)
    w = 1.5**order
    q = w*p/(1-p+w*p)
    # Both probabilities are fixed. Score only the immediate successor.
    if i+1 == len(rows) or rows[i+1].t-a.t > 8*S:
        return "outside"
    nxt = rows[i+1]
    if freq[nxt.t] > 1 or nxt.t-a.t < S:
        return "early/tie"
    return Forecast(rec, (a.num, prev.num, b.num, nxt.num), int(nxt.role == b.role),
                    order, a.t-b.t, due, p, q)


def summary(tag, sample):
    cells = defaultdict(list)
    changed = [r for r in sample if r.changed]
    for r in sample:
        if r.order == 1:
            cells[r.rec, r.band].append(r)
    # Expected saving from withdrawing k increases uniformly in a cell.
    expected = mixed = variable = movable = 0
    for cell in cells.values():
        k = sum(r.changed for r in cell)
        gains = [(r.old-r.y)**2 - (r.count-r.y)**2 for r in cell]
        expected += k*fmean(gains)
        if 0 < k < len(cell):
            mixed += 1
            movable += k
            variable += max(gains)-min(gains) > 1e-12
    expected /= len(sample)
    losses = [fmean((getattr(r, key)-r.y)**2 for r in sample) for key in ("count", "old", "new")]
    gain = losses[1]-losses[2]
    log(tag, len(sample), sum(r.y for r in sample), len(changed), sum(r.y for r in changed),
        *(f"{x:.9f}" for x in [*losses, gain, expected]), len(cells), mixed, variable, movable)
    return (*losses, gain, expected, len(changed), mixed)


def main(root):
    data = read(root)
    out = []
    for tag in DEV+LATER:
        skips = Counter()
        recs = [k for k in data if k.startswith(tag)]
        for rec in recs:
            seq = sorted(data[rec], key=lambda r: (r.t, r.num))
            freq = Counter(r.t for r in seq)
            for i in range(len(seq)):
                r = predict(rec, seq, i, freq)
                if isinstance(r, str):
                    skips[r] += 1
                else:
                    out.append(r)
        log(tag, len(recs), "excerpts", sum(len(data[k]) for k in recs), "starts", dict(skips))
    out.sort(key=lambda r: (r.rec, r.lines[0]))
    for r in out:
        r.export()
    log("view n B-next changed B-on-changed count old new gain control cells mixed variable movable")
    stats = {tag: summary(tag, [r for r in out if r.rec.startswith(tag)])
             for tag in DEV+LATER+["sw140b"]}
    losses = [fmean(stats[tag][k] for tag in DEV) for k in range(5)]
    log("S01 equal dates", *(f"{x:.9f}" for x in losses))
    omit = {t: fmean(stats[k][3] for k in DEV if k != t) for t in DEV}
    log("omit", *(f"{t} {v:+.9f}" for t, v in omit.items()))
    support = [stats[t][5] for t in DEV]
    supported = sum(support) >= 40 and sum(n > 0 for n in support) >= 4
    passed = (losses[3] >= 0.005 and sum(stats[t][3] > 0 for t in DEV) >= 4
              and min(omit.values()) > 0 and losses[3] > losses[4])
    log("development", "inconclusive" if not supported or not sum(stats[t][6] for t in DEV)
        else "pass" if passed else "fail")
    for tag in ("sw140", "sw140b"):
        rows = [r for r in out if r.rec.startswith(tag)]
        excerpt, n = Counter(r.rec for r in rows).most_common(1)[0]
        other = [r.gain for r in rows if r.rec != excerpt]
        if other:
            log("post hoc", tag, "omit largest", excerpt, n, "remaining", len(other),
                "gain", f"{fmean(other):.9f}")
    log("transfer", "inconclusive" if min(stats[t][5] for t in LATER) < 5
        else "pass" if min(stats[t][3] for t in LATER) > 0 else "fail")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
