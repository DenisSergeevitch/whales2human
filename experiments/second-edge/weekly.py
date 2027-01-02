"""Private event rows to public week sums. Only Python's standard library."""
import csv
import sys
from collections import defaultdict
from pathlib import Path


def source(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def aggregate(folder):
    byweek = defaultdict(list)
    for row in source(folder / "native.csv"):
        byweek[row["week"]].append(row)
    events = defaultdict(dict)
    for v in source(folder / "grid.csv"):
        key = v["week"], v["case"], v["sample"]
        dt = int(v["displacement"])
        assert dt not in events[key]
        events[key][dt] = v
    result = []
    for week, rows in sorted(byweek.items()):
        r = rows[0]
        block = dict(week=week, season=r["season"], cases=len(rows))
        for field in ("interior", "observed", "filled", "edge", "close", "kept"):
            block[field] = sum(int(v[field]) for v in rows)
        block["bad"] = sum(any(v[x] == "length" or float(v[x]) > 1 for x in
                              ("error_A_ms", "error_B_ms")) for v in rows)
        subset = [e for (w, c, s), e in events.items() if w == week]
        assert len(subset) == block["kept"] and all(set(e) == {-2, 0, 2} for e in subset)
        block["marks"] = len({s for w, c, s in events if w == week})
        for row in rows:
            same = [e for (w, c, s), e in events.items() if w == week and c == row["case"]]
            assert len(same) == int(row["kept"])
            assert all(v["recording"] == row["recording"] for e in same for v in e.values())
        for dt, tag in [(0, "C"), (-2, "E"), (2, "L")]:
            a = [e[dt] for e in subset]
            block[tag+"miss"] = sum(v["ordinary0"] != v["full"] for v in a)
            for x in ("full", "ordinary0", "ordinaryBefore", "ordinaryAfter",
                      "fixed0", "fixedBefore", "fixedAfter", "shared", "split",
                      "rawShared", "rawSplit", "mirrorShared", "mirrorSplit"):
                block[tag+x] = sum(int(v[x]) for v in a)
            for x in ("noise_dB", "mirror_dB"):
                block[tag+x] = f"{sum(float(v[x]) for v in a):.9f}"
            diffs = [int(v["split"])-int(v["shared"]) for v in a]
            block[tag+"up"] = sum(x > 0 for x in diffs)
            block[tag+"down"] = sum(x < 0 for x in diffs)
        result.append(block)
    return result


if __name__ == "__main__":
    rows = aggregate(Path(sys.argv[1]))
    writer = csv.DictWriter(sys.stdout, rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
