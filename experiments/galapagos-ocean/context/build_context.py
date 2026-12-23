"""Rebuild descriptive date-level matches for GAL-SST. Never fits an outcome."""

import argparse
import csv
import io
import json
import re
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import date, datetime, timedelta
from math import cos, floor, hypot, pi, radians
from pathlib import Path
from statistics import median

import numpy as np
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acquire import (  # noqa: E402
    DAYS,
    EPOCH,
    ERA,
    GODAS,
    HERE,
    OPTICS,
    bathy,
    centre,
    colour,
    digest,
    prepare,
    read,
    weather,
)

NOAA = date(1800, 1, 1)
DAY = timedelta(days=1)
LEVELS = (5, 105, 303, 459, 747, 949, 1193)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def social(cache, days):
    wb = load_workbook(cache / "social.xlsx", read_only=True, data_only=True)

    def rows(sheet):
        it = wb[sheet].values
        keys = next(it)
        for values in it:
            if values[0] is not None:
                r = dict(zip(keys, values))
                d = r["Day"].date()
                require(
                    d.year == r["Year"] and 0 <= r["poor13"] <= r["all15"] and r["all15"] > 0,
                    "Invalid photo day",
                )
                yield d, r

    def by_day(sheet):
        data = list(rows(sheet))
        require(len(data) == len(dict(data)) == 215, "Duplicate or missing photo day")
        return dict(data)

    hist = by_day("All previous years")
    season = by_day("Just year in question")
    require(hist.keys() == season.keys(), "Photo sheets differ")
    units = defaultdict(set)
    for d, r in rows("Data for social units"):
        label = r["Unit"].strip()
        require(
            label
            and label not in units[d]
            and all(hist[d][k] == r[k] for k in ("poor13", "all15")),
            "Unit join failed",
        )
        units[d].add(label)
    wb.close()
    for d, q in days.items():
        h = hist.get(d, {})
        s = season.get(d, {})
        if h:
            require(
                all(h[k] == s[k] for k in h if k not in ("api", "ppi", "cpi")),
                "Mismatched daily fields",
            )
            require(
                h["poor13"] == sum(h[str(i)] for i in range(1, 4))
                and h["all15"] == sum(h[str(i)] for i in range(1, 6)),
                "Check photo quality totals",
            )
        q["photo_match"] = int(bool(h))
        q["photo_n"] = h.get("all15")
        q["photo_q13_n"] = h.get("poor13")
        q["photo_q13_frac"] = h["poor13"] / h["all15"] if h else None
        q["range_median_m"] = h.get("Range_med")
        q["range_mean_m"] = h.get("Range_mea")
        q["season_day0"] = h.get("sdd")
        for period, values in [("history", h), ("season", s)]:
            for k in ["ppi", "api", "cpi"]:
                q[k + "_" + period] = values.get(k)
        q["unit_labels"] = "|".join(sorted(units[d])) or None
        q["unit_n"] = len(units[d]) or None
        q["unit_day_lt3_photos"] = int(h["all15"] < 3) if units[d] else None
        # These count recorded dates in the *full* workbook. Missing visits are unobservable.
        earlier = [t for t in hist if t.year == d.year and t < d]
        repeat = [t for t in earlier if units[d] & units.get(t, set())]
        q["photo_days_prior7"] = sum(d - t <= 7 * DAY for t in earlier) if h else None
        q["photo_gap_days"] = (d - max(earlier)).days if h and earlier else None
        q["unit_prior_days"] = len(repeat) if units[d] else None
        q["unit_gap_days"] = (d - max(repeat)).days if repeat else None
    return units


def social_pairs(pairs, days, units):
    for p in pairs:
        a, b = [date.fromisoformat(p["date_" + side]) for side in "ab"]
        require(
            a < b and days[a]["clan"] == days[b]["clan"] == p["clan"] and a.year == b.year,
            "Bad comparison",
        )
        covered = bool(units[a] and units[b])
        yield {
            "year": p["year"],
            "clan": p["clan"],
            "date_a": a,
            "date_b": b,
            "both_photo": days[a]["photo_match"] * days[b]["photo_match"],
            "both_unit": int(covered),
            "shared_unit": int(bool(units[a] & units[b])) if covered else None,
            "either_lt3_photos": int(any(days[d]["photo_n"] < 3 for d in (a, b)))
            if covered
            else None,
        }


def grid(path, var):
    """Read one OPeNDAP ASCII grid and validate the Cartesian row order."""
    text = path.read_text(encoding="ascii")
    axes = {}
    for key, n, values in re.findall(
        rf"^{var}\.(time|level|lat|lon)\[(\d+)\]\n([^\n]+)", text, re.MULTILINE
    ):
        axis = np.fromstring(values, sep=",")
        require(
            len(axis) == int(n) and (np.all(np.diff(axis) > 0) or np.all(np.diff(axis) < 0)), key
        )
        axes[key] = axis
    dims = ["time"] + (["level"] if "level" in axes else []) + ["lat", "lon"]
    shape = tuple(len(axes[k]) for k in dims)
    nums = [line.split(",", 1) for line in text.splitlines() if line.startswith("[")]
    require(len(nums) == np.prod(shape[:-1]), path.name)
    for (index, _), pos in zip(nums, np.ndindex(shape[:-1])):
        require(index == "".join(f"[{i}]" for i in pos), path.name)
    data = np.stack([np.fromstring(line, sep=",") for _, line in nums]).reshape(shape)
    data[np.abs(data) > 1e30] = np.nan
    return axes, data


def surface(cache, sites, days):
    for var in ["sst", "err"]:
        values = {}
        for path in sorted(cache.glob(var + "-????.txt")):
            axes, x = grid(path, var)
            require(
                np.array_equal(axes["lat"], -2.875 + np.arange(19) / 4)
                and np.array_equal(axes["lon"], 266.125 + np.arange(25) / 4),
                "OISST axes",
            )
            for t, arr in zip(axes["time"], x):
                values[NOAA + DAY * int(t)] = arr
        for d, q in days.items():
            cells = sorted({(floor((a + 3) * 4), floor((b + 94) * 4)) for a, b in sites[d]})
            require(len(cells) == q["cells"], "Inconsistent cell assignment")

            def extract(day, cells=cells, values=values):
                avg, span = [], []
                for j, k in cells:
                    pix = values[day][j - 1 : j + 2, k - 1 : k + 2]
                    wet = pix[np.isfinite(pix)]
                    require(
                        pix.shape == (3, 3) and len(wet) >= 3 and wet.min() >= 0 and wet.max() < 40,
                        "OISST support",
                    )
                    avg.append(wet.mean())
                    span.append(np.ptp(wet))
                return np.mean(avg), np.mean(span)

            now, spread = extract(d)
            if var == "sst":
                lag = [extract(d - i * DAY)[0] for i in range(1, 8)]
                q.update(
                    sst_c=now,
                    sst_prior3_c=np.mean(lag[:3]),
                    sst_prior7_c=np.mean(lag),
                    sst_delta7_c=now - lag[-1],
                    sst_spread_c=spread,
                )
            else:
                q["sst_error_c"] = now


def ocean(cache, sites, days):
    for year in sorted({d.year for d in days}):
        for v in GODAS:
            axes, x = grid(cache / f"{v}-{year}.txt", v)
            dates = [NOAA + int(t) * DAY for t in axes["time"]]
            for d, q in days.items():
                if d.year != year:
                    continue
                a, b = centre(sites[d])
                y, z = axes["lat"], axes["lon"]
                j, k = np.argmin(abs(y - a)), np.argmin(abs(z - (b + 360)))
                require(
                    abs(y[j] - a) <= 0.167 and abs(z[k] - (b + 360)) <= 0.501, "Outside GODAS grid"
                )
                row = x[dates.index(d.replace(day=1)), ..., j, k]
                if v in GODAS[:4]:
                    prefix, suffix, scale, offset = {
                        "pottmp": ("theta", "c", 1, -273.15),
                        "salt": ("salt", "gkg", 1000, 0),
                        "ucur": ("east", "ms", 1, 0),
                        "vcur": ("north", "ms", 1, 0),
                    }[v]
                    for depth in LEVELS:
                        val = row[list(axes["level"]).index(depth)]
                        q[f"mon_{prefix}_{depth}m_{suffix}"] = (
                            val * scale + offset if np.isfinite(val) else None
                        )
                else:
                    key = {"dbss_obml": "mixed", "dbss_obil": "isothermal", "sshg": "ssh"}[v]
                    q[f"mon_{key}_m"] = float(row) if np.isfinite(row) else None


def meteo(cache, sites, days):
    obs = {}
    fields = (
        "air_c",
        "rh_pct",
        "pressure_hpa",
        "wind_ms",
        "wind_max_ms",
        "wind_from_deg",
        "cloud_pct",
        "rain_total_mm",
        "solar_mjm2",
    )
    units = ("°C", "%", "hPa", "m/s", "m/s", "°", "%", "mm", "MJ/m²")
    for name, _, batch in weather(sites):
        data = json.loads((cache / name).read_text())
        rows = data if isinstance(data, list) else [data]
        for (lat, lon), r in zip(batch, rows, strict=True):
            require(
                r["utc_offset_seconds"] == 0
                and abs(lat - r["latitude"]) < 0.005
                and abs(lon - r["longitude"]) < 0.005
                and tuple(r["daily_units"][k] for k in ERA) == units,
                "ERA location/units",
            )
            for i, day in enumerate(r["daily"]["time"]):
                key = (lat, lon, date.fromisoformat(day))
                values = {k: r["daily"][v][i] for k, v in zip(fields, ERA)}
                require(key not in obs or obs[key] == values, "ERA duplicate inconsistency")
                obs[key] = values
    for d, q in days.items():
        cell = tuple(round(x * 4) / 4 for x in centre(sites[d]))
        q.update(obs[(*cell, d)])
        prior = [obs[(*cell, d - i * DAY)] for i in (1, 2, 3)]
        q["wind_prior3_ms"] = np.mean([r["wind_ms"] for r in prior])
        q["rain_prior3_mm"] = sum(r["rain_total_mm"] for r in prior)
        q["pressure_delta1_hpa"] = q["pressure_hpa"] - prior[0]["pressure_hpa"]


def terrain(cache, sites, days):
    elevations = {}
    for name, _, points in bathy(sites):
        resp = json.loads((cache / name).read_text())
        require(resp["status"] == "OK", "Elevation response")
        for (i, j), r in zip(points, resp["results"], strict=True):
            require(
                r["dataset"] == "etopo1" and r["location"] == {"lat": i / 20, "lng": j / 20},
                "ETOPO cell",
            )
            elevations[i, j] = r["elevation"]
    for d, q in days.items():
        a, b = [round(x * 20) for x in centre(sites[d])]
        wet = [
            v
            for i in (-1, 0, 1)
            for j in (-1, 0, 1)
            if (v := elevations[a + i, b + j]) is not None and v < 0
        ]
        val = elevations[a, b]
        q["bottom_m"] = -val if val is not None and val < 0 else None
        q["local_level_limit_m"] = (
            max((z for z in LEVELS if z < q["bottom_m"]), default=None) if q["bottom_m"] else None
        )
        q["wet_nodes"] = len(wet)
        q["relief_m"] = max(wet) - min(wet) if len(wet) >= 3 else None
        q["slope_m_km"] = None
        if len(wet) == 9:
            dx = (elevations[a, b + 1] - elevations[a, b - 1]) / cos(radians(a / 20))
            dy = elevations[a + 1, b] - elevations[a - 1, b]
            q["slope_m_km"] = hypot(dx, dy) / 11.12


def climate_and_moon(cache, days):
    indices = {}
    for line in (cache / "enso.txt").read_text().splitlines():
        y, m, *vals = line.split()
        indices[date(int(y), int(m), 1)] = [float(x) for x in vals[1::2]]
    phases = {}
    for path in sorted(cache.glob("moon-????.json")):
        for x in json.loads(path.read_text())["phasedata"]:
            h, m = map(int, x["time"].split(":"))
            t = datetime(x["year"], x["month"], x["day"], h, m)
            phases[t] = ("New Moon", "First Quarter", "Full Moon", "Last Quarter").index(x["phase"])
    times = sorted(phases)
    for d, q in days.items():
        prev = indices[(d.replace(day=1) - DAY).replace(day=1)]
        require(all(abs(x) < 10 for x in prev), "Niño data missing")
        q.update(
            zip(
                ("prev_nino12_c", "prev_nino3_c", "prev_nino4_c", "prev_nino34_c"),
                prev,
                strict=True,
            )
        )
        noon = datetime(d.year, d.month, d.day, 12)
        i = bisect_right(times, noon)
        lo, hi = times[i - 1 : i + 1]
        require(
            (phases[hi] - phases[lo]) % 4 == 1 and 5 * DAY < hi - lo < 10 * DAY, "Lunar bracket"
        )
        frac = (phases[lo] + (noon - lo) / (hi - lo)) / 4
        q.update(moon_cycle=frac, moon_lit_frac=(1 - cos(2 * pi * frac)) / 2)


def pigment(cache, sites, days, var, prefix, unit):
    text = (cache / "cci-time.txt").read_text()
    axis = np.fromstring(text.split("time[6601]\n")[1], sep=",", dtype=int)
    require(len(axis) == 6601 and np.all(np.diff(axis) > 0), "Bad CCI time axis")
    pixels = {}
    for name, _ in colour(var):
        axes, x = grid(cache / name, var)
        offset = int(name.split("-")[1][:-4])
        require(np.array_equal(axes["time"], axis[offset : offset + len(x)]), "CCI date slice")
        lat, lon = axes["lat"], axes["lon"]
        for t, arr in zip(axes["time"], x):
            pixels[EPOCH + DAY * int(t)] = (lat, lon, arr)
    for d, q in days.items():
        a, b = centre(sites[d])
        status = prefix + "_status"
        count = prefix + "_pixels"
        value = prefix + "_" + unit
        n_prior = prefix + "_prior7_days"
        lag = prefix + "_prior7_" + unit
        q.update({status: "pre_sensor", count: None, value: None, n_prior: None, lag: None})
        if (d - EPOCH).days < axis[0]:
            continue
        prior = []
        for i in range(8):
            lat, lon, x = pixels[d - i * DAY]
            require(
                lat.min() + 0.23 < a < lat.max() - 0.23 and lon.min() + 0.23 < b < lon.max() - 0.23,
                "Truncated disk",
            )
            dist = 111.2 * np.hypot((lat[:, None] - a), (lon[None, :] - b) * cos(radians(a)))
            wet = x[(dist <= 25) & np.isfinite(x) & (x > 0)]
            if i == 0:
                q[count] = len(wet)
                q[status] = "usable" if len(wet) >= 5 else "sparse" if len(wet) else "masked"
                if len(wet) >= 5:
                    q[value] = np.median(wet)
            elif len(wet) >= 5:
                prior.append(np.median(wet))
        q[n_prior] = len(prior)
        if len(prior) >= 2:
            q[lag] = median(prior)


def coverage(days, pairs):
    """Summarise annotation opportunity in each year and clan, including nonprimary days."""
    for year, clan in sorted({(d.year, q["clan"]) for d, q in days.items()}):
        group = [q for d, q in days.items() if d.year == year and q["clan"] == clan]
        comp = [p for p in pairs if int(p["year"]) == year and p["clan"] == clan]

        def count(rows, key):
            return sum(r[key] is not None for r in rows)

        yield {
            "year": year,
            "clan": clan,
            "days": len(group),
            "primary_days": sum(r["primary"] for r in group),
            "codas": sum(r["codas"] for r in group),
            "photo_days": count(group, "photo_n"),
            "range_days": count(group, "range_median_m"),
            "unit_days": count(group, "unit_labels"),
            "chl_days": count(group, "chl_mgm3"),
            "chl_prior7_days_available": count(group, "chl_prior7_mgm3"),
            "pairs": len(comp),
            "both_photo": sum(p["both_photo"] for p in comp),
            "both_unit": sum(p["both_unit"] for p in comp),
            "shared": sum(p["shared_unit"] == 1 for p in comp),
            "no_shared_label": sum(p["shared_unit"] == 0 for p in comp),
        }


def csv_bytes(rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=rows[0].keys(), lineterminator="\n")
    w.writeheader()
    for row in rows:
        require(row.keys() == rows[0].keys(), "Column mismatch")
        w.writerow(
            {
                k: round(float(v), 5) if isinstance(v, (float, np.floating)) else v
                for k, v in row.items()
            }
        )
    return out.getvalue().encode()


def build(root, fetch=False):
    sites, cache = prepare(root, fetch)
    codas = {date.fromisoformat(r["date"]): r for r in read(DAYS)}
    anomalies = {date.fromisoformat(r["date"]): r for r in read(HERE.parent / "data" / "ocean.csv")}
    pairs = read(HERE.parent / "data" / "pairs.csv")
    primary = {date.fromisoformat(p["date_" + s]) for p in pairs for s in "ab"}
    require(
        sites.keys() == codas.keys() == anomalies.keys() and len(primary) == 75, "Date alignment"
    )
    days = {}
    for d, points in sites.items():
        c, e = codas[d], anomalies[d]
        a, b = centre(points)
        previous = [
            t for t in sites if t.year == d.year and t < d and codas[t]["clan"] == c["clan"]
        ]
        days[d] = {
            "date": d,
            "clan": c["clan"],
            "primary": int(d in primary),
            "codas": int(c["n"]),
            "positions": len(points),
            "radius_km": round(
                max(111.2 * hypot(y - a, (x - b) * cos(radians(a))) for y, x in points), 2
            ),
            "clan_days_prior7": sum(d - t <= 7 * DAY for t in previous),
            "clan_gap_days": (d - max(previous)).days if previous else None,
            "cells": int(e["cells"]),
            "anom_c": e["same_day"],
            "anom_prior3_c": e["prior3_c"],
        }
    units = social(cache, days)
    surface(cache, sites, days)
    ocean(cache, sites, days)
    meteo(cache, sites, days)
    terrain(cache, sites, days)
    climate_and_moon(cache, days)
    pigment(cache, sites, days, "chlor_a", "chl", "mgm3")
    optics = {d: {"date": d} for d, q in days.items() if q["chl_status"] != "pre_sensor"}
    for var in OPTICS:
        pigment(cache, sites, optics, var, var, "per_m")
    paired = list(social_pairs(pairs, days, units))
    result = {
        "daily.csv": csv_bytes(list(days.values())),
        "optics.csv": csv_bytes(list(optics.values())),
        "social_pairs.csv": csv_bytes(paired),
        "coverage.csv": csv_bytes(list(coverage(days, paired))),
    }
    result["outputs.sha256"] = "".join(
        f"{digest(blob)}  {name}\n" for name, blob in result.items()
    ).encode()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "cache", type=Path, help="external GAL-SST cache used by the parent build.py"
    )
    parser.add_argument(
        "--fetch", action="store_true", help="retrieve missing context sources over HTTPS"
    )
    parser.add_argument(
        "--check", action="store_true", help="compare without rewriting the release"
    )
    args = parser.parse_args()
    outputs = build(args.cache, args.fetch)
    for name, blob in outputs.items():
        if args.check:
            require((HERE / name).read_bytes() == blob, f"Output mismatch in {name}")
        else:
            (HERE / name).write_bytes(blob)
        print(name, digest(blob))
