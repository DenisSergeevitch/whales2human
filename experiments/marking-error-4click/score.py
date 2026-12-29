#!/usr/bin/env python3
"""How much click-marking error makes a fixed-percentage error score as fixed milliseconds? See plan.md and plan-note.md."""

import csv
import datetime
import hashlib
import json
import math
import random
import re
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

SHA = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
PUBLISHED = {
    "MED": (0.34815, 77, 169, 2820),
    "MED_NO_DATE": (0.27097, 76, 165, 2780),
    "PAC": (0.22734, 104, 172, 2576),
    "PAC_NO_COARSE": (0.25595, 95, None, 2347),
}
BAD = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}
DRAWS = 1000
# Smallest gap allowed in a surrogate, in ms. The second was added after scoring: any gap above 0.
FLOORS = {"": 15, "_ANY_GAP": 0}


def number(text):
    try:
        value = float(text)
    except (TypeError, ValueError):
        return math.nan
    return value if math.isfinite(value) else math.nan


def rows(path, source):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA[source]:
        raise SystemExit(f"{source}: SHA-256 mismatch")
    for r in csv.DictReader(data.decode("utf-8-sig").splitlines()):
        try:
            if source == "S782M":
                if (r["codacontam"] or "").strip().lower() != "clean":
                    continue
                date = datetime.date(*(int(float(r[k])) for k in ("year", "month", "day"))).isoformat()
                place, kind = r["loc"].strip().upper(), r["codatype"].strip()
            else:
                date = r["date"].strip()
                if not re.fullmatch(r"\d{4}-\d\d-\d\d", date):
                    continue
                datetime.date.fromisoformat(date)
                place, kind = r["clan_name"].strip(), r["coda_type"].strip()
        except ValueError:
            continue
        ici = [number(v) for k, v in r.items() if k.startswith("ICI")]
        yield date, place, kind, number(r["nclicks"]), ici


def coarse(date, ici):
    ms = [1000 * v for v in ici if v > 0]
    return "1992-06-01" <= date <= "1993-04-30" and ms and all(abs(v - 5 * round(v / 5)) < 0.051 for v in ms)


def load(table, paths):
    source = "S782M" if table.startswith("MED") else "S02"
    seen, groups = {}, {}
    for date, place, kind, clicks, ici in rows(paths[source], source):
        if table == "MED_NO_DATE" and date == "2006-08-09" or table == "PAC_NO_COARSE" and coarse(date, ici):
            continue
        gaps = ici[:3]
        if place.upper() in BAD or kind.upper() in BAD or clicks != 4 or not all(v >= 0.015 for v in gaps):
            continue
        kept = seen.setdefault((date, place), [])
        if any(max(abs(a - b) for a, b in zip(gaps, old)) <= 0.002 for old in kept):
            continue
        kept.append(gaps)
        groups.setdefault((date, place, kind), []).append([1000 * v for v in gaps])
    return [(key[0], calls) for key, calls in sorted(groups.items()) if len(calls) >= 5]


def evaluate(groups):
    """Return the score and the pooled scatter (mean z)."""
    dates = {}
    for date, calls in groups:
        s1, s2, s3 = (sum(column) for column in zip(*calls))
        whole = s1 + s2 + s3
        t = dates.setdefault(date, [0, 0.0, 0.0, 0.0])
        for a, b, c in calls:
            duration = a + b + c
            scale = duration / (whole - duration)
            for gap, total in ((a, s1), (b, s2), (c, s3)):
                p = scale * (total - gap)
                z = 1.5 * (gap - p) ** 2
                t[0] += 1
                t[1] += z
                t[2] += z / (p * p)
                t[3] += math.log(p)
    n, z, q, _ = (sum(column) for column in zip(*dates.values()))
    gain = 0.0
    for dn, dz, dq, dlog in dates.values():
        ms, pct = (z - dz) / (n - dn), (q - dq) / (n - dn)
        gain += 0.5 * (dn * math.log(pct / ms) + 2 * dlog + dq / pct - dz / ms)
    return gain / n, z / n


def targets(groups):
    """For each group, each call's intended gaps."""
    out = []
    for date, calls in groups:
        sums = [sum(column) for column in zip(*calls)]
        shares = [s / sum(sums) for s in sums]
        out.append((date, shares, [[sum(call) * f for f in shares] for call in calls]))
    return out


def coefficients(plans):
    """A (marks), B (percent) and C (fixed ms) of the plan."""
    total, n = [0.0, 0.0, 0.0], 0
    for _, f, calls in plans:
        durations = [sum(call) for call in calls]
        squares = sum(v * v for v in f)
        for k in range(3):
            mark = 2 + 2 * f[k] ** 2 if k == 1 else (1 - f[k]) ** 2 + 1 + f[k] ** 2
            own = (
                [mark] * len(calls),
                [(t * f[k]) ** 2 * (1 - 2 * f[k] + squares) for t in durations],
                [1 - 2 * f[k] + 3 * f[k] ** 2] * len(calls),
            )
            for which, v in enumerate(own):
                for vi, t in zip(v, durations):
                    total[which] += 1.5 * (vi + t * t * (sum(v) - vi) / (sum(durations) - t) ** 2)
            n += len(calls)
    return [t / n for t in total]


def surrogate(plans, rng, floor, mark, percent, fixed):
    out, redrawn = [], 0
    for date, _, calls in plans:
        fake = []
        for mu in calls:
            first = True
            while True:
                d = [rng.gauss(0, 1) * mark for _ in range(4)]
                g = [m + rng.gauss(0, 1) * (percent * m + fixed) + d[k + 1] - d[k] for k, m in enumerate(mu)]
                if all(v > 0 and v >= min(floor, m) for v, m in zip(g, mu)):
                    break
                redrawn += first
                first = False
            fake.append(g)
        out.append((date, fake))
    return out, redrawn


def band(values):
    values = sorted(values)
    return [values[int(0.025 * len(values))], values[int(0.975 * len(values))]]


def run_level(job):
    table, suffix, plans, name, mark, percent, fixed = job
    scores, scatter, redrawn = [], [], 0
    for b in range(DRAWS):
        fake, r = surrogate(plans, random.Random(f"20261226|{table}|{name}|{b}"), FLOORS[suffix], mark, percent, fixed)
        s, z = evaluate(fake)
        scores.append(s)
        scatter.append(math.sqrt(z))
        redrawn += r
    half = DRAWS // 2
    return {
        "level": name,
        "mark_ms": mark,
        "percent": 100 * percent,
        "fixed_ms": fixed,
        "median": statistics.median(scores),
        "range95": band(scores),
        "halves": [band(scores[:half]), band(scores[half:])],
        "scatter_ms": statistics.median(scatter),
        "redrawn_per_draw": redrawn / DRAWS,
    }


def rounded(value):
    return json.loads(json.dumps(value), parse_float=lambda v: round(float(v), 5))


def main():
    paths = {"S782M": Path(sys.argv[1]), "S02": Path(sys.argv[2])}
    out, jobs = {}, []
    for table, (published, *counts) in PUBLISHED.items():
        groups = load(table, paths)
        real, z = evaluate(groups)
        found = [len({d for d, _ in groups}), len(groups), sum(len(c) for _, c in groups)]
        if round(real, 5) != published or any(want not in (None, have) for want, have in zip(counts, found)):
            raise SystemExit(f"GATE FAILED {table}: {real:.5f} {found}")
        plans = targets(groups)
        a, b, c = coefficients(plans)
        limit = math.sqrt(z / a)
        for suffix in FLOORS:
            out[table + suffix] = {"dates_groups_calls": found, "score": real, "scatter_ms": math.sqrt(z), "limit_ms": limit, "levels": []}
            for m in sorted([0, 2.8, 7.4, *range(1, int(limit) + 1)]):
                jobs.append((table, suffix, plans, f"{m:g}", m, math.sqrt((z - m * m * a) / b), 0.0))
            jobs.append((table, suffix, plans, "limit", limit, 0.0, 0.0))
            jobs.append((table, suffix, plans, "true_ms", 0, 0.0, math.sqrt(z / c)))
    with Pool() as pool:
        for job, result in zip(jobs, pool.imap(run_level, jobs)):
            t = out[job[0] + job[1]]
            result["mark_share"] = (result["mark_ms"] / t["limit_ms"]) ** 2
            result["scatter_ok"] = abs(result["scatter_ms"] / t["scatter_ms"] - 1) <= 0.03
            t["levels"].append(result)

    for table, t in out.items():
        *levels, true_ms = t["levels"]
        t["controls_pass"] = levels[0]["range95"][1] < 0 < true_ms["range95"][0]

        def smallest(ranges):
            return next((r["level"] for r, (low, high) in zip(levels, ranges) if r["scatter_ok"] and low <= t["score"] <= high), None)

        halves = [r.pop("halves") for r in t["levels"]]
        t["answer"] = smallest([r["range95"] for r in levels])
        t["answer_halves"] = [smallest([pair[h] for pair in halves]) for h in (0, 1)]
        print(f"{table}: real {t['score']:+.5f}, scatter {t['scatter_ms']:.2f} ms, limit {t['limit_ms']:.2f} ms per click")
        for r in t["levels"]:
            print(
                f"  {r['level']:>7}  c {r['percent']:5.2f}%  share {r['mark_share']:.2f}  score {r['median']:+.3f} "
                f"({r['range95'][0]:+.3f} to {r['range95'][1]:+.3f})  scatter {r['scatter_ms']:.2f}"
                f"{'' if r['scatter_ok'] else ' MISSED'}  redrawn {r['redrawn_per_draw']:.1f}"
            )
        print(f"  controls {'pass' if t['controls_pass'] else 'FAIL'}; smallest level {t['answer']}; halves {t['answer_halves']}")
    Path(__file__).with_name("results.json").write_text(json.dumps(rounded(out), indent=1) + "\n")


if __name__ == "__main__":
    main()
