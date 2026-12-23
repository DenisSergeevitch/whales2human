#!/usr/bin/env python3
"""Audit ADEON automated presence agreement on already used date groups."""

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import pathlib
import random
import sys


EXPECTED = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATES_SHA256 = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
MIN_CLASS = 10
MIN_DATES = 5
BOOTSTRAPS = 10_000
SEED = 20261223


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_dates(path):
    if sha256(path) != DATES_SHA256:
        raise ValueError("dates.csv SHA-256 mismatch")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    dev = {(x["site"], dt.date.fromisoformat(x["date"])) for x in rows if x["part"] == "dev"}
    held = {dt.date.fromisoformat(x["date"]) for x in rows if x["part"] == "held"}
    near_held = {key for key in dev if any(abs((key[1] - h).days) <= 2 for h in held)}
    return dev - near_held, dev, near_held


def binary(value, label, row_id):
    value = value.strip()
    if value == "":
        return None
    if value not in ("0", "1"):
        raise ValueError(f"{label} is not binary at {row_id}")
    return int(value)


def load_rows(input_dir, dates_path):
    selected, dev, near_held = read_dates(dates_path)
    rows = []
    source_count = collections.Counter()
    missing = collections.Counter()
    for filename, expected_hash in EXPECTED.items():
        path = input_dir / filename
        if sha256(path) != expected_hash:
            raise ValueError(f"SHA-256 mismatch: {filename}")
        deployment = filename.split("_", 1)[0]
        site = filename.rsplit("_", 1)[1].split(".", 1)[0]
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            fields = set(reader.fieldnames or [])
            automated = next((x for x in fields if x.startswith("AutomatedSpermWhale")), None)
            if "Time(UTC)" not in fields or "Time(local centered on noon)" not in fields or "ValidatedSpermWhale" not in fields or automated is None:
                raise ValueError(f"required fields missing: {filename}")
            for line, raw in enumerate(reader, 2):
                when = dt.datetime.strptime(raw["Time(UTC)"].strip(), "%Y-%m-%d %H:%M")
                site_date = (site, when.date())
                if site_date not in dev:
                    continue
                if site_date in near_held:
                    continue
                if site_date not in selected:
                    continue
                local = dt.datetime.strptime(raw["Time(local centered on noon)"].strip(), "%Y-%m-%d %H:%M")
                key = (site, when.replace(minute=0, second=0, microsecond=0))
                row_id = f"{filename}:{line}"
                validation = binary(raw["ValidatedSpermWhale"], "ValidatedSpermWhale", row_id)
                auto = binary(raw[automated], automated, row_id)
                if validation is None or auto is None:
                    missing["blank_paired_label_rows"] += 1
                rec = {
                    "site": site,
                    "deployment": deployment,
                    "date": when.date(),
                    "hour": key[1],
                    "quarter": (when.month - 1) // 3 + 1,
                    "part": "day" if 6 <= local.hour < 18 else "night",
                    "validated": validation,
                    "automated": auto,
                }
                rows.append(rec)
                source_count[(deployment, site)] += 1
    by_key = collections.defaultdict(list)
    for row in rows:
        by_key[(row["site"], row["hour"])].append(row)
    collisions = {key for key, values in by_key.items() if len(values) > 1}
    retained = [row for row in rows if (row["site"], row["hour"]) not in collisions]
    if len(rows) != 1704 or len(collisions) != 192 or len(retained) != 1320:
        raise ValueError("metadata selection or duplicate-key count changed; do not score")
    if len({(x["site"], x["date"]) for x in retained}) != 55:
        raise ValueError("retained site-date count changed; do not score")
    return retained, {
        "dev_site_dates": len(dev),
        "dev_dates_excluded_near_held": len(near_held),
        "selected_source_rows": len(rows),
        "selected_rows_by_deployment_site": {
            f"{deployment}_{site}": n for (deployment, site), n in sorted(source_count.items())
        },
        "duplicate_site_hour_keys_excluded": len(collisions),
        "source_rows_removed_for_duplicate_keys": sum(len(by_key[k]) for k in collisions),
        "retained_unique_site_hours": len(retained),
        "retained_site_dates": len({(x["site"], x["date"]) for x in retained}),
        "retained_calendar_date_clusters": len({x["date"] for x in retained}),
        **missing,
    }


def confusion(records, weights=None):
    counts = collections.Counter()
    dates = set()
    for row in records:
        weight = 1 if weights is None else weights.get(row["date"], 0)
        if not weight or row["validated"] is None or row["automated"] is None:
            continue
        dates.add(row["date"])
        if row["validated"] == 1 and row["automated"] == 1:
            counts["tp"] += weight
        elif row["validated"] == 1:
            counts["fn"] += weight
        elif row["automated"] == 1:
            counts["fp"] += weight
        else:
            counts["tn"] += weight
    return counts, dates


def metrics(counts):
    pos = counts["tp"] + counts["fn"]
    neg = counts["tn"] + counts["fp"]
    if pos == 0 or neg == 0:
        return None
    fnr = counts["fn"] / pos
    fpr = counts["fp"] / neg
    return {"fnr": fnr, "fpr": fpr, "ber": (fnr + fpr) / 2}


def build_cells(records, weights=None):
    groups = collections.defaultdict(list)
    for row in records:
        groups[(row["deployment"], row["quarter"], row["part"])].append(row)
    cells = {}
    for key, members in groups.items():
        counts, dates = confusion(members, weights)
        metric = metrics(counts)
        supported = (
            counts["tp"] + counts["fn"] >= MIN_CLASS
            and counts["tn"] + counts["fp"] >= MIN_CLASS
            and len(dates) >= MIN_DATES
        )
        cells[key] = {"counts": counts, "dates": dates, "metrics": metric, "supported": supported}
    return cells


def contrasts(cells, deployment):
    supported_quarters = {}
    for q in range(1, 5):
        supported_quarters[q] = {
            part: cells.get((deployment, q, part), {}).get("supported", False)
            for part in ("day", "night")
        }
    common = [q for q in range(1, 5) if all(supported_quarters[q].values())]
    daynight = None
    if len(common) >= 2:
        diffs = [
            cells[(deployment, q, "day")]["metrics"]["ber"]
            - cells[(deployment, q, "night")]["metrics"]["ber"]
            for q in common
        ]
        daynight = sum(diffs) / len(diffs)
    season_values = {}
    for q in range(1, 5):
        vals = [
            cells[(deployment, q, part)]["metrics"]["ber"]
            for part in ("day", "night")
            if (deployment, q, part) in cells and cells[(deployment, q, part)]["supported"]
        ]
        if vals:
            season_values[q] = sum(vals) / len(vals)
    seasonal = max(season_values.values()) - min(season_values.values()) if len(season_values) >= 2 else None
    return {"common_daynight_quarters": common, "daynight_delta_ber": daynight,
            "season_quarter_ber": season_values, "seasonal_range_ber": seasonal}


def bootstrap(records, deployments):
    dates = sorted({x["date"] for x in records})
    rng = random.Random(SEED)
    samples = {dep: {"daynight_delta_ber": [], "seasonal_range_ber": []} for dep in deployments}
    for _ in range(BOOTSTRAPS):
        chosen = rng.choices(dates, k=len(dates))
        weights = collections.Counter(chosen)
        cells = build_cells(records, weights)
        for dep in deployments:
            c = contrasts(cells, dep)
            for name in samples[dep]:
                if c[name] is not None:
                    samples[dep][name].append(c[name])
    out = {}
    for dep, outcomes in samples.items():
        out[dep] = {}
        for name, values in outcomes.items():
            values.sort()
            if values:
                lo = values[int(0.025 * (len(values) - 1))]
                hi = values[int(0.975 * (len(values) - 1))]
                out[dep][name] = {"valid_draws": len(values), "low95": lo, "high95": hi}
            else:
                out[dep][name] = {"valid_draws": 0, "low95": None, "high95": None}
    return out


def public_counts(counts):
    return {key: counts[key] for key in ("tp", "fp", "tn", "fn")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=pathlib.Path, required=True)
    parser.add_argument("--dates", type=pathlib.Path, required=True)
    args = parser.parse_args()
    rows, inventory = load_rows(args.inputs, args.dates)
    paired = [r for r in rows if r["validated"] is not None and r["automated"] is not None]
    ble = [r for r in paired if r["site"] == "BLE"]
    sav = [r for r in paired if r["site"] == "SAV"]
    cells = build_cells(ble)
    deployments = ("ADEON3", "ADEON4")
    point = {dep: contrasts(cells, dep) for dep in deployments}
    intervals = bootstrap(ble, deployments)
    cell_report = []
    for (dep, q, part), value in sorted(cells.items()):
        metric = value["metrics"]
        cell_report.append({"deployment": dep, "quarter": q, "local_daypart": part,
                            "counts": public_counts(value["counts"]), "dates": len(value["dates"]),
                            "supported": value["supported"], "fnr": metric and metric["fnr"],
                            "fpr": metric and metric["fpr"], "ber": metric and metric["ber"]})
    sav_counts, sav_dates = confusion(sav)
    result = {
        "status": "exploratory same-site agreement; no regional synchrony inference",
        "inputs_verified": True,
        "grouping": "#1857 dev only; ±2 days from any held date excluded; duplicate site/UTC-hour keys all excluded",
        "inventory": inventory,
        "paired_rows": len(paired),
        "ble_primary_site_dates": len({r["date"] for r in ble}),
        "sav_descriptive_only": {"dates": len(sav_dates), "counts": public_counts(sav_counts), "metrics": metrics(sav_counts)},
        "cell_minimum": {"validated_positive": MIN_CLASS, "validated_negative": MIN_CLASS, "calendar_dates": MIN_DATES},
        "bootstrap": {"draws": BOOTSTRAPS, "seed": SEED, "cluster": "calendar date"},
        "ble_cells": cell_report,
        "ble_contrasts": point,
        "ble_bootstrap_intervals": intervals,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
