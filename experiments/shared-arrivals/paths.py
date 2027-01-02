"""Select matched paths once. Do not retain identifiable material in the output."""

from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from itertools import accumulate, pairwise
from math import lcm
from pathlib import Path

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTRY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
TABLE = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"


def read(path, digest, text=False):
    data = path.read_bytes()
    if text:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError("Check file revision")
    for row in DictReader(StringIO(data.decode("utf-8-sig"), newline="")):
        yield {key: value.strip() for key, value in row.items()}


@dataclass(frozen=True)
class Mark:
    line: int
    day: date
    tag: str
    where: tuple
    t: Fraction
    offsets: tuple
    end: Fraction | None
    bit: Fraction


def parse(i, row):
    field = row["Date"].replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    d, m, y = map(int, field.split("-"))
    t, n, span = (Fraction(row[name] or 0) for name in ("TsTo", "nClicks", "Duration"))
    offsets, end = (), None
    if 3 <= n <= 41 and n.denominator == 1 and span > 0:
        gaps = [Fraction(row[f"ICI{k}"] or 0) for k in range(1, int(n))]
        if min(gaps) >= Fraction(15, 1000):
            offsets = tuple(accumulate(gaps, initial=0))
            end = t+max(span, offsets[-1])
    return Mark(i, date(y, m, d), row["Tag"], (row["REC"], row["Bout"]),
                t, offsets, end, Fraction(row["Focal"] or -1))


def aligned(a, b):
    return (len(a.offsets) == len(b.offsets) and
            max(abs(x-y) for x, y in zip(a.offsets, b.offsets)) <= Fraction(5, 1000))


class Sample:
    def __init__(self, path):
        rows = {i: parse(i, r) for i, r in enumerate(read(path, DIGEST), 2)}
        assert len(rows) == 3933
        self.days = sorted({r.day for r in rows.values()})
        assert len(self.days) == 14
        self.scale = lcm(2000, *(r.t.denominator for r in rows.values()))
        streams = defaultdict(list)
        count = defaultdict(Counter)
        starts = Counter((r.day, r.tag, r.t) for r in rows.values())
        for r in rows.values():
            streams[r.day, r.tag].append(r)
            count[r.tag]["all"] += r.bit == 1
            if r.t >= 30625:
                count[r.tag][r.bit] += 1
        suspect, = [k for k, c in count.items() if (c["all"], c[1], c[0]) == (50, 25, 34)]
        self.pos = {}
        for v in streams.values():
            v.sort(key=lambda r: (r.t, r.line))
            self.pos.update({r.line: i for i, r in enumerate(v)})
        self.good = set()
        self.rows_audit = Counter()
        for r in rows.values():
            if r.tag == suspect and r.t >= 30625:
                self.rows_audit["late_change"] += 1
            elif r.day.year == 2015 and r.day.timetuple().tm_yday in (78, 91):
                self.rows_audit["clock_break"] += 1
            elif starts[r.day, r.tag, r.t] != 1:
                self.rows_audit["tied"] += 1
            elif r.end is None or r.bit not in (0, 1) or not all(r.where):
                self.rows_audit["invalid"] += 1
            else:
                self.good.add(r.line)
        self.rows_audit["valid"] = len(self.good)
        assert sum(self.rows_audit.values()) == 3933
        self.by = defaultdict(list)
        for link in read(TABLE, REGISTRY, True):
            if link["table"] != "S19A":
                continue
            r, s = rows[int(link["line"])], rows[int(link["other_line"])]
            assert r.day == s.day and r.tag != s.tag
            assert (r.tag, s.tag) == (link["tag"], link["other_tag"])
            a, b = sorted([r, s], key=lambda x: x.tag)
            ok = not (int(link["part"]) or link["click_twice"])
            self.by[a.day, a.tag, b.tag].append((a, b, ok))
        assert sum(map(len, self.by.values())) == 461

    def choose(self):
        chosen = {}
        tally = Counter()
        for (day, _, _), pairs in sorted(self.by.items()):
            degree = Counter(r.line for a, b, _ in pairs for r in (a, b))
            clean = []
            for a, b, ok in pairs:
                if not ok:
                    tally["part_or_twice"] += 1
                elif degree[a.line] > 1 or degree[b.line] > 1:
                    tally["ambiguous"] += 1
                elif a.line not in self.good or b.line not in self.good:
                    tally["invalid"] += 1
                else:
                    clean.append((a, b))
            tally["usable"] += len(clean)
            if day not in chosen or len(chosen[day]) < len(clean):
                chosen[day] = clean
        assert sum(tally.values()) == 461
        tally["selected_usable"] = sum(map(len, chosen.values()))
        return chosen, tally

    def select(self, require_alignment=True):
        chosen, tally = self.choose()
        audit = Counter()
        sample = {}
        for day, pairs in chosen.items():
            ordered = sorted(pairs, key=lambda p: self.pos[p[0].line])
            chains = []
            prior = None
            for u, v in pairwise(ordered):
                sides = list(zip(u, v))
                if any(self.pos[b.line]-self.pos[a.line] != 1 for a, b in sides):
                    audit["not_consecutive"] += 1
                elif any(a.where != b.where for a, b in sides):
                    audit["different_record_or_bout"] += 1
                elif any(b.t-a.end <= Fraction(1, 1000) for a, b in sides):
                    audit["short_or_overlap"] += 1
                elif require_alignment and not (aligned(*u) and aligned(*v)):
                    audit["openings"] += 1
                else:
                    if u != prior:
                        chains.append([self.point(*u)])
                    chains[-1].append(self.point(*v))
                    audit["edges"] += 1
                    prior = v
            if chains:
                sample[day] = chains
        assert sum(audit.values()) == sum(max(len(v)-1, 0) for v in chosen.values())
        return sample, tally, audit

    def point(self, a, b):
        return (int(a.t*self.scale), int(b.t*self.scale), int(a.bit)+2*int(b.bit))
