"""Recount T-3419 from the public rows. With DIR also reassign detections to minutes in Python."""

import csv
import gzip
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as src:
        return list(csv.DictReader(src))


def verify(path, expected):
    with path.open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == expected, path.name


def slots(r):
    m = int(r["m"])
    return [
        (r["file"], r[w], m + t)
        for w, t in (("A", -1), ("A", 0), ("B", -1), ("B", 0), ("B", 2), ("B", 3))
    ]


def features(h):
    x, a, z, b, u, v = h

    def step(y, prev):
        return max(-2, min(2, round(y - prev, 2)))

    return {
        "dA": step(a, x),
        "dB": step(b, z),
        "L": step(a, b) / 2,
        "hB": b,
        "y": step(v, u) if v is not None and u is not None else None,
    }


def check_clicks(folder, rec, local, first, gaps, pin):
    import duckdb

    path = folder / (rec + ".parquet")
    verify(path, pin)
    bins = defaultdict(list)
    files = sorted({r["file"] for r in local})
    sql = "SELECT recording,whale,second,height,echo FROM read_parquet(?) WHERE recording=ANY(?)"
    for f, w, t, h, echo in duckdb.execute(sql, [str(path), files]).fetchall():
        if (
            w is not None
            and w >= 0
            and not echo
            and t >= 0
            and h is not None
            and math.isfinite(h)
        ):
            bins[f, str(w), int(t) // 60].append(round(10 * h))
    heights = {k: median(xs) / 10 for k, xs in bins.items() if len(xs) >= 12}
    for r in local:
        if not r["A"]:
            assert r["status"] == "two"
            continue
        t = 60 * (1 + int(r["m"]))
        # Enumerate completed 60 s slots rather than adding the minimum delay.
        if any(
            len(range(first[r["file"], w], t - 29, 30)) < 5 for w in (r["A"], r["B"])
        ):
            assert r["status"] == "early"
            continue
        keys = slots(r)
        h = [heights.get(k) for k in keys]
        if None in h[:4]:
            assert r["status"] == "weak"
            continue
        expected = features(h)
        assert r["status"] == ("missing" if expected["y"] is None else "scored")
        for i, k in ((0, "cA"), (2, "cB")):
            ratio = gaps[keys[i]] / gaps[keys[i + 1]]
            expected[k] = min(1, max(-1, math.log(ratio, 1.10)))
        for k, x in expected.items():
            if x is None:
                assert not r[k]
            else:
                assert abs(float(r[k]) - x) < 1e-10, (rec, keys, k)

    return heights


def reversed_vote(r, heights, gaps, angles):
    keys = slots(r)
    a0, a1 = [(r["file"], r["A"], t) for f, w, t in keys[-2:]]
    if any(
        k not in heights or k not in angles or gaps.get(k, 0) <= 0
        for k in keys + [a0, a1]
    ):
        return None
    d0, d1 = [
        (angles[x] - angles[z] + 1800) % 3600 - 1800
        for x, z in zip((a0, a1), keys[-2:])
    ]
    if d0 * d1 <= 0 or min(abs(d0), abs(d1)) < 150 or max(abs(d0), abs(d1)) > 1650:
        return None
    gap = round(heights[a0] - heights[keys[-2]], 2)
    tempo = math.log(gaps[a1] / gaps[a0], 1.10)
    return 0.2 * max(-1, min(1, tempo)) * max(-1, min(1, gap / 2))


def load(folder):
    verify(
        HERE / "elevation.csv",
        "6ffb5739dcea11fbbb8202ff8a45bccfe70de94d0679437622cfe3640bd92460",
    )
    verify(
        HERE / "decisions.csv",
        "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5",
    )
    verify(
        HERE / "inputs.csv",
        "1c1feb28ecbd1e9bd9b7ae4f7a58552e6aa9b1a60e440810db5d2971fd000749",
    )
    pins = HERE.parent / "silent-neighbour/inputs.csv"
    verify(pins, "c7d375eb4d59611858afd6920db0e685adecb00f3d87971102763a359bd322d7")
    hashes = {x["file"]: x["sha256"] for x in read(pins) + read(HERE / "inputs.csv")}
    data = read(HERE / "elevation.csv")
    by_rec = defaultdict(list)
    for r, old in zip(data, read(HERE / "decisions.csv"), strict=True):
        assert all(
            r[k] == old[k]
            for k in ("rec", "file", "m", "B", "block", "distinct", "sperm")
        )
        assert r["A"] == (
            "" if old["minus"] and old["plus"] else old["minus"] + old["plus"]
        )
        by_rec[r["rec"]].append(r)
    common = []
    for rec, local in by_rec.items():
        tables = {}
        for name in ("minutes", "whales"):
            k = f"whale-minutes/{name}/{rec}.csv.gz"
            verify(HERE.parent / k, hashes[k])
            tables[name] = read(HERE.parent / k)
        first = {
            (x["recording"], x["whale"]): int(x["first"]) for x in tables["whales"]
        }
        gaps, whole, angles = {}, {}, {}
        for x in tables["minutes"]:
            key = x["recording"], x["whale"], int(x["minute"])
            if int(x["clicks"]) >= 12 and x["bearing"]:
                angles[key] = round(10 * float(x["bearing"]))
            if x["interval"]:
                gaps[key] = round(1000 * float(x["interval"]))
            if int(x["clicks"]) >= 12 and x["height"]:
                whole[key] = int(x["height"])
        if folder:
            heights = check_clicks(
                folder, rec, local, first, gaps, hashes[rec + ".parquet"]
            )
        for r in local:
            if r["base"]:
                for k in ["dA", "dB", "L", "hB", "cA", "cB", "base", "level", "motion"]:
                    r[k] = float(r[k])
                assert abs(r["base"] - (2 * r["dB"] + r["dA"]) / 5) < 1e-10
                for rule in ("level", "motion"):
                    assert abs(r[rule] - r["base"] - vote(r, rule)) < 1e-10
            if r["status"] == "scored":
                r["y"] = float(r["y"])
                if folder:
                    r["back"] = reversed_vote(r, heights, gaps, angles)
                h = [whole.get(k) for k in slots(r)]
                if None not in h:
                    other = dict(r, **features(h))
                    other["base"] = (2 * other["dB"] + other["dA"]) / 5
                    common.append((r, other))
    print("statuses", sorted(Counter(r["status"] for r in data).items()))
    return [r for r in data if r["status"] == "scored"], common


def vote(r, rule, pace=None):
    return (r["cA"] if pace is None else pace) * (
        r["L"] / 5 if rule == "level" else r["dA"] / 10
    )


def weighted(rows, fn):
    by_day = Counter(x["file"][:8] for x in rows)
    by_block = {(x["block"], x["file"][:8]) for x in rows}
    nd = Counter(b for b, d in by_block)
    return math.fsum(
        fn(r) / by_day[r["file"][:8]] / nd[r["block"]] for r in rows
    ) / len(nd)


def interval(name, rows, measure):
    groups = defaultdict(list)
    for r in rows:
        groups[r["block"]].append(r)
    if not groups:
        print(name, "no support")
        return
    g = [weighted(groups[b], measure) for b in sorted(groups)]
    rng = random.Random(3419)
    samples = sorted(math.fsum(rng.choices(g, k=len(g))) / len(g) for _ in range(9999))
    print(
        name,
        len(rows),
        len(g),
        *(f"{x:+.8f}" for x in (math.fsum(g) / len(g), samples[124], samples[9874])),
    )


def report(rows, common, rule):
    def gain(x, scale=0, pace=None):
        v = vote(x, rule, pace)
        return v * (2 * (x["y"] - scale * x["base"]) - v)

    print(rule, "n gain_over_zero gain_over_original")
    for name, group in [
        ("all", rows),
        ("faster", [r for r in rows if r["cA"] > 0]),
        ("slower", [r for r in rows if r["cA"] < 0]),
        ("common_clicks", [p[0] for p in common]),
        ("common_minutes", [p[1] for p in common]),
    ]:
        print(
            name,
            len(group),
            f"{weighted(group, gain):+.8f}",
            f"{weighted(group, lambda r: gain(r, 1)):+.8f}",
        )
    g = [
        weighted([r for r in rows if r["block"] != b], gain)
        for b in sorted({r["block"] for r in rows})
    ]
    print(
        "zero delete_min delete_max swap_gain",
        f"{min(g):+.8f}",
        f"{max(g):+.8f}",
        f"{weighted(rows, lambda r: gain(r, pace=r['cB'])):+.8f}",
    )

    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in ("rec", "file", "B", "A"))].append(r)
    rotated = []
    for group in groups.values():
        n = len(group)
        if n < 2:
            continue
        group.sort(key=lambda r: int(r["m"]))
        for i, r in enumerate(group):
            alt = [gain(r, pace=group[(i + j) % n]["cA"]) for j in range(1, n)]
            rotated.append(
                dict(
                    r,
                    alt=math.fsum(alt) / (n - 1),
                    varied=len({x["cA"] for x in group}) > 1,
                )
            )
    print("timing n blocks actual_gain shifted_gain difference")
    for key, sub in (("all", rotated), ("varied", [r for r in rotated if r["varied"]])):
        a = weighted(sub, gain)
        b = weighted(sub, lambda r: r["alt"])
        print(
            key,
            len(sub),
            len({x["block"] for x in sub}),
            f"{a:+.8f}",
            f"{b:+.8f}",
            f"{a - b:+.8f}",
        )

    if rule != "level":
        return
    print("level contrast n blocks gain lo hi")

    def swap(r):
        return gain(r) - gain(r, pace=r["cB"])

    distinct = [r for r in rows if r["distinct"] == "1"]
    interval("zero", rows, gain)
    interval("swap", rows, swap)
    interval("level_alone", rows, lambda r: gain(r) - gain(r, pace=1))
    interval("distinct_zero", distinct, gain)
    interval("distinct_swap", distinct, swap)
    interval(
        "varied_timing",
        [r for r in rotated if r["varied"]],
        lambda r: gain(r) - r["alt"],
    )
    if "back" in rows[0]:
        timed = [r for r in rows if r["back"] is not None]

        def reverse(r):
            return r["back"] * (-2 * r["dB"] - r["back"])

        interval("forward", timed, gain)
        interval("backward", timed, reverse)
        interval("difference", timed, lambda r: gain(r) - reverse(r))
        for r in timed:
            if gain(r) < 0 < reverse(r):
                print(
                    "reverse wins",
                    r["rec"],
                    r["file"],
                    r["m"],
                    r["B"],
                    *(
                        f"{v:+.6f}"
                        for v in (vote(r, "level"), r["y"], r["back"], -r["dB"])
                    ),
                )
                break


if __name__ == "__main__":
    rows, common = load(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    a = max(
        0,
        min(
            1,
            weighted(rows, lambda r: r["y"] * r["base"])
            / weighted(rows, lambda r: r["base"] ** 2),
        ),
    )
    print("baseline scale loss")
    for scale in (0, 1, a):
        print(
            f"{scale:.8f}",
            f"{weighted(rows, lambda r, s=scale: (r['y'] - s * r['base']) ** 2):.8f}",
        )
    for rule in ("level", "motion"):
        report(rows, common, rule)
