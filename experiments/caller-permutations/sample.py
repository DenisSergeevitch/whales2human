"""T-4410. Parse the reference sample and score a feasible label assignment.

Follows the sample rules of T-4041. Retain all data in memory.
"""
from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN, InvalidOperation
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

UNIT = 10**12
PINS = (
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
)
MONTHS = "ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר".split()


@dataclass(frozen=True)
class Row:
    day: str
    kind: str
    name: int
    x: int
    y: int


def date(s):
    s = s.strip().replace("/", "-")
    for i, word in enumerate(MONTHS, 1):
        s = s.replace(word, str(i))
    for fmt in ("%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def records(path, k):
    if sha256(path.read_bytes()).hexdigest() != PINS[k]:
        raise ValueError("input digest mismatch")
    with path.open(encoding="utf-8-sig", newline="") as src:
        yield from enumerate(DictReader(src), 2)


def table(file, k, pairs):
    rows = {}
    with localcontext() as c:
        c.prec, c.rounding = 60, ROUND_HALF_EVEN
        for line, r in records(file, k):
            if k and D(r["Focal"] or 0) != 1:
                continue
            try:
                n, name = D(r["nClicks"] or 0), D(r["IDN"] or 0)
            except InvalidOperation:
                continue
            if not name.is_finite() or name <= 0 or int(name) != name:
                continue
            if not n.is_finite() or not 4 <= n <= 10 or int(n) != n:
                continue
            kind = r[("CodaType", "guy_coda_type")[k]].strip()
            if kind.lower() in ("", "noise", "i", "na", "#n/a") or kind.lower().endswith("-noise"):
                continue
            day = date(r["Date"])
            gaps = [D(r[f"ICI{i}"] or 0) for i in range(1, int(n))]
            if not day or any(not x.is_finite() or x < D(".015") for x in gaps):
                continue
            x = round((sum(gaps[:-2])/(len(gaps)-2)).ln()*UNIT)
            y = round(gaps[-1].ln()*UNIT)
            rows[line] = Row(day, kind, int(name), x, y)

    drop = set()
    for _, link in records(pairs, 2):
        if link["table"] != ("DominicaCodas", "S19A")[k]:
            continue
        i, j = int(link["line"]), int(link["other_line"])
        if i in rows and j in rows:
            drop.add(int(link["click_twice"] or max(i, j)))
    data = [v for i, v in rows.items() if i not in drop]
    assert len(data) == (2732, 1294)[k]
    return data


def inputs():
    for k in (0, 1):
        p = Path(__file__).resolve().parents[2]/"tools"/"coda-pairs.csv"
        yield ("S01", "S19A")[k], table(Path(sys.argv[k+1]), k, p)


def groups(rows, typed):
    cells = defaultdict(list)
    for i, r in enumerate(rows):
        cells[(r.day, r.kind if typed else "")].append(i)
    return list(cells.values())


def valid(rows, names, typed):
    assert len(names) == len(rows)
    for ids in groups(rows, typed):
        assert Counter(rows[i].name for i in ids) == Counter(names[i] for i in ids)


def rearrange(rows, typed, key, reverse=False):
    names = [r.name for r in rows]
    if key == "original":
        return names
    for ids in groups(rows, typed):
        def value(i):
            x, y = rows[i].x, rows[i].y
            return {"x": x, "y": y, "sum": x+y, "difference": x-y}[key]
        ordered = sorted(ids, key=value)
        values = sorted((names[i] for i in ids), reverse=reverse)
        for i, name in zip(ordered, values):
            names[i] = name
    valid(rows, names, typed)
    return names


def sufficient(rows, names):
    # Cell total and per-date total, in units of 10^-12.
    all_stats, by_date = {}, defaultdict(dict)
    for name, row in zip(names, rows, strict=True):
        x, y = row.x, row.y
        for part in (all_stats, by_date[row.day]):
            a = part.setdefault((name, row.kind), [0]*5)
            for i, z in enumerate((1, x, y, x*x, x*y)):
                a[i] += z
    return all_stats, by_date


def scatter(v):
    n, x, y, xx, xy = v
    return (xx-F(x*x, n), xy-F(x*y, n)) if n else (F(0), F(0))


def beta(xx, xy):
    return xy/xx if xx > UNIT else F(0)


def score(rows, names):
    totals, days = sufficient(rows, names)
    calls = defaultdict(list)
    for r, name in zip(rows, names):
        calls[r.day].append((r.x, r.y, (name, r.kind)))
    xx, xy = (sum(x) for x in zip(*(scatter(v) for v in totals.values())))
    daily, counts = {}, {}
    for d, held in days.items():
        a, b = xx, xy
        means = {}
        for group, values in held.items():
            train = [x-y for x, y in zip(totals[group], values)]
            p, q = scatter(totals[group])
            s, t = scatter(train)
            a, b = a+s-p, b+t-q
            n, x, y = train[:3]
            if n >= 2:
                means[group] = F(x, n), F(y, n)
        slope = beta(a, b)
        losses = []
        for x, y, group in calls[d]:
            if group in means:
                mx, my = means[group]
                losses.append(abs(y-my)-abs(y-my-slope*(x-mx)))
        if losses:
            daily[d] = mean(losses)/UNIT
            counts[d] = len(losses)
    return beta(xx, xy), daily, counts


def summarize(rows, names):
    slope, daily, counts = score(rows, names)
    return (sum(counts.values()), len(counts), float(slope),
            float(mean(daily.values())) if daily else None)


if __name__ == "__main__":
    for key, data in inputs():
        prior = [r.name for r in data]
        print(key, len(data), len(set(r.day for r in data)), len(set(prior)))
        point = summarize(data, prior)
        print("original", point)
        assert abs(point[-1]-{"S01": .043422, "S19A": .073755}[key]) < .000001
        print("pooled", summarize(data, [0]*len(data)))
        for typed in (True, False):
            g = groups(data, typed)
            flex = [v for v in g if len({prior[i] for i in v}) >= 2]
            print("preserve types", typed, "groups", len(g), "flexible groups",
                  len(flex), "flexible calls", sum(map(len, flex)))
            for variable in ("x", "y", "sum", "difference"):
                for desc in (False, True):
                    names = rearrange(data, typed, variable, desc)
                    print(variable, desc, *summarize(data, names))
