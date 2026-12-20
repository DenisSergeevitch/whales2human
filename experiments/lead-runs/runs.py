"""Contiguous runs of recorded coda starts. Times are integer ns, not ns precision."""

import csv
import itertools
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import median
from typing import NamedTuple

S = 1_000_000_000
MS = S // 1000
DAYS = dict(
    zip(
        [
            "106",
            "114",
            "119",
            "061",
            "078",
            "085",
            "090",
            "091",
            "097",
            "100",
            "103",
            "115",
            "133",
            "134",
            "140",
            "143",
        ],
        [
            "2014-04-16",
            "2014-04-24",
            "2014-04-29",
            "2015-03-02",
            "2015-03-19",
            "2015-03-26",
            "2015-03-31",
            "2015-04-01",
            "2015-04-07",
            "2015-04-10",
            "2016-04-12",
            "2016-04-24",
            "2016-05-12",
            "2016-05-13",
            "2018-05-20",
            "2018-05-23",
        ],
        strict=True,
    )
)


def ns(v):
    return round(Decimal(str(v)) * S)


class Call(NamedTuple):
    t: int
    who: int
    row: int
    gaps: tuple
    pulse: tuple
    valid: bool
    cid: str

    @property
    def ipi(self):
        return median(self.pulse) if len(self.pulse) >= 2 else None

    @property
    def end(self):
        return self.t + sum(self.gaps)


def read(root, key):
    raw = defaultdict(list)
    for source, digest, file, _ in csv.reader(
        Path(__file__).with_name("inputs.tsv").read_text().splitlines(), delimiter="\t"
    ):
        if source != key:
            continue
        p = Path(root) / file
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("Source mismatch: " + file)
        if key == "S04":
            import xlrd

            sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
            for j in range(1, sh.nrows):
                n, who, _, _, *a = sh.row_values(j)
                ts = [ns(z) for z in a if z != ""]
                gaps = tuple(b - a for a, b in itertools.pairwise(ts))
                ok = who in (0, 1) and len(ts) == n >= 2 and min(gaps) > 0
                raw[p.stem].append(
                    Call(ts[0], int(who) if ok else -1, j + 1, gaps, (), ok, "")
                )
            continue
        with p.open(encoding="utf-8-sig", newline="") as f:
            for j, r in enumerate(csv.DictReader(f), 2):
                rec = r["REC"]
                n = int(r["nClicks"])
                gaps = tuple(ns(r.get(f"ICI{k}") or 0) for k in range(1, n))
                # IPI units are ms. Convert to integer ns to avoid float gates.
                ip = [
                    Decimal(r[f"IPI{k}"]) for k in range(1, n + 1) if r.get(f"IPI{k}")
                ]
                pulse = tuple(
                    round(x * 1_000_000) for x in ip if x.is_finite() and 1 <= x <= 8
                )
                who = int(r["Whale"])
                ok = n >= 2 and who > 0 and min(gaps) > 0
                raw[rec].append(
                    Call(
                        ns(r["TsTo"]), who, j, gaps, pulse, ok, r.get("codaNUM2018", "")
                    )
                )
    return {k: tuple(sorted(v)) for k, v in sorted(raw.items())}


def date(rec):
    return DAYS[rec[2:5]]


def selected(raw):
    sizes = Counter()
    for rec, v in raw.items():
        sizes[rec[:6]] += len(v)
    return {
        min((tag for tag in sizes if date(tag) == day), key=lambda x: (-sizes[x], x))
        for day in {date(r) for r in raw}
    }


def prepare(raw, tags=None, split=False, onsets=False):
    seq = {}
    audit = Counter()
    for rec, v in raw.items():
        if tags is not None and rec[:6] not in tags:
            continue
        audit["blocks"] += 1
        audit["rows"] += len(v)
        counts = Counter(a.t for a in v)
        if not split and max(counts.values()) > 1:
            audit["tied_blocks"] += 1
            audit["lost_to_tied_blocks"] += len(v)
            continue
        roles = len({a.who for a in v})
        z = []
        for j, a in enumerate(v):
            if counts[a.t] > 1 or not (a.valid or (onsets and a.who > 0 and a.gaps)):
                audit["tied_marks" if counts[a.t] > 1 else "invalid"] += 1
                if z:
                    seq[rec, roles, j - len(z)] = tuple(z)
                z = []
            else:
                z.append(a)
        if z:
            seq[rec, roles, len(v) - len(z)] = tuple(z)
    audit["retained_rows"] = sum(map(len, seq.values()))
    audit["parts"] = len(seq)
    audit["blocks_left"] = len({k[0] for k in seq})
    audit["clicks"] = sum(1 + len(a.gaps) for v in seq.values() for a in v)
    return seq, dict(audit)


def starts(v):
    i = 0
    while i < len(v) - 1:
        a, b = v[i : i + 2]
        if a.who != b.who and 0 < b.t - a.t <= 1500 * MS:
            yield i
            i += 2
        else:
            i += 1


def reason(v, i):
    a, b = v[i : i + 2]
    if i + 2 >= len(v) or v[i + 2].t - b.t > 8 * S:
        return "first_not_observed"
    c = v[i + 2]
    if c.t - b.t <= S // 2:
        return "underway"
    if i + 3 >= len(v) or v[i + 3].t - b.t > 8 * S:
        return "second_not_observed"
    d = v[i + 3]
    if c.who not in (a.who, b.who) or d.who not in (a.who, b.who):
        return "other_voice"
    if c.who == d.who:
        return "same_voice"
    if d.t - c.t > 1500 * MS:
        return "apart"
    return None


class Window(NamedTuple):
    key: tuple
    i: int
    calls: tuple
    stop: str

    @property
    def day(self):
        return date(self.key[0])

    @property
    def loc(self):
        return (self.key[0], self.calls[0].row)

    @property
    def order(self):
        return "".join(
            "A" if c.who == self.calls[0].who else "B" for c in self.calls[::2]
        )

    @property
    def switch(self):
        return self.calls[2].who != self.calls[0].who

    @property
    def early(self):
        return self.calls[1].t - self.calls[0].t <= S // 2

    def held(self, pairs=4):
        return (
            len(self.calls) >= 2 * pairs
            and len({c.who for c in self.calls[2 : 2 * pairs : 2]}) == 1
        )

    def repeat(self):
        # Extrapolate from the last two starts of each voice only.
        a, b, c, d = self.calls[:4]
        tc = c.t - (a if a.who == c.who else b).t
        td = d.t - (b if a.who == c.who else a).t
        return all(c.t + k * tc < d.t + k * td for k in [1, 2])


def windows(seq, cap=5):
    out = []
    for key, v in seq.items():
        for i in starts(v):
            j = i
            while j < i + 2 * (cap - 1) and not (why := reason(v, j)):
                j += 2
            if i != j:
                out.append(
                    Window(
                        key, i, v[i : j + 2], why if j < i + 2 * (cap - 1) else "limit"
                    )
                )
    return out


def screen(calls, strong=False):
    p = [x.ipi for x in calls]
    if None in p:
        return None
    one = [w for a, w in zip(calls, p) if a.who == calls[0].who]
    two = [w for a, w in zip(calls, p) if a.who != calls[0].who]
    if max(max(g) - min(g) for g in (one, two)) > 50_000:
        return False
    if strong:
        return min(abs(a - b) for a in one for b in two) > 100_000
    return all(abs(a - b) > 100_000 for a, b in zip(p[::2], p[1::2]))


def stats(w):
    sw = [e for e in w if e.switch]
    totals = [
        (sum(e.held(k) for e in sw), sum(len(e.calls) >= 2 * k for e in sw))
        for k in (3, 4, 5)
    ]
    return len(sw), *totals


def detail(ev):
    for day in sorted({w.day for w in ev}):
        e = [w for w in ev if w.day == day]
        print(day, "all", len(e), "switch", stats(e))
    for switch in [True, False]:
        v = [x for x in ev if x.switch == switch]
        e = [x for x in v if len(x.calls) >= 8]
        print(
            "switch" if switch else "same",
            "all",
            len(v),
            "complete",
            len(e),
            "held",
            sum(x.held() for x in e),
            "projected",
            sum(x.repeat() for x in e),
            "confusion, forecast then observed",
            dict(Counter((x.repeat(), x.held()) for x in e)),
        )
        if not switch:
            continue
        print(
            "by follow-up",
            dict(Counter((min(len(x.calls) // 2, 4), x.order[:4]) for x in v)),
        )
        print(
            "no complete follow-up",
            dict(Counter((len(x.calls) // 2, x.stop) for x in v if len(x.calls) < 8)),
        )
        print(
            "complete IPI",
            sum(screen(x.calls[:8]) is not None for x in e),
            "separated",
            sum(screen(x.calls[:8]) is True for x in e),
            "strong",
            sum(screen(x.calls[:8], True) is True for x in e),
        )
        print(
            "first delay <=0.5",
            stats([x for x in v if x.early]),
            "later",
            stats([x for x in v if not x.early]),
        )
        for x in e:
            c = x.calls[:8]
            print(
                "CASE",
                x.loc,
                x.order,
                len({a.who for a in c}),
                x.key[1],
                round((c[7].t - c[0].t) / S, 3),
                [round((b.t - a.t) / MS, 1) for a, b in zip(c[::2], c[1::2])],
                "ipi",
                screen(c),
                screen(c, True),
                "prior",
                x.repeat(),
                "rows",
                ",".join(str(a.row) for a in c),
            )


def main(root):
    raw = read(root, "S19A")
    tags = selected(raw)
    print("chosen", sorted(tags))
    for key, src, keep, split, onsets in [
        ("main", raw, tags, False, False),
        ("split", raw, tags, True, False),
        ("onset_all", raw, tags, True, True),
        ("S01", read(root, "S01"), tags, False, False),
        ("May", read(root, "S04"), None, False, False),
    ]:
        seq, audit = prepare(src, keep, split, onsets)
        ev = windows(seq)
        print("\nSTUDY", key, audit)
        print(
            "PAIRS",
            dict(Counter(reason(v, i) for v in seq.values() for i in starts(v))),
        )
        print(
            "RESULT",
            key,
            len(ev),
            stats(ev),
            "two-label",
            stats([w for w in ev if w.key[1] == 2]),
        )
        if key in ("main", "May"):
            detail(ev)
        else:
            print(
                "runs",
                [
                    (w.loc, w.order, screen(w.calls[:8]))
                    for w in ev
                    if w.switch and w.held()
                ],
            )


if __name__ == "__main__":
    main(sys.argv[1])
