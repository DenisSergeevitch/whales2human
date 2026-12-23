#!/usr/bin/env python3
"""Independent table-level check of the ADEON concordance calculation."""

import argparse
import collections
import csv
import datetime as dt
import hashlib
import json
import pathlib
import random
import sys


FILE_HASHES = {
    "ADEON3_2018-11_BLE.csv": "ee4af8fe2342b33f6733c93ab237b010f13b383f0c2536c98e1be0f8406bf047",
    "ADEON3_2018-11_SAV.csv": "2438cd0d5dc01a4fbdef7e58c6b16d791b74154054eba10f66af5e5477525960",
    "ADEON4_2019-10_BLE.csv": "11893f45ba8ba0ec2cb4c26a64c42cb54bdd54c6e99dca7479f9af1765f86a6b",
    "ADEON4_2019-10_SAV.csv": "716fd2f324ddbe43481a3026cd37177801e7cda9cace84f4db3664a7148b544b",
}
DATE_HASH = "ccdeff6202496391d4bf63a02b21dca0a54322ca935405f9e9f64faebf9cbeb6"
SEED = 20261223
N_BOOT = 10_000
MIN_CASES = 10
MIN_DATES = 5


def digest(file):
    h = hashlib.sha256()
    with open(file, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def checked_binary(text):
    v = text.strip()
    if v == "":
        return None
    if v not in {"0", "1"}:
        raise ValueError("non-binary source label")
    return int(v)


def read_table(in_dir, date_file):
    expected_dates = DATE_HASH
    if digest(date_file) != expected_dates:
        raise ValueError("date manifest digest mismatch")
    with open(date_file, encoding="utf-8-sig", newline="") as f:
        manifest = list(csv.DictReader(f))
    dev_pairs = set()
    held_dates = set()
    for row in manifest:
        d = dt.date.fromisoformat(row["date"])
        if row["part"] == "dev":
            dev_pairs.add((row["site"], d))
        elif row["part"] == "held":
            held_dates.add(d)
    excluded_pairs = {(s, d) for s, d in dev_pairs if min((abs((d - h).days) for h in held_dates), default=999) <= 2}

    combined = []
    selected_by_origin = collections.Counter()
    for filename, expected in FILE_HASHES.items():
        fn = pathlib.Path(in_dir) / filename
        if digest(fn) != expected:
            raise ValueError("input digest mismatch: " + filename)
        site = filename.split("_")[-1].split(".")[0]
        deployment = filename[:6]
        with open(fn, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                t = dt.datetime.strptime(row["Time(UTC)"].strip(), "%Y-%m-%d %H:%M")
                if (site, t.date()) not in dev_pairs or (site, t.date()) in excluded_pairs:
                    continue
                local_hour = dt.datetime.strptime(row["Time(local centered on noon)"].strip(), "%Y-%m-%d %H:%M").hour
                auto_column = [name for name in row if name.startswith("AutomatedSpermWhale")][0]
                combined.append({
                    "site": site, "deployment": deployment, "date": t.date(),
                    "hour": t.replace(minute=0, second=0, microsecond=0),
                    "quarter": (t.month - 1) // 3 + 1,
                    "daypart": "day" if 6 <= local_hour < 18 else "night",
                    "v": checked_binary(row["ValidatedSpermWhale"]),
                    "a": checked_binary(row[auto_column]),
                })
                selected_by_origin[(deployment, site)] += 1
    by_hour = collections.defaultdict(list)
    for row in combined:
        by_hour[(row["site"], row["hour"])].append(row)
    bad = {key for key, values in by_hour.items() if len(values) > 1}
    retained = [x for x in combined if (x["site"], x["hour"]) not in bad]
    report = {
        "dev_site_dates": len(dev_pairs),
        "dev_dates_excluded_near_held": len(excluded_pairs),
        "selected_source_rows": len(combined),
        "duplicate_site_hour_keys_excluded": len(bad),
        "source_rows_removed_for_duplicate_keys": sum(len(by_hour[x]) for x in bad),
        "retained_unique_site_hours": len(retained),
        "retained_site_dates": len({(x["site"], x["date"]) for x in retained}),
        "retained_calendar_date_clusters": len({x["date"] for x in retained}),
    }
    return retained, report


def tally(observations, weights=None):
    count = [0, 0, 0, 0]  # tp, fp, tn, fn
    dates = set()
    for x in observations:
        w = 1 if weights is None else weights.get(x["date"], 0)
        if w == 0 or x["v"] is None or x["a"] is None:
            continue
        dates.add(x["date"])
        if x["v"] and x["a"]:
            count[0] += w
        elif not x["v"] and x["a"]:
            count[1] += w
        elif not x["v"] and not x["a"]:
            count[2] += w
        else:
            count[3] += w
    return count, dates


def ber(c):
    pos = c[0] + c[3]
    neg = c[1] + c[2]
    if not pos or not neg:
        return None
    return (c[3] / pos + c[1] / neg) / 2


def make_cells(rows, weights=None):
    result = {}
    deps = ("ADEON3", "ADEON4")
    present = {(r["deployment"], r["quarter"], r["daypart"]) for r in rows if r["site"] == "BLE"}
    for dep in deps:
        for q in range(1, 5):
            for part in ("day", "night"):
                if (dep, q, part) not in present:
                    continue
                subset = [r for r in rows if r["site"] == "BLE" and r["deployment"] == dep and r["quarter"] == q and r["daypart"] == part]
                c, ds = tally(subset, weights)
                rate = ber(c)
                support = c[0] + c[3] >= MIN_CASES and c[1] + c[2] >= MIN_CASES and len(ds) >= MIN_DATES
                result[(dep, q, part)] = {"c": c, "dates": ds, "ber": rate, "supported": support}
    return result


def estimate(cell_table, dep):
    shared_q = [q for q in range(1, 5) if cell_table.get((dep, q, "day"), {}).get("supported", False) and cell_table.get((dep, q, "night"), {}).get("supported", False)]
    daytime = None
    if len(shared_q) >= 2:
        daytime = sum(cell_table[(dep, q, "day")]["ber"] - cell_table[(dep, q, "night")]["ber"] for q in shared_q) / len(shared_q)
    season = {}
    for q in range(1, 5):
        bins = [cell_table[(dep, q, p)]["ber"] for p in ("day", "night") if cell_table.get((dep, q, p), {}).get("supported", False)]
        if bins:
            season[q] = sum(bins) / len(bins)
    span = max(season.values()) - min(season.values()) if len(season) >= 2 else None
    return {"common_daynight_quarters": shared_q, "daynight_delta_ber": daytime, "season_quarter_ber": season, "seasonal_range_ber": span}


def independent_bootstrap(rows):
    dates = sorted({r["date"] for r in rows if r["site"] == "BLE"})
    rng = random.Random(SEED)
    storage = {dep: {"daynight_delta_ber": [], "seasonal_range_ber": []} for dep in ("ADEON3", "ADEON4")}
    base_cells = make_cells(rows)
    base_est = {dep: estimate(base_cells, dep) for dep in storage}
    for _ in range(N_BOOT):
        draws = rng.choices(dates, k=len(dates))
        wt = collections.Counter(draws)
        ctab = make_cells(rows, wt)
        for dep in storage:
            e = estimate(ctab, dep)
            for name in storage[dep]:
                if e[name] is not None:
                    storage[dep][name].append(e[name])
    intervals = {}
    for dep, stats in storage.items():
        intervals[dep] = {}
        for key, values in stats.items():
            values.sort()
            intervals[dep][key] = {
                "valid_draws": len(values),
                "low95": values[int(.025 * (len(values)-1))] if values else None,
                "high95": values[int(.975 * (len(values)-1))] if values else None,
            }
    return base_cells, base_est, intervals


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--inputs", required=True, type=pathlib.Path)
    p.add_argument("--dates", required=True, type=pathlib.Path)
    p.add_argument("--score", required=True, type=pathlib.Path)
    a = p.parse_args()
    rows, inventory = read_table(a.inputs, a.dates)
    cells, est, ci = independent_bootstrap(rows)
    with a.score.open(encoding="utf-8") as f:
        scored = json.load(f)
    differences = []
    assert inventory["selected_source_rows"] == scored["inventory"]["selected_source_rows"]
    for key in ("dev_site_dates", "dev_dates_excluded_near_held", "duplicate_site_hour_keys_excluded", "source_rows_removed_for_duplicate_keys", "retained_unique_site_hours", "retained_site_dates", "retained_calendar_date_clusters"):
        assert inventory[key] == scored["inventory"][key], key
    scored_cells = {(x["deployment"], x["quarter"], x["local_daypart"]): x for x in scored["ble_cells"]}
    for key, value in cells.items():
        out = scored_cells[key]
        expected_counts = {"tp": value["c"][0], "fp": value["c"][1], "tn": value["c"][2], "fn": value["c"][3]}
        assert expected_counts == out["counts"], (key, expected_counts, out["counts"])
        assert value["supported"] == out["supported"], key
        assert len(value["dates"]) == out["dates"], key
        if value["ber"] is not None:
            differences.append(abs(value["ber"] - out["ber"]))
    for dep in est:
        for key, expected in est[dep].items():
            observed = scored["ble_contrasts"][dep][key]
            if isinstance(expected, (dict, list)):
                assert expected == observed, (dep, key)
            elif expected is not None:
                differences.append(abs(expected - observed))
        for key, expected in ci[dep].items():
            got = scored["ble_bootstrap_intervals"][dep][key]
            assert expected["valid_draws"] == got["valid_draws"], (dep, key)
            if expected["low95"] is not None:
                differences.extend((abs(expected["low95"] - got["low95"]), abs(expected["high95"] - got["high95"])))
    sav = [r for r in rows if r["site"] == "SAV" and r["v"] is not None and r["a"] is not None]
    sav_count, sav_dates = tally(sav)
    expected_sav = {"tp": sav_count[0], "fp": sav_count[1], "tn": sav_count[2], "fn": sav_count[3]}
    assert expected_sav == scored["sav_descriptive_only"]["counts"]
    assert len(sav_dates) == scored["sav_descriptive_only"]["dates"]
    sav_ber = ber(sav_count)
    if sav_ber is not None:
        differences.append(abs(sav_ber - scored["sav_descriptive_only"]["metrics"]["ber"]))
    max_diff = max(differences, default=0.0)
    if max_diff > 1e-12:
        raise AssertionError(f"independent parity delta {max_diff}")
    print(json.dumps({"checked": "independent worksheet recount and date-cluster bootstrap", "cells": len(cells), "bootstrap_draws": N_BOOT, "max_abs_difference": max_diff}, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        print("ERROR: " + str(error), file=sys.stderr)
        sys.exit(2)
