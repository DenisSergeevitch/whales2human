"""One protected, unordered pair of possible bout placements per UTC date."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal as D
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tables import tables


@dataclass(frozen=True)
class Slot:
    minute: int
    first: int
    last: int
    prompt: int
    late: tuple

    @property
    def trend(self):
        return self.last-self.first

    def stable(self):
        return self.minute, self.first, self.last, self.late


@dataclass(frozen=True)
class Pair:
    year: int
    day: int
    shift: int
    duration: int
    neighbour: bool
    early: Slot
    late: Slot
    prefix: tuple

    @property
    def week(self):
        return self.day//7

    @property
    def n(self):
        return len(self.early.late)

    def ordered(self):
        return (self.early, self.late) if self.shift > 0 else (self.late, self.early)

    def differences(self):
        return (F(self.early.minute-self.late.minute, 12*self.n),
                F(self.early.last-self.late.last, 3*self.n))

    def radius(self):
        m, s = self.differences()
        return F(3, 5)*abs(m)+F(41, 100)*abs(s)


def timestamp(name):
    stamp = datetime.strptime(name.split(".")[1], "%Y%m%dT%H%M%SZ")
    return int(stamp.replace(tzinfo=timezone.utc).timestamp())


def mate(i, q, length, reserve=12):
    if not 13 <= i <= length-q-6:
        return None
    h = max((length-q-18+1)//2, q+19+reserve)
    if i+h <= length-q-6:
        return i+h
    if i-h >= 13:
        return i-h
    return None


def slot(series, k, q):
    def total(a, b):
        return sum(sum(x[a:b]) for x in series)
    return Slot(total(k-13, k-1), total(k-13, k-10), total(k-4, k-1),
                total(k+1, k+4), tuple(sum(x[k+q:k+q+6]) for x in series))


def mark(year, name, i, j, q, duration, neighbours, directions):
    a, b = sorted((i, j))
    assert a+q+6+12 <= b-13
    counts = [tuple(int(c, 36) for c in w["clicks_in_5s"]) for w in directions]
    assert all(len(x) >= b+q+6 for x in counts)
    series = [tuple(v >= 2 for v in x) for x in counts]
    slot1, slot2 = slot(series, a, q), slot(series, b, q)
    # Only complete bins wholly before the earlier protected interval.
    prefix = []
    for w, x in zip(directions, counts, strict=True):
        pace = list(map(int, w["pace_in_10s_ms"].split()))
        prefix.append(sum(x[:a-1]) >= 30 and sum(t > 0 for t in pace[:(a-1)//2]) >= 7)
    for fill in (False, True):
        edited = [x[:i-1]+(fill,)*(q+1)+x[i+q:] for x in series]
        assert slot(edited, a, q).stable() == slot1.stable()
        assert slot(edited, b, q).stable() == slot2.stable()
        assert slot(edited, j, q).prompt == slot(series, j, q).prompt
        assert slot(edited, i, q).prompt == int(fill)*3*len(directions)
    return Pair(year, timestamp(name)//86400, (j-i)*5, duration,
                neighbours, slot1, slot2, tuple(prefix))


def select(year, repo=None, verbose=False):
    files, rows, directions = tables(year, repo)
    bouts, listeners = defaultdict(list), defaultdict(list)
    for r in rows:
        bouts[r["recording"]].append((int(D(r["begin"])*100), int(D(r["end"])*100)))
    for d in directions:
        if d["who"] == "listener":
            listeners[d["recording"]].append(d)
    listed = sorted((timestamp(r["recording"]), r["recording"], int(r["seconds"])) for r in files)
    at = {t for t, name, n in listed}
    marked = {t for t, name, n in listed if name in bouts}
    assert len(at) == len(listed)
    days, reasons = {}, Counter()
    nearest, complete, usable = [], 0, []
    for pos, (t, name, seconds) in enumerate(listed):
        if name not in bouts:
            reasons["unmarked"] += 1
            continue
        if len(bouts[name]) != 1:
            reasons["multiple"] += 1
            continue
        if name not in listeners:
            reasons["no_direction"] += 1
            continue
        (start, end), = bouts[name]
        i, q, L = start//500, end//500-start//500+2, seconds//5
        if not 13 <= i <= L-q-6:
            reasons["edge"] += 1
            continue
        j = mate(i, q, L)
        if j is None:
            reasons["no_mate"] += 1
            continue
        assert mate(j, q, L) == i
        usable.append(seconds)
        day = t//86400
        if day in days:
            reasons["later_same_day"] += 1
            continue
        if pos:
            nearest.append(t-listed[pos-1][0]-listed[pos-1][2])
        if pos+1 < len(listed):
            nearest.append(listed[pos+1][0]-t-seconds)
        complete += all(t+v in at for v in (-2400, -1200, 1200, 2400))
        neighbour = any(0 < abs(u-t) <= 2700 for u in marked)
        days[day] = mark(year, name, i, j, q, end-start, neighbour, listeners[name])
    retained = list(days.values())
    assert sum(reasons.values())+len(retained) == len(files)
    if verbose:
        print(year, "files", len(files), "omitted", *sorted(reasons.items()))
        print("eligible files by length", *sorted(Counter(usable).items()))
        print("dates, weeks, directions", len(days), len({d.week for d in retained}), sum(d.n for d in retained))
        print("earlier control, nearby mark, four neighbours, minimum known gap",
              sum(d.shift < 0 for d in retained), sum(d.neighbour for d in retained), complete, min(nearest))
        for title, values in [("duration in centiseconds", [d.duration for d in retained]),
                              ("absolute shift in seconds", [abs(d.shift) for d in retained])]:
            print(title, min(values), max(values))
    return retained


def panel(seasons, repo=None, verbose=False):
    pairs = sorted((d for year in seasons for d in select(year, repo, verbose)), key=lambda d: d.day)
    assert len(pairs) == len({d.day for d in pairs})
    return pairs
