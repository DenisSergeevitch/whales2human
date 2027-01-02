"""Exact counts for the sign audit. Run from the repository root with Python 3.10+."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

ROOT = Path("experiments/coda-catalogue")
HASH = {
    "codas-gulf": "d2f5cd43c3e43d2eba0574e1cc7d5ae45539f787be32954cad687e2ee63a686d",
    "codas-pacific": "f864edb935565e52db42521b99765321286f25642205945617fa9213c941c944",
    "left-out-gulf": "525a15b47cc93d01d28c8526abef15eb4c3c30ffb822ba3867dcfde79a816d41",
    "left-out-pacific": "26dba9e1d744f7e61e529a8678dbb6d6b20bfeebd88bed7884091c608fd1fad3"}


def read(sea, kind):
    name = f"{kind}-{sea}"
    path = ROOT / (name + ".csv")
    assert sha256(path.read_bytes()).hexdigest() == HASH[name], name
    counts, chosen = Counter(), []
    grade = "clear" if kind == "codas" else "piece of a row"
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            counts["all"] += 1
            if r["grade"] != grade:
                counts["wrong grade"] += 1
                continue
            n = int(r["nClicks"])
            if not 6 <= n <= 8:
                counts["wrong length"] += 1
                continue
            g = [Decimal(r[f"ICI{i}"]) for i in range(1, n)]
            if min(g) <= 0:
                counts["nonpositive"] += 1
                continue
            sign = ""
            if 4*max(g) < 5*min(g):
                counts["low range"] += 1
            elif any(a == b for a, b in zip(g, g[1:])):
                counts["tie after range"] += 1
            else:
                sign = "".join("D" if a > b else "U" for a, b in zip(g, g[1:]))
                counts["variable"] += 1
            start = r["recording"][:8]
            day = r["utc"][:10].replace("-", "")
            if not day:
                counts["missing UTC"] += 1
            chosen.append((n, r["recorder"], start, day, sign, line))
    print(name, "kept", len(chosen), " ".join(f"{k}={counts[k]}" for k in
          ["all", "wrong grade", "wrong length", "nonpositive", "low range",
           "tie after range", "variable", "missing UTC"]))
    return chosen


def blocks(rows):
    """Connect UTC dates with recording dates and pool uncertain clocks."""
    parent = {}

    def root(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            a = parent[a]
        return a

    for _, recorder, start, day, _, _ in rows:
        a, b = root(start), root(day or "missing-"+recorder)
        parent[max(a, b)] = min(a, b)
    return {k: root(k) for k in parent if k.isdigit()}


def edges(words):
    columns = list(zip(*words))
    margins = []
    for left, right in zip(columns, columns[1:]):
        pairs = Counter(a+b for a, b in zip(left, right))
        margins.append(tuple(pairs[t] for t in ("DD", "DU", "UD", "UU")))
    return tuple(margins)


@lru_cache(None)
def limits(margins):
    """Sharp lower, sharp upper, and mean under uniform local reassignment."""
    if not margins:
        return 0, 0, Fraction()
    d, u = sum(margins[0][:2]), 0
    # For each reachable number still falling, extremes already rising cleanly.
    states = {d: (0, 0)}
    for dd, du, ud, uu in margins:
        new = {}
        for fall, (low, high) in states.items():
            for x in range(max(0, fall-du), min(fall, dd)+1):
                a = fall - x + max(0, low-ud)
                b = fall - x + min(high, uu)
                old_a, old_b = new.get(x, (a, b))
                new[x] = min(a, old_a), max(b, old_b)
        states = new
        x = d * Fraction(dd, dd+du or 1)
        u = d - x + u * Fraction(uu, uu+ud or 1)
        d = x
    return min(a for a, _ in states.values()), max(b for _, b in states.values()), u


def count(words):
    lo, hi, expected = limits(edges(words))
    observed = sum(w.startswith("D") and w.endswith("U") and "UD" not in w for w in words)
    assert lo <= observed <= hi and lo <= expected <= hi
    return observed, lo, hi, expected


def total(rows, by_day=False, mirror=False):
    groups = defaultdict(list)
    for n, rec, start, day, sign, _ in rows:
        if sign:
            key = (n, rec, day or start) if by_day else n
            groups[key].append(sign.translate(str.maketrans("DU", "UD")) if mirror else sign)
    return tuple(map(sum, zip((0, 0, 0, 0), *(count(g) for g in groups.values()))))


def describe(rows, key, mirror=False, by_day=False):
    obs, lo, hi, mean = total(rows, by_day, mirror)
    print(f"{key:<18} {len(rows):5} {obs:5} {lo:5} {hi:5} {float(mean):8.2f}",
          f"{100*lo/obs:6.2f}%" if obs else "     NA")


def report(rows, labels):
    print("panel                  n  seen   min   max   random  min/seen")
    for n in (6, 7, 8):
        describe([r for r in rows if r[0] == n], str(n))
    describe(rows, "pooled")
    describe(rows, "recorder-day", by_day=True)
    describe(rows, "mirror", mirror=True)
    describe(rows, "mirror recorder-day", by_day=True, mirror=True)
    dates = Counter(labels[r[2]] for r in rows)
    print("date blocks", len(dates), "largest first date", min(dates, key=lambda d: (-dates[d], d)))
    full_obs, full_lo, _, _ = total(rows)
    omitted = []
    for dt in sorted(dates):
        sub = [r for r in rows if labels[r[2]] != dt]
        obs, lo, hi, mean = total(sub)
        omitted.append((Fraction(lo, obs) if obs else 0, dt, len(sub), obs, lo, hi, float(mean)))
    print("omission: fraction date n seen min max random")
    for tag, record in (("least", min(omitted)), ("most", max(omitted)),
                        ("largest", min(omitted, key=lambda t: (t[2], t[1])))):
        frac, dt, n, obs, lo, hi, mean = record
        print(tag, f"{float(frac):.5f}", dt, n, obs, lo, hi, f"{mean:.2f}")
    if len(dates) < 2 or not full_obs or not all(v[3] for v in omitted):
        print("insufficient support")
    elif 2*full_lo <= full_obs:
        print("full minimum does not force a majority")
    elif min(omitted)[0] <= Fraction(1, 2):
        print("majority sensitive to deletion")
    else:
        print("majority forced even after omissions")


def main():
    assert edges(["DDDU", "DUDD"]) == edges(["DDDD", "DUDU"])
    assert count(["DDDU", "DUDD"]) == (1, 0, 1, Fraction(1, 2))
    assert count(["DDUU", "DDUU"]) == (2, 2, 2, 2)
    for sea in ("gulf", "pacific"):
        print("\n" + sea.upper())
        clear, pieces = read(sea, "codas"), read(sea, "left-out")
        labels = blocks(clear + pieces)
        for kind, rows in (("clear", clear), ("pieces", pieces)):
            print(kind)
            report(rows, labels)


if __name__ == "__main__":
    main()
