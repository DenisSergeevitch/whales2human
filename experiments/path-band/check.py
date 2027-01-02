"""Two-band agreement on the same two half-tracks, offline."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations
from pathlib import Path
from statistics import mean

FILE = Path(__file__).resolve().parents[1] / "dual-viewpoint-ipi/full-tracks.tsv"
SHA = "499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b"
HALVES = (("d1", "e2"), ("e1", "d2"))
TOL = D(".15")


def read(row, band, pair):
    value, q = ("_alt_ms", "_alt_q") if band else ("_ipi_ms", "_q")
    vals = tuple(D(row[s+value] or "NaN") for s in HALVES[pair])
    quality = tuple(D(row[s+q] or "NaN") for s in HALVES[pair])
    if not all(a.is_finite() for a in vals+quality) or min(quality) < 2:
        return None
    return min(quality), vals


def best(row, band):
    options = [(value[0], -p, value[1]) for p in range(2)
               if (value := read(row, band, p))]
    if not options:
        return "-", None, None
    quality, index, vals = max(options)
    return ("+" if abs(vals[0]-vals[1]) <= TOL else "x"), -index, vals


def state(row, band):
    status, pair, original = best(row, band)
    alt, apair, _ = best(row, 1-band)
    data = (status + alt, pair, apair)
    if status != "+":
        return (*data, "excluded", None)
    candidate = read(row, 1-band, pair)
    if not candidate:
        return (*data, "unreadable", None)
    other = candidate[1]
    vals = original+other
    if max(vals)-min(vals) <= TOL:
        label = "stable"
    elif abs(other[0]-other[1]) > TOL:
        label = "disagree"
    elif abs(sum(original)-sum(other)) > 2*TOL:
        label = "meanShift"
    else:
        label = "range"
    return (*data, label, vals)


def integer_check(row, band):
    # Independent eligibility, orientation and six pairwise tests, in us.
    def number(key):
        val = D(row[key] or "NaN")
        if not val.is_finite():
            return None
        assert val*1000 == int(val*1000)
        return int(val*1000)
    bands = []
    for suffix, quality in [("_ipi_ms", "_q"), ("_alt_ms", "_alt_q")]:
        groups = []
        for left, right in [("d1", "e2"), ("e1", "d2")]:
            a, b = number(left+suffix), number(right+suffix)
            c, d = number(left+quality), number(right+quality)
            groups.append((min(c, d), a, b) if None not in (a, b, c, d) and min(c, d) >= 2000
                          else (0, None, None))
        bands.append(groups)
    out = ""
    positions = []
    for k in (band, 1-band):
        idx = int(bands[k][1][0] > bands[k][0][0])
        score, x, y = bands[k][idx]
        positions.append(idx if score else None)
        out += "-" if not score else "+" if -150 <= x-y <= 150 else "x"
    if out[0] != "+":
        return out, *positions, "excluded"
    pos = positions[0]
    _, a, b = bands[band][pos]
    q, c, d = bands[1-band][pos]
    if not q:
        label = "unreadable"
    elif all(abs(i-j) <= 150 for i, j in combinations([a, b, c, d], 2)):
        label = "stable"
    elif abs(c-d) > 150:
        label = "disagree"
    elif abs((c-a)+(d-b)) > 300:
        label = "meanShift"
    else:
        label = "range"
    return out, *positions, label


def rate(items):
    return F(sum(s == "stable" for _, _, _, s, _ in items), len(items))


def local(data, separate):
    wins, controls, weeks = 0, [], set()
    for i, (row, pair, vals, status, week) in enumerate(data):
        base = sum(vals[:2])
        rivals = defaultdict(list)
        for j, (r, p, v, _, w) in enumerate(data):
            if i == j or week != w or p != pair:
                continue
            if separate and row["file_sha256"] == r["file_sha256"]:
                continue
            four = vals[:2]+v[2:]
            rivals[abs(base-sum(v[:2]))].append(max(four)-min(four) <= TOL)
        if rivals:
            wins += status == "stable"
            ties = rivals[min(rivals)]
            controls.append(F(sum(ties), len(ties)))
            weeks.add(week)
    print("differentFile" if separate else "local", "supported", len(controls), "missing",
          len(data)-len(controls), "weeks", len(weeks), "own", wins,
          "rival credit", sum(controls), float(sum(controls)))


def report(rows, band=0, omit=False):
    transitions, result, empty = Counter(), Counter(), Counter()
    readable, misses = [], []
    switches = 0
    for line, row in rows:
        if omit and line in {326, 327, 328, 539}:
            continue
        paircode, pair, other, label, vals = state(row, band)
        assert (paircode, pair, other, label) == integer_check(row, band)
        transitions[paircode] += 1
        switches += pair is not None and other is not None and pair != other
        result[label] += 1
        if label == "unreadable":
            empty[paircode[1]] += 1
        if vals is not None:
            readable.append((row, pair, vals, label, row["iso_week"]))
            if label != "stable":
                misses.append((line, label, HALVES[pair], tuple(map(str, vals))))
    label = rows[0][1]["ocean"]
    print(label, "reverse" if band else "primary", "omit" if omit else "all")
    print("transition", dict(sorted(transitions.items())), "switches", switches)
    print("other selections on abstentions", dict(empty), "fixed", dict(result))
    print("failures", misses)
    weeks = sorted({r[-1] for r in readable})
    deps = sorted({r[0]["deployment"] for r in readable})
    details = []
    for week in weeks:
        active = [item for item in readable if item[-1] == week]
        details.append((week, len(active), rate(active)))
    if not band and not omit:
        for week, n, r in details:
            print(week, int(n*r), "/", n)
        for same_file in (False, True):
            local(readable, same_file)
    if len(weeks) < 2:
        print("unresolved")
        return transitions
    pooled = rate(readable)
    equal = mean(w[2] for w in details)
    low = [rate([r for r in readable if r[-1] != week]) for week in weeks]
    leave = [rate([r for r in readable if r[0]["deployment"] != dep]) for dep in deps] if len(deps) > 1 else []
    print("readable", len(readable), "stable", result["stable"], "weeks", len(weeks),
          "deployments", len(deps), "pooled equal minWeek maxWeek minDep maxDep",
          *(f"{100*float(x):.2f}%" for x in [pooled, equal, min(low), max(low),
                                             *([min(leave), max(leave)] if leave else [])]),
          "passes", min(pooled, equal, *low) >= F(3, 4))
    denom = len(readable)+result["unreadable"]
    print("all-match bounds", result["stable"], result["stable"]+result["unreadable"], "/", denom)
    return transitions


def boundary_checks():
    # Synthetic records exercise ties, exact tolerances and abstentions.
    row = {half + suffix: "2" for half in sum(HALVES, ())
           for suffix in ("_q", "_alt_q", "_ipi_ms", "_alt_ms")}
    row["e2_alt_ms"] = "2.15"
    assert state(row, 0)[:4] == ("++", 0, 0, "stable")
    row["e2_alt_ms"] = "2.151"
    assert state(row, 0)[:4] == ("+x", 0, 0, "disagree")
    row["d1_alt_ms"] = "2.151"
    assert state(row, 0)[:4] == ("++", 0, 0, "meanShift")
    row["d1_alt_q"] = "1.999"
    assert state(row, 0)[:4] == ("++", 0, 1, "unreadable")
    row["d2_alt_ms"] = ""
    assert state(row, 0)[:4] == ("+-", 0, None, "unreadable")


def main():
    boundary_checks()
    buf = FILE.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(buf).hexdigest() == SHA
    rows = list(enumerate(DictReader(StringIO(buf.decode()), delimiter="\t"), 2))
    assert len(rows) == 561
    for ocean, ref in [("Atlantic", (129, 154, 132, 153)), ("Pacific", (43, 50, 24, 32))]:
        data = [(i, row) for i, row in rows if row["ocean"] == ocean]
        counts = report(data)
        check = tuple(sum(n for k, n in counts.items() if k[i] in tests)
                      for i in [0, 1] for tests in ["+", "+x"])
        assert check == ref
        report(data, band=1)
        report(data, omit=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to retain file and decision checks")
    main()
