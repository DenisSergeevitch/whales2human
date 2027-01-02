"""Recount forecast decisions. 'pair' always means two synthetic direct sources."""
from csv import DictReader
from math import isfinite
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rays import direct_witnesses, witnesses
from scenes import GRID, HORIZONTAL, PANELS


def gain(row):
    return row["image"]-row["two"]


def win(row, m=.119075):
    return gain(row) > m and row["two"] < row["constant"]


def good(row):
    return all(row[k+"_cap"] == 0 and row[k+"_physical"] == 1 for k in ("image", "two"))


def read(path):
    rows = {panel: {v: {} for v in GRID} for panel in PANELS}
    with open(path, newline="", encoding="utf-8-sig") as src:
        for r in DictReader(src):
            entry = {k: float(r[k]) for k in r if k != "panel"}
            assert all(map(isfinite, entry.values()))
            case = rows[r["panel"]][tuple(entry[k] for k in "xyz")]
            assert entry["length"] not in case
            case[entry["length"]] = entry
    return rows


def count(rows, fn):
    return sum(bool(fn(r)) for r in rows.values())


def report(rows, label):
    print(label, "n", len(rows))
    if not rows:
        return
    for k in ("image", "two"):
        print(k, "physical, selected capped, starts capped /", len(rows)*4,
              *(int(sum(r[k+"_"+tag] for r in rows.values()))
                for tag in ("physical", "cap", "caps")))
    print("both uncapped, both physical, quality", count(rows, lambda r:
          not (r["image_cap"] or r["two_cap"])), count(rows, lambda r:
          r["image_physical"] and r["two_physical"]), count(rows, good))
    print("median loss (image, two, constant)",
          *(f"{median(r[key] for r in rows.values()):.8g}"
            for key in ("image", "two", "constant")))
    print("max loss (image, two)", *(f"{max(r[key] for r in rows.values()):.8g}"
          for key in ("image", "two")))
    print("raw, margin, raised, relative, margin with quality",
          count(rows, lambda r: win(r, 0)), count(rows, win),
          count(rows, lambda r: win(r, .129075)),
          count(rows, lambda r: r["two"] < r["constant"] and
                r["two"]*.384487 < r["image"]*.265412),
          count(rows, lambda r: win(r) and good(r)))
    peak = max(rows, key=lambda v: gain(rows[v]))
    print("largest gain", f"{gain(rows[peak]):.9g}", "at", peak)


def census(panel, cases, alternative):
    first = {v: c[280] for v, c in cases.items()}
    second = {v: c[250] for v, c in cases.items() if win(c[280])}
    both = {v for v, r in second.items() if win(r)}
    ok = {v for v in both if good(first[v]) and good(second[v])}
    last = {v: cases[v][89.037] for v in ok}
    alt = {v: c[280] for v, c in alternative.items()}
    for v in GRID:
        assert set(cases[v]) == ({280} | ({250} if v in second else set()) |
                                 ({89.037} if v in last else set()))
        assert set(alternative[v]) == {280}
        assert abs(alt[v]["constant"]-first[v]["constant"]) <= 1e-12

    print("\n"+panel)
    report(first, "primary 280 m")
    for mark in (.119075, .129075):
        key = min(GRID, key=lambda v: abs(gain(first[v])-mark))
        delta = gain(first[key])-mark
        print("nearest gain minus", mark, "at", key, f"{delta:+.9g}")
    report(second, "conditional 250 m")
    report(last, "conditional 89.037 m")
    print("vx n raw margin raised both both_good all_three")
    for x in HORIZONTAL:
        subset = {v: r for v, r in first.items() if v[0] == x}
        print(x, len(subset), count(subset, lambda r: win(r, 0)), count(subset, win),
              count(subset, lambda r: win(r, .129075)), len(both & subset.keys()),
              len(ok & subset.keys()), sum(win(last[v]) and good(last[v])
                                           for v in ok & subset.keys()))
    if panel == "pair":
        common = list(witnesses())
        for idx, label in ((4, "fixed"), (5, "free")):
            found = {row[0] for row in common if row[idx]}
            print("common record ("+label+"), margin at 280, both good", len(found),
                  len(found & second.keys()), len(found & ok))
            print("post hoc: same geometry, no penalty, margin, margin with quality",
                  sum(win(alt[v]) for v in found),
                  sum(win(alt[v]) and good(alt[v]) for v in found))
        direct = list(direct_witnesses())
        for idx, label in ((1, "fixed"), (2, "free")):
            found = {row[0] for row in direct if row[idx]}
            print("post hoc: clean pair compatible with side ("+label+"),",
                  "total, quality wins, no penalty quality wins", len(found),
                  sum(win(first[v]) and good(first[v]) for v in found),
                  sum(win(alt[v]) and good(alt[v]) for v in found))
            if label == "fixed":
                winners = [v for v in GRID if v in found and win(alt[v]) and good(alt[v])]
                if winners:
                    case = max(winners, key=lambda v: gain(alt[v]))
                    example = next(r for r in common if r[0] == case)
                    print("largest such gain without penalty", case,
                          "degrees, ms, baseline and changed gains",
                          example[1], example[2], gain(first[case]), gain(alt[case]))
    report(alt, "no penalty 280 m")
    print("loss below 1e-8 for both", count(alt, lambda r: max(r["image"], r["two"]) < 1e-8))
    for label, fn in (("raw", lambda r: win(r, 0)), ("margin", win),
                      ("quality margin", lambda r: win(r) and good(r))):
        base = {v for v in GRID if fn(first[v])}
        new = {v for v in GRID if fn(alt[v])}
        print(label, "lost, added", len(base-new), len(new-base))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O for the checks.")
    baseline = read(sys.argv[1])
    changed = read(sys.argv[2])
    print("All scenes synthetic. pair = two simulated direct sources.")
    for panel in PANELS:
        census(panel, baseline[panel], changed[panel])
