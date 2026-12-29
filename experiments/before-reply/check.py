"""Recount the public rounded boxes. --compare also compares a private raw reconstruction."""

import argparse
from collections import defaultdict
import csv
from itertools import combinations, product
import io
from math import asin, acos, tan, sin, cos, radians, degrees, sqrt, hypot
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inputs import table, external
from bounds import bound, evaluate

M = 1450 / 1550
FIELDS = "phase index day device file retained status same n_B enough wide_rank".split()
COLUMNS = """A100 B100 Z100 cross100 ceiling min_ms E100 central anchors main majority wins
    v40 v100 loose late earlier joint advance cross second two_seconds padded A_listed A_flag
    A_inverse B_flag B_inverse recovered prior_ms clear passed ordered listed_order""".split()
AUDIT = """phase index recorded_gap_ms mean_alt worst_angle fits868 fits900 range868 depth868
   cost868 spare868 range900 depth900 cost900 spare900 close_wait_ms central_rail anchor_rails""".split()


def key(r):
    return r["phase"], int(r["index"])


def number(r, k):
    return int(r.get(k) or 0)


def csv_bytes(rows):
    f = io.StringIO()
    write = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    write.writeheader()
    write.writerows(rows)
    return f.getvalue().encode()


def summaries(root):
    """Release counts and computed angle boxes only. No click, track or recording IDs."""
    all_rows = table(root / "windows.csv")
    oldonly = [r for r in all_rows if r["retained"] == "0"]
    changes = table(root / "replacements.csv")
    assert len(all_rows) == 427 and len(changes) == len(oldonly) == 3
    for rows in (oldonly, changes):
        assert not any(
            number(r, "passed") or number(r, "main") > 0 or number(r, "central") > 0
            for r in rows
        )
    revised = [r for r in all_rows if r["retained"] == "1"] + changes

    def corroborated(r):
        return r["audio_votes"] == "2" and r["even"] == "1"

    for label, group in [("first", all_rows), ("revised", revised)]:
        strong = [r for r in group if corroborated(r)]
        print(
            label,
            len(group),
            "checked",
            sum(r["status"] == "scored" for r in group),
            "current echoes",
            sum(r["same"] == "checked" for r in group),
            "with both audio votes and regularity",
            len(strong),
            "eligible",
            sum(r["status"] == "scored" for r in strong),
            "retained",
            sum(number(r, "passed") for r in strong),
        )
    assert min(int(r["array_fit"]) for r in all_rows) == 96
    assert {r["species"] for r in all_rows} == {"sperm"}
    assert sum(int(r["n_B"]) for r in all_rows) == 3241
    by_day = defaultdict(list)
    for r in all_rows:
        by_day[r["day"]].append(r)
    daily = []
    for d, rows in sorted(by_day.items()):
        assert len({r["device"] for r in rows}) == 1
        days = dict(
            day=d,
            device=rows[0]["device"],
            files=len({r["file"] for r in rows}),
            marks=len({r["event"] for r in rows}),
            windows=len(rows),
            enough=sum(number(r, "enough") for r in rows),
        )
        for s in ("empty", "past", "sparse", "target", "scored"):
            days[s] = sum(r["status"] == s for r in rows)
        daily.append(
            dict(
                **days,
                flagged=sum(r["same"] == "flag" for r in rows),
                same_available=sum(r["same"] in ("wave", "checked") for r in rows),
                same_checked=sum(r["same"] == "checked" for r in rows),
                same_excluded=sum(number(r, "central") > 0 for r in rows),
                majority=sum(number(r, "majority") > 0 for r in rows),
                one=sum(number(r, "main") > 0 for r in rows),
                passed=sum(number(r, "passed") for r in rows),
                high_support=sum(corroborated(r) for r in rows),
                high_scored=sum(corroborated(r) and r["status"] == "scored" for r in rows),
                high_passed=sum(corroborated(r) and number(r, "passed") for r in rows),
            )
        )
    anchors = defaultdict(list)
    for a in table(root / "bounds.csv"):
        anchors[key(a)].append("/".join(a[k] for k in ("direct100", "image100", "gap_ms")))
    compressed = []
    examples = []
    for r in all_rows:
        if r["status"] == "scored" or r["same"] == "checked":
            row = {k: r[k] for k in FIELDS + COLUMNS}
            row["triplets"] = " ".join(anchors[key(r)])
            compressed.append(row)
        if number(r, "passed"):
            examples.append({k: r[k] for k in AUDIT})
    return {
        "dates.csv": csv_bytes(daily),
        "boxes.csv": csv_bytes(compressed),
        "positions.csv": csv_bytes(examples),
    }


def exhaustive():
    """Explicitly allow every subset of bad entries for short lists with ties."""
    count = 0
    for n in range(1, 8):
        for floors in product((0, 2, 3), repeat=n):
            for f in range(n):
                keep = n - f
                worst = min(max(s) for s in combinations(floors, keep))
                assert sorted(floors)[keep - 1] == worst
                for t in range(4):
                    assert (worst > t) == (sum(v > t for v in floors) > f)
                count += 1
    return count


def independent(r, triplet, H):
    """Another implementation with continuous angles and no downward time rounding."""
    a, b, z = (int(r[k]) / 100 for k in ("A100", "B100", "Z100"))
    alpha, beta, gap = triplet

    def slope(e):
        return tan(acos(M * cos(radians(e + 5))))

    lo = 2 * H / (slope(alpha / 100) + slope(beta / 100))
    moved = 0.0
    for _ in range(25):
        moved = 20 * ((gap + 52) / 1000 + moved / 1450) + 20
    R = lo - moved
    if R <= 0:
        return 0.0
    j = H / R
    eta = min(j, slope(b))
    loss = min(1, slope(a) / 2) * j
    az = sum(degrees(asin(sin(radians(5)) / cos(radians(y)))) for y in (a, b))
    k = -cos(radians(max(0, z - az)))

    def candidate(w):
        if k + w < 0:
            return 0.0
        g = M * M * (w + k)
        if g * (g + 2 * loss) > M * M * (1 + w * w + 2 * k * w):
            g = sqrt(loss**2 + M * M * (1 + w * w + 2 * k * w)) - loss
        return min(M * (2 + w * k) - loss - w, g + M * hypot(1, eta) - hypot(eta, w))

    return max(0.0, (max(candidate(i / 60) for i in range(61)) * R - 20) / 1.45)


def verify_case(r):
    H = 750 if r["device"].startswith("SAV") else 850
    stress = H - 32 if H == 850 else H - 10
    if r["same"] == "checked":
        ms = evaluate(dict(r, delay_ceiling_ms=r["ceiling"]), H)["margin_ms"]
        assert ms == int(r["central"])
    if r["status"] != "scored":
        assert not r["triplets"]
        return 0
    a, b, z = [int(r[k]) for k in ("A100", "B100", "Z100")]
    q = [tuple(map(int, t.split("/"))) for t in r["triplets"].split()]
    assert len(q) == int(r["anchors"]) >= 4
    assert len({t[2] for t in q}) == len(q)
    t = int(r["ceiling"])
    norms = defaultdict(list)
    for direct, image, gap in q:
        assert 0 <= direct < 9000 and 0 <= image < 9000 and gap > t + 1000 - 5
        args = a, b, z, direct, image, gap
        for mode, depth, options in (
            ("main", H, {}),
            ("earlier", H, dict(body=30)),
            ("loose", stress, dict(error=800)),
            ("v40", H, dict(V=40)),
            ("v100", H, dict(V=100)),
            ("late", H, dict(late=True)),
            ("joint", stress, dict(error=800, V=40, late=True)),
            ("advance", stress, dict(error=800, V=40, late=True, body=30)),
            ("second", H, dict(body=40)),
            ("two_seconds", H, dict(body=60)),
        ):
            norms[mode].append(bound(*args, depth, **options)[0])
        norms["cross"].append(bound(a, b, int(r["cross100"]), direct, image, gap, H)[0])
        x = independent(r, (direct, image, gap), H)
        floor = norms["main"][-1]
        assert -0.00001 <= x - floor < 2.0
        assert (x > t + 52) == (floor > t + 52)
    for name, values in norms.items():
        allowance = {
            "earlier": 302,
            "loose": 100,
            "joint": 100,
            "advance": 350,
            "second": 1052,
            "two_seconds": 2052,
        }.get(name, 52)
        assert min(values) - t - allowance == int(r[name]), (key(r), name)
    values = norms["main"]
    wins = sum(v > t + 52 for v in values)
    assert wins == int(r["wins"])
    assert sorted(values)[len(q) // 2] - t - 52 == int(r["majority"])
    if wins > (len(q) - 1) // 2:
        clear = (
            not any(number(r, k) for k in ("A_flag", "B_flag", "A_inverse", "B_inverse"))
            and r["wide_rank"] == "1"
            and r["recovered"] == "6"
            and not r["prior_ms"]
        )
        assert int(clear) == int(r["clear"])
        keep = clear and wins == len(q) and number(r, "padded") > 0
        assert int(keep) == int(r["passed"])
        ordered = keep and number(r, "min_ms") > 52
        assert int(ordered) == int(r["ordered"])
        assert int(ordered and number(r, "A_listed") > 0) == int(r["listed_order"])
    else:
        assert not number(r, "passed")
    return len(q)


def validate(path):
    days = table(path / "dates.csv")
    boxes = table(path / "boxes.csv")
    examples = table(path / "positions.csv")
    assert len(days) == len({r["day"] for r in days}) == 29
    assert len(boxes) == len(set(map(key, boxes)))
    assert set(r["day"] for r in boxes) <= {r["day"] for r in days}
    for d in days:
        day = [r for r in boxes if r["day"] == d["day"]]
        assert sum(int(d[k]) for k in ("empty", "past", "sparse", "target", "scored")) == int(
            d["windows"]
        )
        assert sum(r["status"] == "scored" for r in day) == int(d["scored"])
        assert sum(r["same"] == "checked" for r in day) == int(d["same_checked"])
        for k, field in (
            ("main", "one"),
            ("majority", "majority"),
            ("central", "same_excluded"),
            ("passed", "passed"),
        ):
            assert sum(number(r, k) > 0 for r in day) == int(d[field])
    totals = {k: sum(int(d[k]) for d in days) for k in days[0] if k not in ("day", "device")}
    print("Cohort", totals)
    assert (totals["windows"], totals["marks"], totals["files"]) == (427, 188, 89)
    n = sum(verify_case(r) for r in boxes)
    kept = [r for r in boxes if number(r, "passed")]
    assert len(examples) == len(kept) == 12 and set(map(key, examples)) == set(map(key, kept))
    print(
        "Earlier pairs",
        n,
        "/ exclusions after checks",
        len(kept),
        "on",
        len(set(r["day"] for r in kept)),
        "dates",
    )
    for flag in (
        "ordered",
        "listed_order",
        "central",
        "cross",
        "v40",
        "v100",
        "late",
        "loose",
        "earlier",
        "joint",
        "advance",
        "second",
        "two_seconds",
    ):
        print(flag, sum(number(r, flag) > 0 for r in kept))
    assert all(int(r["central_rail"]) == 0 and int(r["anchor_rails"]) == 0 for r in examples)
    lookup = {key(r): r for r in kept}
    for r in examples:
        base = lookup[key(r)]
        assert float(r["worst_angle"]) <= 5
        assert float(r["close_wait_ms"]) > 0
        for h in (868, 900):
            assert number(r, "fits" + str(h)) == number(base, "anchors")
            cost = float(r["cost" + str(h)])
            assert (
                abs(
                    cost - int(base["ceiling"]) - 52 - 20000 / 1450 - float(r["spare" + str(h)])
                )
                < 0.00101
            )
            assert cost - int(base["ceiling"]) - 52 - 20000 / 1450 >= int(base["main"]) - 0.001
    print("Feasible without moving mean A", sum(float(r["mean_alt"]) > 0 for r in examples))
    largest = max(days, key=lambda d: int(d["windows"]))
    print(
        "Drop",
        largest["day"],
        "remaining",
        len(kept) - int(largest["passed"]),
        "on",
        len({r["day"] for r in kept if r["day"] != largest["day"]}),
        "dates",
    )
    print(
        "Fits at both depths, and positive wait if detached",
        sum(all(number(r, k) > 0 for k in ["fits868", "fits900"]) for r in examples),
        sum(float(r["close_wait_ms"] or 0) > 0 for r in examples),
    )
    print("Explicit contamination tests", exhaustive())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions are required")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--compare", type=Path, help="Check the files from rebuild.py against these summaries"
    )
    args = cli.parse_args()
    if args.compare:
        for filename, data in summaries(external(args.compare)).items():
            if (HERE / filename).read_bytes() != data:
                raise ValueError("Reconstruction differs in " + filename)
        print("Three summaries matched byte for byte")
        score = args.compare / "forecast.csv"
        if score.exists():
            actual = table(score)
            expected = table(HERE / "forecast.csv")
            for x, y in zip(actual, expected, strict=True):
                assert x.keys() == y.keys()
                for k in y:
                    if k in ("gain", "pooled", "low", "high"):
                        assert abs(float(x[k]) - float(y[k])) < 1e-8
                    else:
                        assert x[k] == y[k]
            print("Forecast masks and gains matched")
    validate(HERE)
