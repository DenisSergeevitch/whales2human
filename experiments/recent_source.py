"""Compare recent sources for the same local role. See recent-source-plan.md.

Run with Python 3.11 or later and the two public annotation tables.
All timestamps are integer ticks in units of 1e-22 s. No raw data are output.
"""

from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import inf, isfinite, log, log1p
from pathlib import Path
from statistics import mean
import csv
import json

D = 10**22
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAYS = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def table(file, pin):
    if sha256(file.read_bytes()).hexdigest() != pin:
        raise ValueError("Use the original public table")
    with file.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def stamp(x):
    q = Fraction(x) * D
    assert q.denominator == 1
    return q.numerator


@dataclass
class Event:
    index: int
    tag: str
    role: str
    start: int
    count: int
    gaps: tuple
    taken: bool = False
    cluster: int = 0

    @property
    def complete(self):
        return self.count <= 40 and len(self.gaps) == self.count - 1

    @property
    def last(self):
        return self.start + sum(self.gaps)


def load(folder):
    dates = {
        r["codaNUM2018"]: datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y")
        .date()
        .isoformat()
        for r in table(folder / "S01/DominicaCodas.csv", DAYS)
        if r["Date"]
    }
    grouped = defaultdict(list)
    assigned = defaultdict(Counter)
    path = folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    for i, r in enumerate(table(path, RETAG), 2):
        name = r["Tag"]
        n = int(r["nClicks"])
        gaps = []
        for j in range(1, min(41, n)):
            a = r[f"ICI{j}"]
            if not a or stamp(a) <= 0:
                break
            gaps.append(stamp(a))
        grouped[name].append(
            Event(i, name, r["Focal"], stamp(r["TsTo"]), n, tuple(gaps))
        )
        if r["codaNUM2018"] in dates:
            assigned[name][dates[r["codaNUM2018"]]] += 1
    day = {k: v.most_common(1)[0][0] for k, v in assigned.items()}
    assert set(grouped) == set(day) and all(
        day[k].startswith("2016") for k in ("sw115b", "sw133b", "sw134a")
    )
    by_day = defaultdict(list)
    for name, calls in grouped.items():
        calls.sort(key=lambda r: (r.start, r.index))
        for r in calls:
            by_day[day[name], r.count].append(r)
    for batch in by_day.values():
        for p, q in combinations(batch, 2):
            if p.tag == q.tag or "1.0" not in (p.role, q.role):
                continue
            if len(p.gaps) == len(q.gaps) and all(
                abs(a - b) <= D // 500 for a, b in zip(p.gaps, q.gaps)
            ):
                p.taken = q.taken = True
    return day, grouped


STAGES = ("tag", "voice", "cluster", "age", "prior")


@dataclass(frozen=True)
class Pause:
    origin: int
    length: int
    hit: bool
    voice: tuple
    cluster: int


def cohort(track, names, censor):
    ends = {}
    for r in track:
        k = len(ends)
        if not k or r.start > ends[k] + 30 * D:
            k += 1
        r.cluster = k
        ends[k] = max(r.last, ends.get(k, r.last))
    streams = defaultdict(list)
    blocked = [r.last for r in track if r.role == "1.0" and not r.complete]
    flags = [r for r in track if r.taken]
    skipped = Counter()
    for r in track:
        if not r.role:
            skipped["unassigned"] += 1
        if r.role == "0.0":
            streams[names[r.index]].append(r)
    kept = []
    for key, rows in streams.items():
        for i, a in enumerate(rows):
            b = rows[i + 1] if i + 1 < len(rows) else None
            t = a.last
            event = (
                b is not None and b.cluster == a.cluster and t < b.start <= t + 60 * D
            )
            stop = b.start if event else min(t + 60 * D, ends[a.cluster])
            for z in blocked + [v.start for v in flags]:
                if t < z < stop:
                    stop, event = z, False
            # A different row censoring the interval at the exact target
            # time does not erase that event. A flagged target itself does.
            marked = b is not None and b.taken and b.start <= stop
            veto = marked and not censor
            if censor and marked:
                event = False
            if not a.complete:
                reason = "unknown_end"
            elif (
                a.taken
                or veto
                or any(v.start <= t and v.last >= t - 60 * D for v in flags)
            ):
                reason = "duplicate"
            elif b and b.start <= t:
                reason = "overlap"
            elif any(z <= t < z + 3 * D for z in blocked):
                reason = "blocked"
            elif stop <= t:
                reason = "no_followup"
            else:
                kept.append(Pause(t, stop - t, event, key, a.cluster))
                reason = "event" if event else "censored"
            skipped[reason] += 1
    return kept, skipped


def risk(pauses, dt):
    return [p for p in pauses if p.length >= dt]


def onset_set(track, names):
    return [
        (
            r.start,
            None if r.role == "1.0" else names[r.index],
            names[r.index][0],
            r.cluster,
        )
        for r in track
        if not r.taken and r.role
    ]


def prepare(root, censor):
    names = {
        i: (r["REC"], r["Whale"])
        for i, r in enumerate(
            table(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv", RETAG), 2
        )
    }
    day, tracks = load(root)
    total = Counter()
    tables = []
    obs = 0
    want = Fraction(0)
    for tag, rows in sorted(tracks.items()):
        pauses, counts = cohort(rows, names, censor)
        total.update(counts)
        if not pauses:
            continue
        records = onset_set(rows, names)
        tables.append((day[tag], records, pauses))
        w = [t for t, k, rec, g in records if k is None]

        def exposed(t):
            return bisect_right(w, t) > bisect_right(w, t - D)

        for p in pauses:
            if not p.hit:
                continue
            choices = risk(pauses, p.length)
            obs += int(exposed(p.origin + p.length))
            want += Fraction(
                sum(exposed(x.origin + p.length) for x in choices), len(choices)
            )
    n = total["event"] + total["censored"]
    print(
        "Censor target", censor, dict(total), n, obs, round(float(want), 5), flush=True
    )
    assert (n, total["event"], obs) == (1779 if censor else 1774, 1617, 275)
    assert round(float(want), 2) == (156.12 if censor else 156.35)
    return tables, dict(
        counts=dict(total), intervals=n, observed=obs, expected=float(want)
    )


def source(rows, starts, p, dt, lead):
    cut = p.origin + dt - lead
    start = bisect_right(starts, cut - D)
    marks = [
        (t, k)
        for t, k, rec, g in rows[start : bisect_right(starts, cut)]
        if k != p.voice
    ]
    if len(marks) != 1:
        return None
    t, k = marks[0]
    # At lag L the history is (t_decision-60-L+.25,t_decision-1-L].
    seen = set()
    for _, a, rec, g in rows[bisect_right(starts, cut - 60 * D + D // 4) : start]:
        if rec == p.voice[0] and g == p.cluster and a != p.voice:
            seen.add(a is None)
    return (int(k is None), p.voice, p.cluster, int(cut - t >= D // 2), len(seen) == 2)


def gains(y, w, n):
    f = w / n
    return (y * log(1.5) - log1p(0.5 * f), -y * log(1.5) - log1p(-f / 3))


def collect(tables, lead):
    eligible = [Counter() for _ in STAGES]
    cases = [defaultdict(list) for _ in STAGES]
    for day, rows, pauses in tables:
        starts = [r[0] for r in rows]
        for p in pauses:
            if not p.hit:
                continue
            dt = p.length
            a = source(rows, starts, p, dt, lead)
            if a is None:
                continue
            pool = [source(rows, starts, q, dt, lead) for q in risk(pauses, dt)]
            options = [u for u in pool if u is not None]
            for j in range(len(STAGES)):
                if j:
                    if j == 4 and not a[j]:
                        break
                    options = [q for q in options if q[j] == a[j]]
                assert a in options
                n = len(options)
                w = sum(u[0] for u in options)
                eligible[j]["events"] += 1
                eligible[j]["rivals"] += int(n > 1)
                if 0 < w < n:
                    cases[j][day].append((a[0], w, n))
    return {s: stats(cases[i], eligible[i]) for i, s in enumerate(STAGES)}


def stats(byday, counts):
    details = {}
    for k, rows in sorted(byday.items()):
        z = sum(y for y, w, n in rows)
        e = sum(Fraction(w, n) for y, w, n in rows)
        direct, reverse = zip(*(gains(*r) for r in rows))
        details[k] = dict(
            n=len(rows),
            wearer=z,
            expected=float(e),
            gain=mean(direct),
            reverse=mean(reverse),
            derivative_sign=(1 if z > e else -1 if z < e else 0),
        )
    ds = list(details.values())
    n = sum(v["n"] for v in ds)
    good = [v for v in ds if v["n"] >= 5]
    z = sum(v["wearer"] for v in ds)
    table = dict(
        counts=counts,
        informative=n,
        wearer=z,
        large_dates=len(good),
        dates=len(ds),
        by_date=details,
        status="inconclusive",
    )
    if not ds:
        return table
    for key in ["gain", "reverse"]:
        table[key] = mean(v[key] for v in ds)
        table[key + "_event"] = sum(v["n"] * v[key] for v in ds) / n
    signs = set(v["derivative_sign"] for v in ds)
    table["no_common_gain"] = 0 in signs or len(signs) > 1
    if len(ds) > 1:
        table["worst_date_omission"] = min(
            mean(b["gain"] for b in ds if b is not a) for a in ds
        )
    if n >= 40 and len(good) >= 4 and min(z, n - z) >= 10:
        wins = all(
            table["gain" + s] > max(0, table["reverse" + s]) for s in ("", "_event")
        )
        table["status"] = (
            "lead" if wins and all(v["gain"] > 0 for v in good) else "retire"
        )
    return table


def toy():
    v = ("rec", "2")
    p = Pause(D, 2 * D, True, v, 1)
    a = Event(1, "tag", "0.0", 0, 2, (D,))
    b = Event(2, "tag", "0.0", 2 * D, 2, (D,))
    x = Event(3, "tag", "1.0", 2 * D, 2, (D,), taken=True)
    ns = {1: v, 2: v, 3: ("rec", "1")}
    assert cohort([a, b, x], ns, False)[0][0].hit
    b.taken = True
    assert not cohort([a, b, x], ns, True)[0][0].hit
    assert not cohort([a, b, x], ns, False)[0]
    assert risk([p, Pause(0, D, False, v, 1)], D)[1].hit is False
    rows = [
        (0, None, "rec", 1),
        (D // 2, ("rec", "3"), "rec", 1),
        (D, v, "rec", 1),
        (2 * D, None, "rec", 1),
        (2 * D + 1, None, "rec", 1),
    ]
    starts = [r[0] for r in rows]
    assert source(rows, starts, p, D + D // 4, D // 4) == (1, v, 1, 0, True)
    assert source(rows, starts, p, D + D // 4 + 1, D // 4) is None
    assert source(rows, starts, p, D // 4, D // 4) == (0, v, 1, 1, False)
    assert abs(gains(1, 2, 2)[0]) < 1e-15 and gains(0, 0, 2) == (0, 0)
    for y in [0, 1]:
        assert abs(gains(y, 1, 3)[0] - gains(1 - y, 2, 3)[1]) < 1e-15
    mix = [(int(i < 3), 1, 2) for i in range(5)]
    assert sum(gains(*r)[0] for r in mix) > 0 > sum(gains(*r)[1] for r in mix)
    fake = stats({"first": [(1, 1, 2)], "last": [(0, 1, 2)]}, {})
    assert fake["no_common_gain"] and fake["status"] == "inconclusive"
    print("Synthetic checks passed", flush=True)


def thresholds(records, pauses, lead):
    by_voice = defaultdict(list)
    for p in pauses:
        by_voice[p.voice].append(p)
    for key, choices in by_voice.items():
        wearer = [s for s, k, _, _ in records if k is None]
        third = [s for s, k, _, _ in records if k is not None and k != key]

        def pair(t):
            for stamps in (wearer, third):
                j = bisect_right(stamps, t - lead)
                yield (t - stamps[j - 1]) if j else inf

        for p in choices:
            if not p.hit:
                continue
            w, r = pair(p.origin + p.length)
            required = inf
            for q in choices:
                if p is q or q.length < p.length:
                    continue
                w2, r2 = pair(q.origin + p.length)
                required = min(required, max(w, r2), max(r, w2))
            yield required


def report(tables, lead):
    days = defaultdict(list)
    for d, r, p in tables:
        days[d].extend(thresholds(r, p, lead))
    assert sum(map(len, days.values())) == 1617
    fifths = sorted(sorted(v)[4] for v in days.values() if len(v) >= 5)
    minimum = fifths[3] if len(fifths) >= 4 else inf
    if isfinite(minimum):
        assert sum(sum(e < minimum for e in day) >= 5 for day in days.values()) < 4
        assert sum(sum(e <= minimum for e in day) >= 5 for day in days.values()) >= 4
    counts = {d: sum(v < 2 * D for v in values) for d, values in sorted(days.items())}
    return dict(
        infimum_ticks=minimum if isfinite(minimum) else None,
        n=sum(counts.values()),
        with_five=sum(v >= 5 for v in counts.values()),
        other=sum(v for d, v in counts.items() if d != "2015-03-02"),
        by_date=counts,
    )


def test():
    p = Pause(0, 5, True, "B", 1)
    q = Pause(10, 5, False, "B", 2)
    r = [(3, None, "r", 1), (5, "B", "r", 1), (11, "C", "r", 2), (14, "C", "r", 2)]
    assert list(thresholds(r, [p, q], 1)) == [2]
    assert list(thresholds(r, [p, q], 2)) == [4]
    assert list(thresholds(r, [p, q], 3)) == [inf]
    assert list(thresholds(r, [p, Pause(10, 4, False, "B", 1)], 1)) == [inf]
    assert list(thresholds(r, [p, Pause(10, 5, False, "C", 1)], 1)) == [inf]
    assert list(thresholds(r, [p], 1)) == [inf]


def enumerate_pairs(records, pauses, lead):
    # Independent check on short histories. Use every opposing pair of
    # marks and test the exact lead and duration requirements directly.
    for p in pauses:
        if not p.hit:
            continue
        best = inf
        for q in pauses:
            if p is q or p.voice != q.voice or q.length < p.length:
                continue
            for t, a, _, _ in records:
                if a == p.voice:
                    continue
                for u, b, _, _ in records:
                    if b == q.voice or (a is None) == (b is None):
                        continue
                    x = p.origin + p.length - t
                    y = q.origin + p.length - u
                    if x >= lead and y >= lead:
                        best = min(best, max(x, y))
        yield best


def check():
    from random import Random

    toy()
    test()
    rng = Random(548)
    for _ in range(250):
        rows = sorted(
            [(rng.randrange(20), rng.choice([None, 1, 2, 3]), 1, 1) for _ in range(8)],
            key=lambda t: t[0],
        )
        pauses = [
            Pause(
                rng.randrange(15),
                rng.randrange(1, 6),
                rng.choice([True, False]),
                rng.choice([1, 2, 3]),
                rng.randrange(1, 4),
            )
            for _ in range(8)
        ]
        lead = rng.randrange(4)
        actual = sorted(thresholds(rows, pauses, lead))
        assert actual == sorted(enumerate_pairs(rows, pauses, lead))
    print("250 exhaustive mark comparisons passed")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path, nargs="?")
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    check()
    if args.data:
        store = {}
        for censor in [False, True]:
            sample, counts = prepare(args.data, censor)
            measures = {str(k): collect(sample, k * D // 1000) for k in (0, 250, 500)}
            limits = {str(k): report(sample, k * D // 1000) for k in (0, 250)}
            store["censor" if censor else "exclude"] = dict(
                startup=counts, leads=measures, limits=limits
            )
            for lead, x in limits.items():
                print(
                    "Lead (ms)",
                    lead,
                    "eligible",
                    x["n"],
                    "outside 2 March",
                    x["other"],
                    "dates with five",
                    x["with_five"],
                    "threshold (s)",
                    x["infimum_ticks"] / D
                    if x["infimum_ticks"] is not None
                    else "unavailable",
                )
            for name, x in measures["250"].items():
                print(name, x["informative"], x["large_dates"], x["status"])
        if args.output:
            with args.output.open("x") as f:
                json.dump(store, f, indent=2, allow_nan=False)
