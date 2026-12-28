"""Reproduce the two primary samples, bound disputed subsets and show date support."""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import links, read
from enclose import enclose, overall


def down(x):
    return f"{(x*10**6 // 1)/10**6:.6f}"


def up(x):
    return f"{(-(-x*10**6 // 1))/10**6:.6f}"


def interval(q):
    return " ".join((down(q[0]), up(q[1]))) if q else "-"


def point(label, rows):
    b, g, by_day = enclose(rows, set())
    assert g and b[0] == b[1] and g[0] == g[1]
    print(label, "names rows dates scored scored_dates wins beta gain",
          len({r.cell[0] for r in rows}), len(rows), len(by_day),
          sum(f.possible for f in by_day.values()),
          sum(bool(f.possible) for f in by_day.values()),
          sum(bool(f.gain and f.gain[0] > 0) for f in by_day.values()),
          f"{float(b[0]):.9f}", f"{float(g[0]):.9f}")
    return float(g[0])


def bounds(label, rows, optional):
    b, g, folds = enclose(rows, optional)
    print(label, "optional", len(optional), "beta", interval(b), "gain", interval(g))
    print("day mandatory possible beta_low beta_high gain_low gain_high")
    for day, f in folds.items():
        print(day, f.mandatory, f.possible, interval(f.beta), interval(f.gain))
    print("scored rows", sum(f.mandatory for f in folds.values()),
          sum(f.possible for f in folds.values()),
          "scored dates", sum(bool(f.mandatory) for f in folds.values()),
          sum(bool(f.possible) for f in folds.values()))
    assert any(f.mandatory for f in folds.values())
    omit = [overall(f for d, f in folds.items() if d != date)
            for date, original in folds.items() if original.possible]
    print("omit one scored date, fits fixed", down(min(o[0] for o in omit)),
          up(max(o[1] for o in omit)))


def main(s01, s19):
    samples = {}
    for name, path, count, gain in [("S01", s01, 2732, .043422),
                                   ("S19A", s19, 1294, .073755)]:
        rows = samples[name] = read(path, name)
        main, extended, drop, opposite, pairs, discordant = links(rows, name)
        print(name, "eligible links different_names", len(rows), pairs, discordant)
        ref = [r for r in rows if r.line not in drop]
        result = point("reference", ref)
        assert len(ref) == count and abs(gain-result) <= .000001
        point("opposite", [r for r in rows if r.line not in opposite])
        point("fixed_main", [r for r in rows if r.line not in main])
        point("all", rows)
        bounds("primary", rows, main)
        bounds("extended", rows, extended)
    early = [r for r in samples["S01"] if 2005 <= int(r.date[:4]) <= 2012]
    codes = {r.cell[0] for r in samples["S19A"]}
    point("2005-2012", early)
    point("2005-2012 without_shared_ids", [r for r in early if r.cell[0] not in codes])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
