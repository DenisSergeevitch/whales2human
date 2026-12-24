#!/usr/bin/env python3
"""How many codas of one public table are also in another? See table-overlap.md.

  python table_overlap.py [FOLDER]      FOLDER (default: this one) holds the seven files of FILES. Needs NumPy, SciPy, openpyxl.

A coda of five or more clicks matches when the other table has, on the same date, a coda with the same number of clicks and
every gap equal within 1.01 ms (one unit of the coarsest rounding). Matching is one to one. Chance: the same count after the
second table's dates are moved cyclically by 1 to 10 of its dates. Prints counts only."""
import collections, csv, datetime as D, hashlib, itertools, re, sys
from pathlib import Path
import numpy as np, openpyxl
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

TOL = .00101
FILES = {  # name: file, SHA-256
    "S01 history": ("DominicaCodas.csv", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "S01 dialogues": ("sperm-whale-dialogues.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    "S19A": ("dswp-2014-2016-retagged-maor-2025.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
    "S28V": ("rsos211737_si_002.xlsx", "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"),
    "S02": ("pacific_coda_data.csv", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    "S19": ("IDcallR_SpermWhaleCodas.csv", "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"),
    "S782M": ("S782M.csv", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71")}
YEAR = {"061": 2015, "078": 2015, "085": 2015, "090": 2015, "091": 2015, "097": 2015, "100": 2015, "103": 2016,
        "106": 2014, "114": 2014, "115": 2016, "119": 2014, "133": 2016, "134": 2016}  # tag names carry the day of the year only
Coda = collections.namedtuple("Coda", "date place key n gaps")


def tag(name):
    return (D.date(YEAR[name[2:5]], 1, 1) + D.timedelta(int(name[2:5]) - 1)).isoformat()


def us(text):
    m = re.fullmatch(r"(\d+)/(\d+)/(\d{4})", text.strip())
    return f"{m[3]}-{int(m[1]):02}-{int(m[2]):02}" if m else ""


def uk(text):
    d, m, y = re.split("[-/]", text)
    return f"{y}-{m}-{d}"


READ = {  # name: date, place, key, clicks
    "S01 history": lambda r: (uk(r["Date"]), "", r["codaNUM2018"], r["nClicks"]),
    "S01 dialogues": lambda r: (tag(r["REC"]), "", "", r["nClicks"]),
    "S19A": lambda r: (tag(r["Tag"]), "", r["codaNUM2018"], r["nClicks"]),
    "S28V": lambda r: (D.date(r["Year"], r["Month"], r["Day"]).isoformat(), r["LocName"], r["coda#"], r["NumClicks"]),
    "S02": lambda r: (r["date"] if len(r["date"]) == 10 else "", r["loc"], r["coda_number"], r["nclicks"]),
    "S19": lambda r: (us(r["date"]), r["recloc"], r["codanum"], r["nclicks"]),
    "S782M": lambda r: (us(r["date"]), r["loc"], r["codanum"], r["nclicks"])}


def load(name, folder):
    path = folder / FILES[name][0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != FILES[name][1]:
        raise SystemExit(f"{path.name}: another version than the one counted here")
    if path.suffix == ".xlsx":
        rows = openpyxl.load_workbook(path, read_only=True)["FULL"].iter_rows(values_only=True); head = next(rows)
        rows = [dict(zip(head, v)) for v in rows if v[0]]
    else:
        with open(path, encoding="utf-8-sig", newline="", errors="replace") as f: rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        date, place, key, n = READ[name](r); n = int(float(n)); gaps = tuple(float(r.get(f"ICI{i}") or 0) for i in range(1, n))
        if n >= 3 and all(g > 0 for g in gaps): out.append(Coda(date, str(place), str(key), n, gaps))   # a table with nine gap columns loses calls of 11+ clicks
    return out


def match(x, y):
    """Largest one-to-one matching of two lists; pairs of positions."""
    out, by = [], collections.defaultdict(lambda: ([], []))
    for i, c in enumerate(x): by[c.n][0].append(i)
    for j, c in enumerate(y): by[c.n][1].append(j)
    for p, q in by.values():
        if p and q:
            a, b = np.array([x[i].gaps for i in p]), np.array([y[j].gaps for j in q])
            m = maximum_bipartite_matching(csr_matrix(np.array([(abs(b - g) <= TOL).all(1) for g in a])), perm_type="column")
            out += [(p[i], q[j]) for i, j in enumerate(m) if j >= 0]
    return out


def days(codas):
    d = collections.defaultdict(list)
    for c in codas:
        if c.date: d[c.date].append(c)
    return d


def shared(x, y, shift=0):
    """Pairs of codas matched by date; shift moves the dates of y."""
    X, Y = days(x), days(y); d = sorted(Y); source = dict(zip(d, d[shift:] + d[:shift]))
    return {k: [(X[k][i], Y[source[k]][j]) for i, j in match(X[k], Y[source[k]])] for k in sorted(X) if k in source}


def main(folder):
    every = {n: load(n, folder) for n in FILES}; T = {n: [c for c in v if c.n >= 5] for n, v in every.items()}
    print("table | codas of 5+ clicks with all gaps | dates | first | last")
    for n, v in T.items(): d = days(v); print(n, len(v), len(d), min(d), max(d), sep=" | ")
    print("\nA | B | dates in both | codas of A on them | of B | same codas | chance | share of all A | share of all B")
    keep = {}
    for a, b in itertools.combinations(T, 2):
        both = days(T[a]).keys() & days(T[b]).keys()
        if not both: print(a, b, 0, sep=" | "); continue
        keep[a, b] = s = shared(T[a], T[b]); n = sum(map(len, s.values()))
        chance = np.mean([sum(map(len, shared(T[a], T[b], k).values())) for k in range(1, 11)])
        print(a, b, len(both), sum(c.date in both for c in T[a]), sum(c.date in both for c in T[b]), n, f"{chance:.1f}", f"{n / len(T[a]):.1%}", f"{n / len(T[b]):.1%}", sep=" | ")
    print("\nA | B | year: codas of A, codas of B, same, dates in both")
    for (a, b), s in keep.items():
        year = lambda v: collections.Counter(c.date[:4] for c in v)
        A, B, n, d = year(T[a]), year(T[b]), collections.Counter(), collections.Counter(k[:4] for k in s)
        for k, v in s.items(): n[k[:4]] += len(v)
        if sum(n.values()): print(a, b, "; ".join(f"{y}: {A[y]}, {B[y]}, {n[y]}, {d[y]}" for y in sorted(d)), sep=" | ")
    s = [p for v in keep["S01 history", "S19A"].values() for p in v]; keyed = [p for p in s if p[1].key]
    print("\nSame printed coda number among S01 history and S19A matches:", sum(float(p[0].key) == float(p[1].key) for p in keyed), "of", len(keyed), "with a number")
    history, retag = T["S01 history"], T["S19A"]; near = lambda c, d: c.date == d.date and c.n == d.n and all(abs(g - h) <= TOL for g, h in zip(c.gaps, d.gaps))
    number = collections.defaultdict(list)
    for c in history: number[float(c.key)].append(c)
    print("Joined by coda number instead:", sum(any(near(c, d) for d in number.get(float(c.key), ())) for c in retag if c.key), "S19A codas have the same date, clicks and gaps under the same number")
    left = T["S19"]
    for b in ("S01 history", "S28V", "S02", "S782M"):
        gone = {id(p[0]) for v in shared(left, T[b]).values() for p in v}; left = [c for c in left if id(c) not in gone]
        print(f"S19 codas left after taking out {b}:", len(left))
    print("Balearic codas of 3 | 4 | 5+ clicks in S19, in S782M, same:", *(f"{len(x)}, {len(y)}, {sum(map(len, shared(x, y).values()))}" for lo, hi in ((3, 3), (4, 4), (5, 99))
          for x, y in [[[c for c in every[t] if c.place == 'BAL' and lo <= c.n <= hi] for t in ("S19", "S782M")]]), sep=" | ")
    old = [c for c in T["S28V"] if c.date < "1996"]; print("S28V 1981-1995:", len(old), "of them in S19:", sum(map(len, shared(old, T["S19"]).values())))
    pace = [c for c in T["S19"] if c.place == "CAR" and c.date < "1996"]; hit = {id(p[0]) for v in shared(old, pace).values() for p in v}    # the rows watkins-pace.md scored
    print("Scored by Watkins pace (S19 CAR to 1995):", len(pace), "on", len(days(pace)), "dates; of them in S28V:", len(hit))
    named = {id(p[0]): p[1].place for v in shared(old, T["S19"]).values() for p in v}; rest = collections.defaultdict(list)
    for c in old:
        if id(c) not in hit: rest[named.get(id(c), "not in S19")].append(c.date)
    print("S28V 1981-1995 beyond those:", sum(map(len, rest.values())), "|", "; ".join(f"{k}: {len(v)} on {len(set(v))} dates, {min(v)[:4]}-{max(v)[:4]}" for k, v in sorted(rest.items())))
    on = sum(c.date in days(pace) for c in old); print("S28V codas on the dates of Watkins pace:", on)
    out = [c for c in T["S28V"] if not "2005" <= c.date[:4] <= "2016"]; print("S28V outside 2005-2016:", len(out), "of them in S01 history on the same date:", sum(map(len, shared(out, T["S01 history"]).values())))
    apr = [c for c in T["S19A"] if c.date == "2016-04-12"]; print("S19A sw103a:", len(apr), "in S01 dialogues", len(match(apr, T["S01 dialogues"])), "| in S01 history", sum(map(len, shared(apr, T["S01 history"]).values())))


main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path())
