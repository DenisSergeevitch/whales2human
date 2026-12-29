"""Independent reconstruction of the R2 comparisons in #1940."""

from collections import Counter, defaultdict
from csv import DictReader
from dataclasses import dataclass
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations
from statistics import median

DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = (2015, 90)
HELD = [(2014, 119), (2015, 78), (2015, 91)]
GRID = (25, 50, 75, 100, 150, 200, 300)


@dataclass
class Call:
    line: int
    day: tuple
    tag: str
    excerpt: str
    n: int
    t: object
    gaps: tuple
    pulse: object
    worn: bool


def parse(path, number, exclude):
    data = path.read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Check input revision")
    src = DictReader(StringIO(data.decode("utf-8-sig"), newline=""))
    rows = []
    counts = defaultdict(Counter)
    for i, raw in enumerate(src, 2):
        r = {k: v.strip() for k, v in raw.items()}
        s = r["Date"].replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
        d, m, y = map(int, s.split("-"))
        key = y, date(y, m, d).timetuple().tm_yday
        t = number(r["TsTo"])
        n = int(F(r["nClicks"]))
        gaps = [r[f"ICI{k}"] for k in range(1, min(n, 41))]
        if "" in gaps:
            gaps = gaps[:gaps.index("")]
        pulses = [number(r[f"IPI{k}"] or 0) for k in range(1, min(n, 40)+1)]
        values = [x for x in pulses if 0 < x < 60000]
        ipi = median(values) if len(values) >= 3 else None
        flag = F(r["Focal"] or -1)
        rows.append(Call(i, key, r["Tag"], r["REC"], n, t,
                         tuple(map(number, gaps)), ipi, flag == 1))
        counts[r["Tag"]]["all"] += flag == 1
        if t >= 30625:
            counts[r["Tag"]][flag] += 1
    assert len(rows) == 3933
    if exclude:
        special, = [k for k, v in counts.items() if (v["all"], v[1], v[0]) == (50, 25, 34)]
        rows = [r for r in rows if r.tag != special or r.t < 30625]
        assert len(rows) == 3933-59
    return rows


def pair(a, b, tol):
    right = defaultdict(list)
    for y in b:
        if len(y.gaps) == min(y.n-1, 40):
            right[y.n].append(y)
    candidates = []
    for x in a:
        if x.n >= 3 and len(x.gaps) == min(x.n-1, 40):
            for y in right[x.n]:
                if all(abs(i-j) <= tol for i, j in zip(x.gaps, y.gaps, strict=True)):
                    candidates.append((x, y, x.t-y.t))
    if not candidates:
        return []
    bins = Counter(round(d) for _, _, d in candidates)
    center = min(k for k in bins if bins[k] == max(bins.values()))
    kept = [v for v in candidates if abs(v[2]-center) <= 5]
    mid = median(d for _, _, d in kept)
    for i in range(2):
        groups = defaultdict(list)
        for v in kept:
            groups[v[i].line].append(v)
        kept = [min(rows, key=lambda x: abs(x[2]-mid)) for rows in groups.values()]
    return [(x, y) for x, y, _ in kept]


def compile_rows(rows, number):
    grouped = defaultdict(lambda: defaultdict(list))
    for r in rows:
        grouped[r.day][r.tag].append(r)
    linked = defaultdict(list)
    used = set()
    for day, by in sorted(grouped.items()):
        for a, b in combinations(sorted(by), 2):
            if a[:5] != b[:5]:
                continue
            for x, y in pair(by[a], by[b], number("0.002")):
                linked[day].append((x, y))
                used.update((x.line, y.line))
    values = defaultdict(list)
    for r in rows:
        if r.worn and r.line not in used and r.pulse is not None:
            values[r.day, r.tag].append(r.pulse)
    signatures = {k: median(v) for k, v in values.items() if len(v) >= 10}
    return linked, signatures


def decision(v, a, b, delta):
    if v is None:
        return None
    x, y = abs(v-a), abs(v-b)
    return int(x < y) if min(x, y) <= delta and x != y else None


def classify(links, sig, delta):
    counts = Counter()
    groups = defaultdict(list)
    seen = set()
    for x, y in links:
        a, b = sig.get((x.day, x.tag)), sig.get((y.day, y.tag))
        if a is None or b is None:
            counts["no_signatures"] += 1
            continue
        votes = {decision(z.pulse, a, b, delta) for z in (x, y)}-{None}
        if not votes:
            counts["neither"] += 1
        elif len(votes) == 2:
            counts["conflict"] += 1
        else:
            assert not ({x.line, y.line} & seen)
            seen.update((x.line, y.line))
            counts["single"] += 1
            key = (x.day, x.tag, y.tag), x.excerpt, y.excerpt
            groups[key].append((x.t, y.t, votes.pop()))
    assert sum(counts.values()) == len(links)
    return counts, dict(groups)


def sample(path, number, exclude=False):
    rows = parse(path, number, exclude)
    links, sig = compile_rows(rows, number)
    print("Rows, all matched", len(rows), sum(map(len, links.values())))
    allowed = []
    print("Development microseconds matches no_signatures neither conflict single")
    for d in GRID:
        counts, _ = classify(links[DEV], sig, number(d)/1000)
        print(d, len(links[DEV]), *(counts[k] for k in ("no_signatures", "neither", "conflict", "single")))
        n = counts["single"]+counts["conflict"]
        if n and 20*counts["conflict"] <= n:
            allowed.append(d)
    picked = max(allowed, default=GRID[0])
    print("Selected", picked)
    held = {}
    print("Held date matches no_signatures neither conflict single")
    for i, day in enumerate(HELD, 1):
        counts, z = classify(links[day], sig, number(picked)/1000)
        print(i, len(links[day]), *(counts[k] for k in ("no_signatures", "neither", "conflict", "single")))
        held.update(z)
    return held


def original(groups, number):
    agree = disagree = ties = vertices = excerpts = 0
    eps = number("0.0001")
    for marks in groups.values():
        used = set()
        for i, j in combinations(range(len(marks)), 2):
            x, y, flag = marks[i]
            xx, yy, other = marks[j]
            if flag == other or abs(x-xx) > 30:
                continue
            left, right = (x-y, xx-yy) if flag else (xx-yy, x-y)
            if left < right-eps:
                agree += 1
            elif left > right+eps:
                disagree += 1
            else:
                ties += 1
                continue
            used.update((i, j))
        vertices += len(used)
        excerpts += bool(used)
    print("Original agree disagree tie distinct nontie calls excerpts", agree, disagree,
          ties, vertices, excerpts)
