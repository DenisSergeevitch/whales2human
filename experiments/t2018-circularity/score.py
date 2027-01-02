"""Score T-2018's own test on S02 with real and fake labels. Rules: plan.md."""
import csv
from collections import defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
import importlib.util
import json
from math import dist, isfinite, log
from multiprocessing import Pool
from pathlib import Path
from random import Random
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t2018", HERE.parent / "coda_profile_transfer.py")
t2018 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t2018)

SEEDS = {"B": 61000, "C": 62000, "D": 63000, "F": 64000, "G": 61000, "H": 61000}  # G and H added after scoring
RUNS = 20
GATE = {"codas": 22068, "scored_cells": 3304, "dates": 195, "years": 21, "clans": 7,
        "mae": [0.109747, 0.205440, 0.198527], "ci": [[0.086382, 0.108274], [0.065354, 0.115317]], "wins": [2434, 2235]}


def collapse(rows):
    first = {}
    for row in rows:
        first.setdefault(row[:4], row)
    return list(first.values())


def load(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != t2018.SHA:
        raise SystemExit("Unexpected S02 digest")
    rows = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        clan, loc, label = (r[k].strip() for k in ("clan_name", "loc", "coda_type"))
        try:
            day, n = date.fromisoformat(r["date"]), int(r["nclicks"])
            if day.year != int(r["year"]) or clan not in t2018.CLANS or {loc, label} & t2018.MISSING or not 3 <= n <= 10:
                continue
            text = [r[f"ICI{i}"] for i in range(1, n)]
            gaps = tuple(map(float, text))
        except ValueError:
            continue
        if all(isfinite(g) and g > 0 for g in gaps):
            exact = [Fraction(t) for t in text]
            rows.append(((day.isoformat(), loc, clan), label, n, gaps, int(10000 * exact[0] / sum(exact)) % 2))
    return collapse(rows)


def relabel(rows, arm, seed):
    if arm == "A":
        return rows
    if arm == "E":
        return [(c, str(p), n, g, p) for c, _, n, g, p in rows]
    rng, out = Random(seed), list(rows)
    for n in range(3, 11):
        where = [i for i, r in enumerate(rows) if r[2] == n]
        labels = [rows[i][1] for i in where]
        gaps = [rows[i][3] for i in where]
        if arm == "F":
            rng.shuffle(labels)
        else:
            if arm == "C":
                gaps = [list(g) for g in gaps]
                for g in gaps:
                    rng.shuffle(g)
            if arm == "D":
                columns = [list(c) for c in zip(*gaps)]
                for c in columns:
                    rng.shuffle(c)
                gaps = zip(*columns)
            gaps = [tuple(g) for g in gaps]
            shapes = [g if arm == "G" else [log(v) for v in g] if arm == "H" else [v / sum(g) for v in g] for g in gaps]
            centres = [shapes[i] for i in rng.sample(range(len(where)), len(set(labels)))]
            labels = [str(min(range(len(centres)), key=lambda k: round(dist(s, centres[k]) ** 2, 12))) for s in shapes]
        for i, label, g in zip(where, labels, gaps):
            out[i] = (rows[i][0], label, n, g, rows[i][4])
    return out


def run(job):
    rows, arm, seed = job
    rows = collapse(relabel(rows, arm, seed))
    slopes = defaultdict(list)
    for context, label, n, gaps, _ in rows:
        slopes[(*context, label, n)].append(t2018.slope(gaps))
    s = t2018.score({k: median(v) for k, v in slopes.items()}, slopes)
    mae = s["loss_mae_equal_date"]
    exact, count, zero = mae["exact_form"], mae["count_only_median_form_cells_per_context"], mae["zero"]
    ci, omit = s["gain_ci95_year_resampling_equal_date_weight"], s["omission"]
    conditions = {
        "support": s["meets_floor"],
        "5% vs count": count - exact >= 0.05 * count,
        "5% vs zero": zero - exact >= 0.05 * zero,
        "interval vs count": ci["count_only_minus_exact"][0] > 0,
        "interval vs zero": ci["zero_minus_exact"][0] > 0,
        "omissions": all(v > 0 for o in omit.values() for k, v in o.items() if k != "n"),
    }
    return {
        "arm": arm, "seed": seed, "codas": len(rows), "cells": len(slopes), "scored_cells": s["eligible_cells"],
        "dates": s["dates"], "years": s["years"], "clans": s["target_clans"],
        "mae": [round(v, 6) for v in (exact, count, zero)],
        "reduction_pct": [round(100 * (b - exact) / b, 2) for b in (count, zero)],
        "ci": [[round(v, 6) for v in ci[k]] for k in ("count_only_minus_exact", "zero_minus_exact")],
        "wins": [s["paired_cell_wins"][k]["exact_wins"] for k in ("count_only", "zero")],
        "pass": all(conditions.values()), "first_failed": next((k for k, ok in conditions.items() if not ok), None),
    }


def main():
    rows = load(sys.argv[1])
    real = run((rows, "A", None))
    if any(real[k] != v for k, v in GATE.items()):
        raise SystemExit(f"Gate failed: {real}")
    print("Gate: T-2018's published numbers reproduced", flush=True)
    jobs = [(rows, "E", None)] + [(rows, arm, base + t) for arm, base in SEEDS.items() for t in range(RUNS)]
    with Pool() as pool:
        runs = sorted([real] + pool.map(run, jobs, chunksize=1), key=lambda x: (x["arm"], x["seed"] or 0))
    (HERE / "results.json").write_text("[\n" + ",\n".join(json.dumps(x) for x in runs) + "\n]\n", encoding="utf-8")
    for arm in "ABCDEFGH":
        xs = [x for x in runs if x["arm"] == arm]
        spread = lambda values: f"{mean(values):.2f} ({min(values):.2f} to {max(values):.2f})"
        print(f"{arm} pass {sum(x['pass'] for x in xs)}/{len(xs)}",
              "MAE " + " / ".join(f"{mean(x['mae'][i] for x in xs):.6f}" for i in range(3)),
              "% below count " + spread([x["reduction_pct"][0] for x in xs]),
              "% below zero " + spread([x["reduction_pct"][1] for x in xs]),
              "scored " + spread([x["scored_cells"] for x in xs]) + " of " + spread([x["cells"] for x in xs]),
              f"first failed {sorted({x['first_failed'] for x in xs if not x['pass']})}", sep=" | ")


if __name__ == "__main__":
    main()
