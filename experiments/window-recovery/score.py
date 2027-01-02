"""Cross-read starts in the original T-1539 open windows. Python 3.12."""
import csv
import hashlib
import io
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

HASHES = {
    "": "04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0",
    "-windows": "a006c73daa5067e646e0c74849c1d9aefdad51e84c1f9bfc97cea4f067985e89",
    "-encounters": "5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66",
    "-judge-windows-1": "54f2a85e17517697f262c6b03e5e37f30d899ec5c99bdc400c1eba7c50297e9a",
    "-judge-windows-2": "6aeb1d823ca6f904b3dacff799add45b7568fc47f29f968c764e2cf039260e84",
}


def read(suffix):
    b = (Path(sys.argv[1]) / ("hawaii-codas" + suffix + ".csv")).read_bytes()
    b = b.replace(b"\r\n", b"\n")
    assert hashlib.sha256(b).hexdigest() == HASHES[suffix]
    return list(csv.DictReader(io.StringIO(b.decode())))


def data(number):
    windows = read("-windows")
    last = max(w["encounter"] for w in windows)
    valid = {w["window"]: w for w in windows
             if w["encounter"] != last or number(w["start"]) < 77164}
    assert len(windows) == 40 and len(valid) == 36
    codes = read("")
    arrays = {r["encounter"]: r for r in read("-encounters")}
    reviews = [read(f"-judge-windows-{i}") for i in (1, 2)]
    assert all({r["window"] for r in ls} == {w["window"] for w in windows}
               for ls in reviews)
    records = []
    for key, w in valid.items():
        e = w["encounter"]
        x = number(w["start"])
        array = arrays[e]
        readings = [[(number(r["time"]), number(r["height"]), int(r["clicks"]))
                     for r in ls if r["window"] == key and r["time"] != "none"]
                    for ls in reviews]
        hits = [(number(r["start"]) - x, number(r["delay_ms"]) / number(array["ratio"]),
                 int(r["clicks"])) for r in codes if r["encounter"] == e
                and number(r["end"]) > x and number(r["start"]) < x + 10]
        records.append((e, x, array["field_encounter"], w["stratum"], *readings, hits))
    return records


def close(a, b, dt, dh, counts):
    return abs(a[0]-b[0]) < dt and abs(a[1]-b[1]) < dh and (
        not counts or abs(a[2]-b[2]) <= 1)


def published(rs):
    def verify(a, bs):
        return any(close(a, b, .3, .06, False) for b in bs)

    agree = [verify(a, cs) for *_, first, second, cs in rs
             for a in first if verify(a, second)]
    print("Source any-match, windows / both / both and listed:",
          len(rs), len(agree), sum(agree))
    assert (len(rs), len(agree), sum(agree)) == (36, 15, 8)


def match(anchors, candidates, cut):
    # Each partial state keeps the used anchors and used targets.
    states = {(0, 0)}
    for i, a in enumerate(anchors):
        states |= {(used | 1 << i, busy | 1 << j)
                   for used, busy in states for j, b in enumerate(candidates)
                   if not busy & 1 << j and close(a, b, *cut)}
    k = max(used.bit_count() for used, _ in states)
    return {used for used, _ in states if used.bit_count() == k}


def per_window(a, b, c, cut):
    out = set()
    for seen, listed in product(match(a, b, cut), match(a, c, cut)):
        out.add(((seen & listed).bit_count(), (listed & ~seen).bit_count(),
                 (seen & ~listed).bit_count(), len(a) - (seen | listed).bit_count()))
    return out


def add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def combine(sets, n=4):
    total = {(0,)*n}
    for s in sets:
        total = {add(a, b) for a in total for b in s}
    return sorted(total)


def gap(t):
    a, b, c, d = t
    return F(a, a+b)-F(c, c+d) if (a+b)*(c+d) else None


def report(label, tables):
    for t in tables:
        g = gap(t)
        print(f"{label:21} {str(t):18} D =",
              "undefined" if g is None else f"{str(g):>8} {float(g):+.4f}")


def margins(t, mode):
    # Keep both denominators positive. Null denotes impossible over all budgets.
    before = gap(t)
    if before is None:
        return None
    for cost in range(1, 2*sum(t)+2):
        for a in range(cost+1):
            for b in range(cost+1-a):
                for c in range(cost+1-a-b):
                    change = (a, b, c, cost-a-b-c)
                    new = add(t, tuple(mode*y for y in change))
                    if min(new) < 0 or gap(new) is None:
                        continue
                    if (gap(new) >= F(1, 5)) != (before >= F(1, 5)):
                        return cost, change, new
        if mode == -1 and cost >= sum(t)-2:
            break
    # For additions: adding N listed misses and N unlisted hits drives D
    # to <=0. Adding N listed hits and N unlisted misses drives D above .2.
    return None


def analyse(rs, reverse, dt="0.30", dh="0.06", counts=False, detail=False):
    cut = F(dt), F(dh), counts
    by = [(h, s, per_window(b, a, c, cut) if reverse else per_window(a, b, c, cut))
          for _, _, h, s, a, b, c in rs]
    full = combine(k for _, _, k in by)
    report(f"{dt} s / {dh} ms" + (" +/-1" if counts else ""), full)
    if not detail:
        return
    print("Windows with distinct optimal count tables:", sum(len(k)>1 for _, _, k in by))
    for t in full:
        print("  at least five per side:", min(sum(t[:2]), sum(t[2:])) >= 5)
        for direction, what in ((-1, "drop"), (1, "add ")):
            print(" ", what, "(number, changed cells, new table)", margins(t, direction))
    for s in ("many", "few"):
        report(s, combine(k for _, name, k in by if name == s))
    groups = list(dict.fromkeys(h for h, _, _ in by))
    pool = []
    for j, h in enumerate(groups):
        one = combine(k for g, _, k in by if g == h)
        report(f"field {j+1}", one)
        report(f"omit field {j+1}", combine(k for g, _, k in by if g != h))
        pool.append([gap(t) for t in one])
    means = set()
    for draws in product(*pool):
        defined = [d for d in draws if d is not None]
        means.add((len(defined), sum(defined)/len(defined) if defined else None))
    print("Equally weighted fields with both sets, (count, mean D):", sorted(means))


if __name__ == "__main__":
    published(data(float))
    panel = data(F)
    print("Dates / field encounters / strata:", len({r[0] for r in panel}),
          len({r[2] for r in panel}), dict(Counter(r[3] for r in panel)))
    overlaps = sum(a[0] == b[0] and abs(a[1]-b[1]) < 10
                   for a, b in combinations(panel, 2))
    print("Intersecting window pairs:", overlaps)
    for flip in [False, True]:
        print("\nAnchor reader", 1 + flip)
        print("Table = listed found, listed missed, unlisted found, unlisted missed")
        analyse(panel, flip, detail=True)
        analyse(panel, flip, "0.15", "0.03")
        analyse(panel, flip, "0.60", "0.12")
        analyse(panel, flip, counts=True)
