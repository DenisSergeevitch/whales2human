"""Descriptive Pacific samples. The original prediction code never reads these."""

import re
from collections import Counter, defaultdict
from itertools import combinations
from math import cos, hypot, radians
from statistics import median

import build_context as core
import numpy as np

from collect import (
    COLOUR,
    DAY,
    PARENT,
    archive,
    axis,
    base,
    cells,
    colour_requests,
    locations,
    positions,
    profiles,
    require,
    sst_requests,
)


def summary(loc, d, rs, cohort):
    """Use reported lengths, never infer clan or family from the outcome."""
    require(
        len({r["clan_name"] for r in rs}) == 1 and len({r["grpvar"] for r in rs}) == 1,
        "Multiple repertoires",
    )
    label = rs[0]["clan_name"]
    gaps = [tuple(float(r["ICI" + str(i)]) for i in range(1, int(r["nclicks"]))) for r in rs]
    require(all(g and min(g) > 0 for g in gaps), "Malformed intervals")
    n = Counter(min(10, len(g) + 1) for g in gaps)
    return {
        "region": loc,
        "date": d,
        "clan": None if label == "#N/A" else label,
        "cohort": cohort,
        "codas": len(rs),
        "positioned_codas": sum(len(positions([r])) for r in rs),
        **{"n" + str(k): n[k] for k in range(2, 10)},
        "n10plus": n[10],
        "distinct_vectors": len(set(gaps)),
        "classified_codas": sum(r["coda_type"] != "#N/A" for r in rs),
        "reported_types": len({r["coda_type"] for r in rs if r["coda_type"] != "#N/A"}),
        "median_duration_s": median(sum(g) for g in gaps),
        "median_first_gap_s": median(g[0] for g in gaps),
        "median_last_gap_s": median(g[-1] for g in gaps),
        "median_typical_gap_s": median(median(g) for g in gaps),
    }


def temperature(root, loc, sites, days):
    values = defaultdict(dict)
    for name, _, dates, v in sst_requests(loc, sites):
        axes, x = core.grid(root / name, v)
        ys = np.rint((axes["lat"] + 89.875) * 4).astype(int)
        xs = np.rint((axes["lon"] - 0.125) * 4).astype(int)
        require(
            np.array_equal(ys / 4 - 89.875, axes["lat"])
            and np.array_equal(xs / 4 + 0.125, axes["lon"]),
            "SST grid registration",
        )
        for t, arr in zip(axes["time"], x, strict=True):
            obs = core.NOAA + int(t) * DAY
            for d in dates:
                lag = (obs - d).days
                if not -7 <= lag <= 7:
                    continue
                means, spreads, support = [], [], []
                for j, k in sorted(cells(sites[d])):
                    row, col = j - ys[0], k - xs[0]
                    block = arr[row - 1 : row + 2, col - 1 : col + 2]
                    require(block.shape == (3, 3), "Truncated SST")
                    wet = block[np.isfinite(block)]
                    support.append(len(wet))
                    if len(wet) >= 3:
                        require(np.all(np.abs(wet) < 45), "SST range")
                        means.append(wet.mean())
                        spreads.append(np.ptp(wet))
                values[d, v][lag] = (
                    (float(np.mean(means)), float(np.mean(spreads)), min(support))
                    if min(support) >= 3
                    else (None, None, min(support))
                )
    for d, q in days.items():
        if d.year < 1982:
            continue
        for v in ("sst", "anom", "err"):
            require(len(values[d, v]) == 15, "Missing SST date")

        def at(var, lag=0, day=d):
            return values[day, var][lag][0]

        def before(var, n):
            vals = [at(var, -i) for i in range(1, n + 1)]
            return None if None in vals else np.mean(vals)

        q.update(
            sst_c=at("sst"),
            sst_prior3_c=before("sst", 3),
            sst_prior7_c=before("sst", 7),
            sst_delta7_c=at("sst") - at("sst", -7)
            if None not in [at("sst"), at("sst", -7)]
            else None,
            sst_spread_c=values[d, "sst"][0][1],
            sst_error_c=at("err"),
            anom_c=at("anom"),
            anom_prior3_c=before("anom", 3),
        )


def hydrography(root, loc, sites, days):
    for name, _, pixels, v in profiles(root, loc, sites):
        a, x = core.grid(root / name, v)
        times = [core.NOAA + int(t) * DAY for t in a["time"]]
        yy, xx = zip(*pixels.values())
        native = "uv.txt" if v in ("ucur", "vcur") else "lat.txt"
        for d, (j, k) in pixels.items():
            r, c = j - min(yy), k - min(xx)
            require(
                a["lat"][r] == axis(root, native, "lat")[j]
                and a["lon"][c] == axis(root, native, "lon")[k],
                "Regional GODAS axes",
            )
            row = x[times.index(d.replace(day=1)), ..., r, c]
            if v in base.GODAS[:4]:
                key, unit, scale, shift = {
                    "pottmp": ("theta", "c", 1, -273.15),
                    "salt": ("salt", "gkg", 1000, 0),
                    "ucur": ("east", "ms", 1, 0),
                    "vcur": ("north", "ms", 1, 0),
                }[v]
                for z in core.LEVELS:
                    value = row[list(a["level"]).index(z)]
                    days[d][f"mon_{key}_{z}m_{unit}"] = (
                        value * scale + shift if np.isfinite(value) else None
                    )
            else:
                key = {"dbss_obml": "mixed", "dbss_obil": "isothermal", "sshg": "ssh"}[v]
                days[d][f"mon_{key}_m"] = float(row) if np.isfinite(row) else None


class GridBlock:
    """Expose one selected variable to the original validated ASCII reader."""

    def __init__(self, name, text):
        self.name, self.text = name, text

    def read_text(self, encoding):
        return self.text


def pigments(root, loc, sites, days, optics):
    for q in days.values():
        q["chl_status"] = "pre_sensor"
    for name, _, d in colour_requests(root, loc, sites):
        a, b = base.centre(sites[d])
        text = (root / name).read_text(encoding="ascii")
        parts = re.split(
            r"(?m)(?=^(?:" + "|".join(COLOUR) + r")\.(?:" + "|".join(COLOUR) + r")\[)", text
        )[1:]
        blocks = {s.split(".", 1)[0]: s for s in parts}
        require(set(blocks) == set(COLOUR), "Missing optical variable")
        extra = {"region": loc, "date": d}
        for v in COLOUR:
            axes, x = core.grid(GridBlock(name, blocks[v]), v)
            dates = [base.EPOCH + int(i) * DAY for i in axes["time"]]
            require(dates == [d - i * DAY for i in range(7, -1, -1)], "Missing optical date")
            y, z = axes["lat"], axes["lon"]
            scale = cos(radians(a))
            require(
                y.min() < a - 25 / 111.2
                and y.max() > a + 25 / 111.2
                and z.min() < b - 25 / (111.2 * scale)
                and z.max() > b + 25 / (111.2 * scale),
                "Optics window",
            )
            select = 111.2 * np.hypot(y[:, None] - a, (z[None, :] - b) * scale) <= 25
            usable = []
            for image in x:
                pix = image[select & np.isfinite(image) & (image > 0)]
                usable.append(np.median(pix) if len(pix) >= 5 else None)
            prior = [val for val in usable[:-1] if val is not None]
            q, p, u = (days[d], "chl", "mgm3") if v == "chlor_a" else (extra, v, "per_m")
            q[p + "_status"] = "usable" if len(pix) >= 5 else "sparse" if len(pix) else "masked"
            q[p + "_pixels"] = len(pix)
            q[p + "_" + u] = usable[-1]
            q[p + "_prior7_days"] = len(prior)
            q[p + "_prior7_" + u] = median(prior) if len(prior) >= 2 else None
        optics.append(extra)


def eligibility(rows):
    counts = Counter(
        (q["region"], str(q["date"])[:4], q["clan"])
        for q in rows
        if q["clan"] and int(q["codas"]) >= 20 and q["anom_prior3_c"] not in (None, "")
    )
    for q in rows:
        key = (q["region"], str(q["date"])[:4], q["clan"])
        q["screened"] = int(
            counts[key] >= 5 and int(q["codas"]) >= 20 and q["anom_prior3_c"] not in (None, "")
        )
        if q["region"] == "GAL":
            require(q["screened"] == int(q["primary"]), "Cohort drift")


def pairs(gal):
    grouped = defaultdict(list)
    for q in gal:
        if q["unit_labels"]:
            grouped[q["date"][:4]].append(q)
    for year, rows in sorted(grouped.items()):
        for a, b in combinations(rows, 2):
            known = bool(a["clan"] and b["clan"])
            yield {
                "year": year,
                "date_a": a["date"],
                "date_b": b["date"],
                "shared_unit": int(
                    bool(set(a["unit_labels"].split("|")) & set(b["unit_labels"].split("|")))
                ),
                "both_20": int(min(int(a["codas"]), int(b["codas"])) >= 20),
                "same_clan": int(a["clan"] == b["clan"]) if known else None,
                "original_pair": int(
                    known and a["clan"] == b["clan"] and int(a["primary"]) and int(b["primary"])
                ),
                "either_lt3_photos": int(min(int(a["photo_n"]), int(b["photo_n"])) < 3),
            }


def japan(pacific, groups):
    blocks = defaultdict(list)
    for q in pacific:
        if q["screened"]:
            blocks[q["region"], q["clan"], q["date"][:4]].append(q)
    for (loc, clan, year), rows in sorted(blocks.items()):
        require(loc in ("JPN_Ku", "JPN_Og"), "New qualifying region")
        for a, b in combinations(rows, 2):
            x, y = [core.date.fromisoformat(r["date"]) for r in (a, b)]
            require(
                positions(groups[loc, x]) == positions(groups[loc, y]), "Survey footprint changed"
            )
            yield {
                "region": loc,
                "year": year,
                "clan": clan,
                "date_a": x,
                "date_b": y,
                "days": (y - x).days,
                "same_reported_position": 1,
                "abs_diff_prior3_c": abs(a["anom_prior3_c"] - b["anom_prior3_c"]),
            }


def coverage(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["region"], r["date"][:4], r["clan"] or ""].append(r)
    for (loc, year, label), rs in sorted(groups.items()):

        def count(k):
            return sum(r[k] not in ("", None) for r in rs)

        yield {
            "region": loc,
            "year": year,
            "clan": label,
            "dates": len(rs),
            "codas": sum(int(r["codas"]) for r in rs),
            "days_20": sum(int(r["codas"]) >= 20 for r in rs),
            "screened_days": sum(r["screened"] for r in rs),
            "sst_prior3": count("anom_prior3_c"),
            "wind": count("wind_ms"),
            "bottom": count("bottom_m"),
            "radius_gt25km": sum(float(r["radius_km"]) > 25 for r in rs),
            "regional_949m": count("mon_theta_949m_c"),
            "depth_supported_949m": sum(
                r["mon_theta_949m_c"] not in (None, "")
                and int(r["local_level_limit_m"] or 0) >= 949
                for r in rs
            ),
            "chl": count("chl_mgm3"),
            "chl_prior7": count("chl_prior7_mgm3"),
            "photo_days": count("photo_n") if loc == "GAL" else None,
            "unit_days": count("unit_labels") if loc == "GAL" else None,
        }


def build(root):
    groups = archive(root)
    original = base.read(PARENT / "context" / "daily.csv")
    old = {q["date"]: q for q in original}
    samples = {}
    for (loc, d), rs in groups.items():
        label = (
            "original"
            if loc == "GAL" and str(d) in old
            else "pre_sst"
            if d.year < 1982
            else "unassigned"
            if rs[0]["clan_name"] == "#N/A"
            else "assigned"
        )
        samples[loc, d] = summary(loc, d, rs, label)
    fields = list(original[0])
    photo = set(fields[fields.index("photo_match") : fields.index("sst_c")])
    gal = [dict(region="GAL", cohort="original", **q) for q in original]
    pacific = []
    optics = [dict(region="GAL", **q) for q in base.read(PARENT / "context" / "optics.csv")]
    for loc, sites in locations(root).items():
        days = {}
        for d, pts in sites.items():
            s = samples[loc, d]
            q = {k: None for k in fields}
            a, b = base.centre(pts)
            previous = [
                t
                for t in sites
                if t.year == d.year and t < d and s["clan"] and samples[loc, t]["clan"] == s["clan"]
            ]
            q.update(
                date=str(d),
                clan=s["clan"],
                codas=s["codas"],
                primary=0,
                positions=len(pts),
                cells=len(cells(pts)),
                radius_km=round(
                    max(111.2 * hypot(y - a, (x - b) * cos(radians(a))) for y, x in pts), 2
                ),
                clan_days_prior7=sum(d - t <= 7 * DAY for t in previous) if s["clan"] else None,
                clan_gap_days=(d - max(previous)).days if previous else None,
            )
            days[d] = q
        if loc == "GAL":
            core.social(root, days)
        core.meteo(root / loc, sites, days)
        core.terrain(root / loc, sites, days)
        core.climate_and_moon(root, days)
        temperature(root, loc, sites, days)
        hydrography(root, loc, sites, days)
        pigments(root, loc, sites, days, optics)
        for d, q in days.items():
            require(set(q) == set(fields), "Field mismatch")
            row = dict(region=loc, cohort=samples[loc, d]["cohort"], **q)
            if loc == "GAL":
                gal.append(row)
            else:
                pacific.append({k: v for k, v in row.items() if k not in photo | {"primary"}})
    gal.sort(key=lambda q: q["date"])
    optics.sort(key=lambda q: (q["region"], str(q["date"])))
    eligibility(gal + pacific)
    return {
        "galapagos.csv": gal,
        "coverage.csv": list(coverage(gal + pacific)),
        "pacific.csv": pacific,
        "samples.csv": list(samples.values()),
        "optics.csv": optics,
        "unit_pairs.csv": list(pairs(gal)),
        "japan_pairs.csv": list(japan(pacific, groups)),
    }
