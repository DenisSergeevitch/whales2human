"""T-3419. Rebuild two forecasts of B's elevation from individual detections."""

import csv
import gzip
import hashlib
import math
import random
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

import duckdb

HERE = Path(__file__).resolve().parent
PINS = HERE.parent / "silent-neighbour/inputs.csv"
RULES = ("level", "motion")


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Hash mismatch for {path.name}")


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt", newline="") as src:
        return list(csv.DictReader(src))


def observations(folder):
    verify(
        HERE / "decisions.csv",
        "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5",
    )
    verify(
        HERE / "inputs.csv",
        "1c1feb28ecbd1e9bd9b7ae4f7a58552e6aa9b1a60e440810db5d2971fd000749",
    )
    verify(PINS, "c7d375eb4d59611858afd6920db0e685adecb00f3d87971102763a359bd322d7")
    for item in read(HERE / "inputs.csv"):
        verify(HERE.parent / item["file"], item["sha256"])
    pins = {r["file"]: r["sha256"] for r in read(PINS)}
    issues = read(HERE / "decisions.csv")
    files = defaultdict(set)
    for r in issues:
        files[r["rec"]].add(r["file"])
    assert (
        len(issues) == 641 and len(files) == 13 and sum(map(len, files.values())) == 143
    )

    heights, first, gaps = defaultdict(dict), {}, {}
    for rec, names in files.items():
        path = folder / (rec + ".parquet")
        verify(path, pins[path.name])
        # Integer twentieths of a degree handle even counts exactly.
        sql = """
            SELECT recording, whale, floor(second::DOUBLE / 60)::INT,
                   (2 * median(round(height::DOUBLE * 10)::INT))::INT
            FROM read_parquet(?) WHERE recording = ANY(?) AND whale >= 0
            AND NOT echo AND second >= 0 AND isfinite(height)
            GROUP BY 1, 2, 3 HAVING count(*) >= 12
        """
        for f, w, t, h in duckdb.execute(sql, [str(path), sorted(names)]).fetchall():
            heights[rec, f][str(w), t] = h
        for table in ("minutes", "whales"):
            for row in read(HERE.parent / "whale-minutes" / table / (rec + ".csv.gz")):
                if row["recording"] not in names:
                    continue
                key = rec, row["recording"], row["whale"]
                if table == "whales":
                    first[key] = int(row["first"])
                elif row["interval"]:
                    gaps[*key, int(row["minute"])] = round(
                        1000 * float(row["interval"])
                    )
    return issues, heights, first, gaps


def clip(x):
    return min(1.0, max(-1.0, x))


def history(h, a, b, m):
    if any((w, t) not in h for w in (a, b) for t in (m - 1, m)):
        return None
    da, db = (2 * clip((h[w, m] - h[w, m - 1]) / 40) for w in (a, b))
    return da, db, clip((h[a, m] - h[b, m]) / 40), h[b, m] / 20


def forecast(r, heights, first, gaps):
    rec, f, m, b = r["rec"], r["file"], int(r["m"]), r["B"]
    a = r["minus"] or r["plus"]
    out = {k: r[k] for k in ("rec", "file", "m", "B", "block", "sperm", "distinct")}
    if r["minus"] and r["plus"]:
        return dict(out, status="two")
    out["A"] = a
    if max(first[rec, f, w] for w in (a, b)) + 150 > 60 * (m + 1):
        return dict(out, status="early")
    h = heights[rec, f]
    features = history(h, a, b, m)
    prefix = {k: x for k, x in h.items() if k[1] <= m}
    assert features == history(prefix, a, b, m)
    prefix[a, m + 1], prefix[b, m + 1] = -800, 800
    assert features == history(prefix, a, b, m)
    if features is None:
        return dict(out, status="weak")
    da, db, level, height = features
    ca, cb = (
        clip(math.log(gaps[rec, f, w, m - 1] / gaps[rec, f, w, m]) / math.log(1.10))
        for w in (a, b)
    )
    p = 0.4 * db + 0.2 * da
    out.update(dA=da, dB=db, L=level, hB=height, cA=ca, cB=cb, base=p)
    for name, direction in zip(RULES, (level, da / 2)):
        out[name] = p + 0.2 * ca * direction
    if (b, m + 2) not in h or (b, m + 3) not in h:
        return dict(out, status="missing")
    y = 2 * clip((h[b, m + 3] - h[b, m + 2]) / 40)
    return dict(out, status="scored", y=y)


def design(r):
    c = r["cB"]
    return (
        1,
        r["dB"] / 2,
        r["dA"] / 2,
        r["L"],
        c,
        c * r["L"],
        c * r["dA"] / 2,
        r["hB"] / 90,
    )


def fit(train):
    # Positive definite normal equations, penalty 10 except the intercept.
    cols = list(zip(*(design(r) for r in train)))
    y = [r["y"] for r in train]
    matrix = [[math.sumprod(x, z) for z in cols + [y]] for x in cols]
    for i, row in enumerate(matrix):
        row[i] += 10 if i else 0
        pivot = [v / row[i] for v in row]
        for j, other in enumerate(matrix):
            if i != j:
                matrix[j] = [v - other[i] * u for v, u in zip(other, pivot)]
        matrix[i] = pivot
    return [row[-1] for row in matrix]


def group(rows, field):
    grouped = defaultdict(list)
    for r in rows:
        key = r["file"][:8] if field == "day" else r[field]
        grouped[key].append(r)
    return dict(sorted(grouped.items()))


def blocks(rows, fn):
    return [
        mean(mean(fn(r) for r in day) for day in group(part, "day").values())
        for part in group(rows, "block").values()
    ]


def sizes(rows):
    return (
        len(rows),
        len(group(rows, "file")),
        len(group(rows, "day")),
        len(group(rows, "block")),
    )


def gain(r, rule, base="base", y=None):
    if y is None:
        y = r["y"]
    v = r[rule] - r["base"]
    return (r[base] - y) ** 2 - (r[base] + v - y) ** 2


def report(rows, rule):
    issued = [r for r in rows if "base" in r]
    scored = [r for r in issued if "y" in r]

    def average(fn):
        return mean(blocks(scored, fn))

    def loss(fn):
        return average(lambda r: (fn(r) - r["y"]) ** 2)

    def geometry(r):
        return 0.2 * (r["L"] if rule == "level" else r["dA"] / 2)

    print(rule)
    baseline = loss(lambda r: r["base"])
    cue = loss(lambda r: r[rule])
    swap = loss(lambda r: r["base"] + r["cB"] * geometry(r))
    controls = [
        loss(lambda r: 0),
        loss(lambda r: 0.4 * r["dB"]),
        swap,
        loss(lambda r: 2 * r["base"] - r[rule]),
        loss(lambda r: r["base"] + geometry(r)),
    ]
    print(
        "loss base cue zero own swapped reverse geometry",
        *(f"{v:.8f}" for v in [baseline, cue] + controls),
    )
    g = blocks(scored, lambda r: gain(r, rule))
    delta = mean(g)
    q = average(lambda r: (r[rule] - r["base"]) ** 2)
    a = max(0, min(1, (delta + q) / (2 * q))) if q else 0
    rng = random.Random(3419)
    draws = sorted(math.fsum(rng.choices(g, k=len(g))) / len(g) for _ in range(9999))
    omit = [(math.fsum(g) - v) / (len(g) - 1) for v in g]
    print(
        "gain lo hi delete_min delete_max Q best_scale best_gain",
        *(
            f"{v:.8f}"
            for v in (
                delta,
                draws[124],
                draws[9874],
                min(omit),
                max(omit),
                q,
                a,
                a * (delta + q - a * q),
            )
        ),
    )
    ridge = average(lambda r: gain(r, rule, "ridge"))
    print(
        "ridge_base ridge_cue gain",
        *(
            f"{v:.8f}"
            for v in (
                loss(lambda r: r["ridge"]),
                loss(lambda r: r["ridge"]) - ridge,
                ridge,
            )
        ),
    )
    bounds = []
    for extreme in (min, max):
        bounds.append(
            mean(
                blocks(
                    issued,
                    lambda r, extreme=extreme: (
                        gain(r, rule)
                        if "y" in r
                        else extreme(gain(r, rule, y=y) for y in (-2, 2))
                    ),
                )
            )
        )
    print("all issued bounds", *(f"{v:.8f}" for v in bounds))

    subsets = {
        "opposite": lambda r: (r["motion"] - r["base"]) * (r["level"] - r["base"]) < 0,
        "distinct": lambda r: r["distinct"] == "1",
        "sperm": lambda r: r["sperm"] == "1",
        "ADEON": lambda r: not (r["rec"].isdigit() or r["rec"].startswith("AE2")),
        "AEON": lambda r: r["rec"].isdigit() or r["rec"].startswith("AE2"),
        "against_prior": lambda r: (r[rule] - r["base"]) * r["dB"] < 0,
    }
    gains = {}
    print("subset n files dates blocks gain")
    for key, keep in subsets.items():
        sub = [r for r in scored if keep(r)]
        gains[key] = mean(blocks(sub, lambda r: gain(r, rule))) if sub else math.nan
        print(key, *sizes(sub), f"{gains[key]:+.8f}")
    for s, label in ((1, "win"), (-1, "loss")):
        examples = [r for r in scored if gain(r, rule) * s > 0]
        if examples:
            example = examples[0]
            print(
                label,
                len(examples),
                "first",
                *(example[k] for k in ("rec", "file", "m", "B")),
            )
    counts = [sum((r[rule] - r["base"]) * s > 0 for r in scored) for s in (-1, 1)]
    print("negative positive votes", *counts)
    verdict = "inconclusive"
    if len(scored) >= 60 and len(g) >= 10 and min(counts) >= 10:
        if delta <= 0 or cue >= swap:
            verdict = "retire"
        elif (
            delta >= q / 2
            and draws[124] > 0
            and min(omit) > 0
            and ridge > 0
            and all(gains[k] > 0 for k in ("AEON", "ADEON", "against_prior"))
            and sum(map(subsets["against_prior"], scored)) >= 10
            and cue < min(controls)
        ):
            verdict = "candidate"
    print("verdict", verdict)


def main(folder, output=None):
    issues, heights, first, gaps = observations(Path(folder))
    rows = [forecast(r, heights, first, gaps) for r in issues]
    scored = [r for r in rows if "y" in r]
    for block, test in group(scored, "block").items():
        coef = fit([r for r in scored if r["block"] != block])
        for r in test:
            r["ridge"] = max(-1.8, min(1.8, math.sumprod(coef, design(r))))
    if output:
        fields = "rec file m B A block sperm distinct status dA dB L hB cA cB base level motion ridge y"
        with open(output, "x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields.split(), lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow(
                    {
                        k: f"{v:.12f}".rstrip("0").rstrip(".")
                        if isinstance(v, float)
                        else v
                        for k, v in r.items()
                    }
                )
    print("set n files dates blocks")
    print("all", *sizes(rows))
    for status, sub in group(rows, "status").items():
        print(status, *sizes(sub))
    print("issued", *sizes([r for r in rows if "base" in r]))
    print("ties", sum(r["y"] == 0 for r in scored))
    for rule in RULES:
        report(rows, rule)
    print("block n dates base level_gain motion_gain")
    for block, sub in group(scored, "block").items():
        print(
            block,
            len(sub),
            len(group(sub, "day")),
            f"{mean(blocks(sub, lambda r: (r['base'] - r['y']) ** 2)):.8f}",
            *(
                f"{mean(blocks(sub, lambda r, name=rule: gain(r, name))):+.8f}"
                for rule in RULES
            ),
        )


if __name__ == "__main__":
    main(*sys.argv[1:])
