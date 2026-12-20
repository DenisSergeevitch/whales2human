"""After matching, count local timing flags and compare them to the separate angle calculation."""

import sys
from collections import Counter
from pathlib import Path

from tally import key, records


def flag(r, rule="all_50", level=0.5):
    return (level == 0.75 or r["early"] == "1") and float(r.get(rule) or 0) > level + 1e-12


def crowded(r):
    return "crowded" in (r["a_reason"], r["b_reason"])


def disjoint(rows):
    used, count = set(), 0
    for r in sorted(rows, key=lambda x: (x["file"], int(x["b"].split()[-1]))):
        marks = {(r["file"], t) for t in (r["a"] + " " + r["b"]).split()}
        if not used & marks:
            used.update(marks)
            count += 1
    return count


def totals(rows, rule="all_50"):
    full = [r for r in rows if r["coverage"] == "full"]
    strong = [r for r in full if r[rule]]
    return (
        len(full),
        len(strong),
        sum(r["early"] == "1" for r in strong),
        sum(flag(r, rule) for r in strong),
        sum(flag(r, rule, 0.75) for r in strong),
    )


def compare(folder, view):
    prior = records(folder / f"prior-{view}.csv")
    earlier = records(folder / f"earlier-{view}.csv")
    active = {key(r) for r in prior}
    for band in ("track", "fixed"):
        group = [r for r in earlier if r["band"] == band]
        seen = {(key(r), r["shift"]) for r in group}
        assert len(group) == len(seen) == 4 * len(active)
        real = {key(r): r for r in group if r["shift"] == "0"}
        assert set(real) == active
        rows = list(real.values())
        print(view, band, Counter(r["coverage"] for r in rows))
        print("real full / both strong / early / past half / past .75")
        for rule in ("all_50", "two_50", "one_50", "all_0", "two_0", "one_0"):
            print(rule, totals(rows, rule))
        print(
            "crowded, real and shifted",
            sum(map(crowded, rows)),
            sum(crowded(r) for r in group if r["shift"] != "0"),
        )
        for day in sorted({r["day"] for r in rows}):
            print(day, totals([r for r in rows if r["day"] == day]))
        common = [r for r in group if r["shift"] != "0" and r["coverage"] == real[key(r)]["coverage"] == "full"]
        print("paired real and shifted", totals([real[key(r)] for r in common]), totals(common))
        complete = [r for r in common if not crowded(r) and not crowded(real[key(r)])]
        print("both searches completed", totals([real[key(r)] for r in complete]), totals(complete))
        for level in (0.5, 0.75):
            flags = [r for r in rows if flag(r, level=level)]
            print(level, "greedy disjoint", disjoint(flags), "days", dict(Counter(r["day"] for r in flags)))
            for n in "43":
                angle = {key(r): r for r in prior if r["n"] == n and r["shift"] == "0"}
                checked = [r for r in flags if angle[key(r)]["all_50"]]
                overlap = sum(float(angle[key(r)]["all_50"]) > level for r in checked)
                print("angle", n, "covered", len(checked), "also flagged", overlap)


if __name__ == "__main__":
    for letter in sys.argv[2:] or "BC":
        compare(Path(sys.argv[1]), letter)
