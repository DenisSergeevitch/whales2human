"""Recompute the two #5660 pilots from public GitHub comment bodies."""
import csv
import re
import sys
from hashlib import sha256
from itertools import product
from pathlib import Path


def check(ok, context):
    if not ok:
        raise ValueError(context)


def load(paths):
    expected = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        expected[name] = digest
    found = {}
    for i, path in enumerate(paths, 1):
        body = Path(path).read_text(encoding="utf-8")
        for file, data in re.findall(r"<summary>(\w+\.csv)</summary>\s+```csv\n(.*?)```", body, re.S):
            name = f"{i}/{file}"
            check(name not in found and sha256(data.encode("ascii")).hexdigest()
                  == expected.get(name), name)
            found[name] = list(csv.DictReader(data.splitlines()))
    check(found.keys() == expected.keys(), "missing tables")
    return found


def vector(row, method, n=12):
    values = tuple(int(row[method+"_"+k]) for k in "CWMA")
    check(min(values) >= 0 and sum(values) == n, (method, values))
    return values


def total(rows, method):
    return tuple(map(sum, zip(*(vector(r, method) for r in rows))))


def primary(r):
    return (r["q"], r["delay"]) == ("10", "step")


def key(r):
    return tuple(r[k] for k in ("minute", "q", "delay", "path", "phase"))


def margin(x, y, wins, losses, n):
    both = x - wins
    check(both == y - losses and min(both, wins, losses, n-both-wins-losses) >= 0,
          (x, y, wins, losses, n))


def compare(rows, pairs, minutes, a, b, wave, first):
    print(a, "vs", b, "by minute and total (C/W/M/A)")
    for m in (*minutes, "all"):
        group = [r for r in rows if m == "all" or r["minute"] == m]
        print(m, total(group, a), total(group, b))
    field, other = ("path", "phase") if wave else ("phase", "path")
    for label in ("CI" if wave else "EB"):
        group = [r for r in rows if r[other] == label]
        print("class", label, total(group, a), total(group, b))
    passed = 0
    for omit, cross in product(("all", *minutes), "EB" if wave else "CI"):
        group = [r for r in rows if r["minute"] != omit and r[field] == cross]
        n, cut = (36, 29) if omit == "all" else (24, 20)
        cells = [total([r for r in group if r[other] == k], a)
                 for k in ("CI" if wave else "EB")]
        x, y = total(group, a)[0], total(group, b)[0]
        ok = x > y and all(c >= cut and w <= 1 for c, w, _, _ in cells)
        if first:
            pair = pairs[omit, cross]
            check((a, b, x, y, int(ok)) == (pair["candidate"], pair["reference"],
                  int(pair["correct"]), int(pair["ref_correct"]), int(pair["pass"])), pair)
            wins, losses = int(pair["only_candidate"]), int(pair["only_ref"])
        else:
            wins, losses = map(sum, zip(*(pairs[key(r), a, b] for r in group)))
        margin(x, y, wins, losses, 2*n)
        print(omit, cross, *cells, x, y, wins, losses, "pass" if ok else "fail")
        passed += ok
    print("comparisons passed", passed, "of 8")
    return passed == 8


def replay(data, i, minutes):
    def table(name):
        return data[f"{i}/{name}.csv"]

    grid = set(product(minutes, ("1", "10"), ("fixed", "ramp", "step"), "EB", "CI"))
    records = table("minute")
    check(len(records) == len(grid) and set(map(key, records)) == grid, "minute grid")
    for r in records:
        for k in r:
            if k.endswith("_C"):
                vector(r, k[:-2])
    rows = [r for r in records if primary(r)]
    bare = table("control" if i == 1 else "bare")
    check(sorted(r["minute"] for r in bare) == list(minutes), "bare grid")
    for r in bare:
        status = ("weak", "competing", "partial")
        check(sum(int(r[k]) for k in status) == 12 and
              all(int(r[k]) == 0 for k in r if k not in (*status, "minute")), r)
    n = 12 * (len(records) + len(bare))
    print("Round", i, "inserted", len(records)*12, "bare 36, calls 0, implied views", 2*n)
    print("Omission rows: omitted, stratum, candidate cells (C then I or E then B),",
          "correct, reference correct, paired gains, losses, gate")
    if i == 1:
        pairs = {(r["omit_or_all"], r["cross"]): r for r in table("paired")}
        check(len(pairs) == len(table("paired")) == 16, "paired grid")
        compare(rows, pairs, minutes, "FIR", "corr", True, True)
        compare(rows, pairs, minutes, "wide", "near", False, True)
        for p in "EB":
            exact = [r for r in table("exact") if primary(r) and r["path"] == p and r["phase"] == "C"]
            print("Exact centres FIR copies", p, total(exact, "exact_FIR"))
        for shift in (-10, 10):
            print("Wide q10 all delays shift", shift,
                  total([r for r in table("stress") if r["q"] == "10"], f"wide_{shift}_9"))
        return

    by_key = {key(r): r for r in records}
    pairs = {}
    for r in table("changes"):
        k, a, b = key(r), r["candidate"], r["reference"]
        w, l = int(r["only_candidate"]), int(r["only_ref"])
        check((k, a, b) not in pairs, "duplicate switch row")
        margin(vector(by_key[k], a)[0], vector(by_key[k], b)[0], w, l, 12)
        pairs[k, a, b] = (w, l)
    check(len(pairs) == 576, "pair coverage")
    phase = compare(rows, pairs, minutes, "phase", "fir", True, False)
    timing = compare(rows, pairs, minutes, "longsafeA", "longv1", False, False)
    clock = table("clock")
    check(len(clock) == 108, "clock grid")
    for r in clock:
        v = vector(r, "safeA", 48)
        if r["shift"] == "0" and r["bound"] == "9":
            check(v == total([s for s in records if key(s)[:3] == (r["minute"], r["q"], r["delay"])], "longsafeA"),
                  "clock at zero")
    for shift in ("-10", "10"):
        wrong = sum(int(r["safeA_W"]) for r in clock
                    if (r["q"], r["shift"], r["bound"]) == ("10", shift, "9"))
        print("Guarded 2A q10 all delays shift", shift, "wrong", wrong)
        timing &= wrong == 0
    deleted = table("deleted")
    check(len(deleted) == 12 and set(map(key, deleted)) == set(map(key, rows))
          and all(int(r["n"]) == 12 for r in deleted), "deletion grid")
    for method in ("v1", "safeA", "safeB"):
        calls = [sum(int(r[method]) for r in deleted if r["minute"] == m) for m in minutes]
        print("Deletion calls", method, calls, sum(calls), "of 144")
        if method == "safeA":
            timing &= sum(calls) == 0
    print("Round 2 phase", phase, "timing", timing)


if __name__ == "__main__":
    tables = load(sys.argv[1:])
    replay(tables, 1, ("009", "013", "017"))
    replay(tables, 2, ("010", "014", "018"))
