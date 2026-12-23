"""Reconcile S01, S82R, S19A and S06. Do not equate annotation roles with known listeners."""

from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from itertools import combinations
from math import floor
from statistics import median

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat

from collect import base, require

# Seconds from upstream experiments/dive.py (W02) at 9fd51e07.
RELEASE = {
    "sw061b": 26830,
    "sw078a": 35600,
    "sw085a": 34260,
    "sw090b": 32485,
    "sw106a": 30655,
    "sw106b": 32175,
    "sw114b": 23390,
    "sw119a": 33470,
    "sw119b": 31620,
}


def grouped(rows, field):
    out = defaultdict(list)
    for r in rows:
        out[r[field]].append(r)
    return out


def decimal(value):
    return Decimal(str(value))


def key(r):
    n = int(r["nClicks"])
    if n > 41:
        return None
    return (r["REC"], decimal(r["TsTo"]), n, tuple(decimal(r[f"ICI{i}"] or 0) for i in range(1, n)))


def workbook(root):
    wb = load_workbook(root / "ship.xlsx", read_only=True, data_only=True)
    records = {}
    historical = {}
    ais = {}
    for sheet in ("allcodas", "codaswithouturn"):
        it = wb[sheet].values
        header = next(it)
        for line, values in enumerate(it, 2):
            r = dict(zip(header, values))
            if (
                sheet == "allcodas"
                and isinstance(r["Date"], datetime)
                and r["codaNUM2018"] is not None
            ):
                ident = r["codaNUM2018"]
                require(ident not in historical, "Repeated historical key")
                r["line"] = line
                historical[ident] = r
            if (
                not isinstance(r["REC"], str)
                or not r["REC"].startswith("sw")
                or not isinstance(r["Date"], datetime)
            ):
                continue
            ident = r["codaNUM2018"]
            if sheet == "allcodas":
                require(ident not in records, "Repeated ship key")
                r["line"] = line
                records[ident] = r
            elif r["AIS_Data"] in (0, 1):
                q = records[ident]
                require(
                    ident not in ais
                    and q["URN"] == 0
                    and q["Focal"] == 1
                    and key(r) == key(q)
                    and r["Date"] == q["Date"],
                    "AIS crosswalk",
                )
                ais[ident] = r["AIS_Data"]
    wb.close()
    require(len(ais) == 743, "Unexpected AIS support")
    return records, ais, historical


def cross_views(events):
    """Conservative all-candidate flags across tags on the same calendar day."""
    for event in events:
        flag = 0 if event["gaps"] else None
        event.update(view_risk=flag, dual_credit=flag)
    grouped_events = defaultdict(list)
    for e in events:
        if e["gaps"]:
            grouped_events[e["date"], len(e["gaps"])].append(e)
    for group in grouped_events.values():
        for a, b in combinations(group, 2):
            if a["tag"] == b["tag"]:
                continue
            if all(
                abs(x - y) < Decimal("0.002") for x, y in zip(a["gaps"], b["gaps"], strict=True)
            ):
                a["view_risk"] = b["view_risk"] = 1
                if a["focal"] == b["focal"] == 1:
                    a["dual_credit"] = b["dual_credit"] = 1


def sources(root):
    records, ais, historical = workbook(root)
    by_tag = grouped(records.values(), "Tag")
    dates = {}
    for tag, group in by_tag.items():
        (d,) = {r["Date"].date() for r in group}
        require(int(tag[2:5]) == d.timetuple().tm_yday, "Contradictory tag day")
        dates[tag] = d.isoformat()
    retag = []
    for i, r in enumerate(base.read(root / "retag.csv"), 2):
        ident = int(r["codaNUM2018"])
        q = records[ident]
        label = None if not r["Focal"] else int(float(r["Focal"]))
        require(
            q["Tag"] == r["Tag"]
            and r["REC"] == q["REC"]
            and int(r["nClicks"]) == q["nClicks"]
            and abs(float(r["TsTo"]) - q["TsTo"]) < 1e-8
            and q["Focal"] == label,
            "Inconsistent retag key",
        )
        require(
            all(
                abs(float(r[f"ICI{j}"] or 0) - (q[f"ICI{j}"] or 0)) < 1e-8
                for j in range(1, min(41, q["nClicks"]))
            ),
            "Clock or gap discrepancy",
        )
        k = key(r)
        retag.append(
            {
                "row": i,
                "rec": r["REC"],
                "tag": r["Tag"],
                "date": dates[r["Tag"]],
                "focal": label,
                "time": decimal(r["TsTo"]),
                "gaps": k[3] if k else None,
                "ship_row": q["line"],
                "id": ident,
                "urn": q["URN"] if q["URN"] in (0, 1) else None,
                "ais": ais.get(ident),
            }
        )
    ret_by_id = {e["id"]: e for e in retag}
    require(len(ret_by_id) == len(retag) == 3933, "S19A key collision")
    cross_views(retag)
    exact = {}
    for ident, q in records.items():
        if q["Focal"] == 1 and q["URN"] in (0, 1) and q["nClicks"] <= 29:
            k = key(q)
            require(k not in exact, "Ambiguous S82R key")
            exact[k] = q
    s01 = []
    seen = set()
    for i, r in enumerate(base.read(root / "dialogues.csv"), 2):
        k = key(r)
        rec, t, _, gaps = k
        require(k not in seen and (not gaps or min(gaps) > 0), "Ambiguous S01 key")
        seen.add(k)
        focal = int(r["Whale"] == "1")
        q = exact.get(k) if focal else None
        ident = q["codaNUM2018"] if q else None
        tag = rec[:6]
        ret = ret_by_id.get(ident)
        e = {
            "row": i,
            "rec": rec,
            "tag": tag,
            "date": dates[tag],
            "role": r["Whale"],
            "focal": focal,
            "time": t,
            "gaps": gaps,
            "single_click": int(not gaps),
            "duration_flag": int(abs(sum(gaps) - decimal(r["Duration"])) > Decimal(".001")),
            "ship_row": q["line"] if q else None,
            "retag_row": ret["row"] if ret else None,
            "retag_risk": ret["dual_credit"] if ret else None,
            "urn": q["URN"] if q else None,
            "ais": ais.get(ident),
        }
        if q:
            require(tag == q["Tag"] and (not ret or ret["focal"] == 1), "Cross-source tag")
        s01.append(e)
    require(len({e["ship_row"] for e in s01 if e["ship_row"]}) == 1083, "S01 match count")
    cross_views(s01)
    return s01, retag, by_tag, historical


def motion(root, names, events):
    """Trailing windows only. The sensor is on the wearer regardless of the role code."""
    lookup = {"sw" + f[5:9]: f for f in names}
    require(len(lookup) == 23, "Missing tag")
    for tag, group in grouped(events, "tag").items():
        fname = lookup[tag]
        require(all(e["date"][2:4] == fname[2:4] for e in group), "Tag filename year")
        data = loadmat(
            root / fname, squeeze_me=True, variable_names=["p", "fs", "pitch", "roll", "head", "A"]
        )
        rate = float(data["fs"])
        require(rate in (10, 12.5), "Unexpected sampling rate")
        n = len(data["p"])
        require(
            all(data[k].shape == (n,) for k in ("p", "pitch", "roll", "head"))
            and data["A"].shape == (n, 3),
            "S06 dimensions",
        )
        for e in group:
            e["fs"] = rate
            state = "ok"
            if tag == "sw133a" and "role" in e:
                state = "clock"
            elif e["time"] >= RELEASE.get(tag, 10**9) - 30:
                state = "release"
            tick = floor(10 * e["time"])
            start = tick - 64
            indices = np.floor(np.arange(start, tick + 1) * rate / 10).astype(int)
            if state == "ok" and (indices[0] < 1 or indices[-1] >= n):
                state = "outside"
            e["motion"] = state
            e.update(
                depth_m=None,
                vertical_ms=None,
                pitch_deg=None,
                roll_abs_deg=None,
                heading_change_deg=None,
                accel_norm_sd=None,
            )
            if state != "ok":
                continue
            pressure = data["p"][indices]
            pitch = data["pitch"][indices]
            roll = data["roll"][indices]
            head = data["head"][indices]
            accel = data["A"][indices]
            if not all(np.isfinite(v).all() for v in (pressure, pitch, roll, head, accel)):
                e["motion"] = "missing"
                continue
            # At t=0, t=-1 and t=-6 in the 10 Hz grid. W02/T-207 pre-call convention.
            e["depth_m"] = float(np.median(pressure[-5:]))
            e["vertical_ms"] = float(np.median(pressure[-15:-10]) - np.median(pressure[:5])) / 5
            hist = slice(-60, -10)
            e["pitch_deg"] = np.degrees(np.median(pitch[hist]))
            e["roll_abs_deg"] = np.degrees(np.median(abs(roll[hist])))
            e["heading_change_deg"] = np.degrees(
                (head[-11] - head[-61] + np.pi) % (2 * np.pi) - np.pi
            )
            e["accel_norm_sd"] = np.std(np.linalg.norm(accel[hist], axis=1))


def noise_only(root):
    s01, retag, _, historical = sources(root)
    _, links = link_history(root, historical, s01, retag)
    return {
        "historical_links.csv": links,
        **{
            name: [
                {
                    k: r[k]
                    for k in (
                        "row",
                        "tag",
                        "date",
                        "focal",
                        "ship_row",
                        "urn",
                        "ais",
                        "view_risk",
                        "dual_credit",
                    )
                }
                for r in values
            ]
            for name, values in [("dialogue_noise.csv", s01), ("retag_noise.csv", retag)]
        },
    }


def movements(events):
    for e in events:
        yield {
            k: e[k]
            for k in (
                "row",
                "motion",
                "depth_m",
                "vertical_ms",
                "pitch_deg",
                "roll_abs_deg",
                "heading_change_deg",
                "accel_norm_sd",
            )
        }


def adjacent(s01):
    """Relative summaries for neighboring annotations in the same REC, never silence labels."""
    for group in grouped(s01, "rec").values():
        starts = Counter(e["time"] for e in group)
        ordered = sorted(group, key=lambda e: e["time"])
        for j, e in enumerate(ordered):
            prior = [r for r in ordered[:j] if 0 < e["time"] - r["time"] <= 5]
            e["last5_marks"] = len(prior)
            e["last5_other"] = sum(r["role"] != e["role"] for r in prior)
            for step, pref in [(-1, "prev"), (1, "next")]:
                other = ordered[j + step] if 0 <= j + step < len(ordered) else None
                gap = None
                if starts[e["time"]] > 1 or (other and starts[other["time"]] > 1):
                    relation = "tie"
                elif not other:
                    relation = "edge"
                else:
                    relation = "same" if other["role"] == e["role"] else "other"
                    first, last = (other, e) if step < 0 else (e, other)
                    if not first["duration_flag"]:
                        gap = float(last["time"] - first["time"] - sum(first["gaps"]))
                e[pref + "_role"] = relation
                e[pref + "_gap_s"] = gap


def context(events):
    for e in events:
        yield {
            k: e[k]
            for k in (
                "row",
                "tag",
                "ship_row",
                "retag_row",
                "view_risk",
                "dual_credit",
                "retag_risk",
                "single_click",
                "duration_flag",
                "last5_marks",
                "last5_other",
                "prev_role",
                "prev_gap_s",
                "next_role",
                "next_gap_s",
            )
        }


def support(group):
    counts = Counter(r["urn"] for r in group)
    return {
        "marks": len(group),
        "focal": sum(r["focal"] == 1 for r in group),
        "noise_0": counts[0],
        "noise_1": counts[1],
        "no_label": counts[None],
        "ais_0": sum(r["ais"] == 0 for r in group),
        "ais_1": sum(r["ais"] == 1 for r in group),
        "motion_ok": sum(r["motion"] == "ok" for r in group),
        "noise_motion": sum(r["urn"] is not None and r["motion"] == "ok" for r in group),
        "dual_credit": sum(r["dual_credit"] == 1 for r in group),
    }


def deployments(s01, retag, by_tag):
    original = grouped(s01, "tag")
    wearers = {}
    for tag, other in sorted(grouped(retag, "tag").items()):
        group = original[tag]
        (unit,) = {r["Unit"] for r in by_tag[tag]}
        (name,) = {r["Name"] for r in by_tag[tag]}
        # Identifies repeated source labels, not validated biological identities.
        wearer = None if name in (None, "UNID") else wearers.setdefault(name, len(wearers) + 1)
        row = {
            "tag": tag,
            "date": other[0]["date"],
            "unit": None if unit == "ZZZ" else unit,
            "wearer_code": wearer,
            "sensor_hz": other[0]["fs"],
            "records": len(grouped(group, "rec")),
        }
        row.update(support(group))
        row.update({"s19_" + k: v for k, v in support(other).items()})
        yield row


def segments(events):
    for rec, group in sorted(grouped(events, "rec").items()):
        yield {
            "first_row": min(e["row"] for e in group),
            "tag": group[0]["tag"],
            "date": group[0]["date"],
            "roles": len({r["role"] for r in group}),
            **support(group),
        }


def link_history(root, workbook_rows, s01, retag):
    """Report source overlap and disagreements before using common row IDs."""
    by_dialogue = {e["ship_row"]: e["row"] for e in s01 if e["ship_row"]}
    by_retag = {e["ship_row"]: e for e in retag}
    records, links = defaultdict(list), []
    for i, r in enumerate(base.read(root / "dominica.csv"), 2):
        day = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        q = workbook_rows[int(r["codaNUM2018"])]
        require(
            day == q["Date"].date()
            and str(q["IDN"]) == r["IDN"]
            and q["Unit"] == r["Unit"]
            and q["REC"],
            "Historical identifier mismatch",
        )
        n = int(r["nClicks"])
        same = n == q["nClicks"] and all(
            abs(decimal(r[f"ICI{j}"] or 0) - decimal(q[f"ICI{j}"] or 0)) <= Decimal("0.000001")
            for j in range(1, n)
        )
        reference = q["line"]
        e = by_retag.get(reference) if same else None
        link = {
            "row": i,
            "ship_row": reference,
            "vector_ok": int(same),
            "dialogue_row": by_dialogue.get(reference) if same else None,
            "retag_row": e["row"] if e else None,
            "urn": e["urn"] if e else None,
            "ais": e["ais"] if e else None,
        }
        links.append(link)
        records[day, r["Unit"], q["REC"]].append(link)
    require(len({e["ship_row"] for e in links}) == len(links) == 8719, "History keys")
    summaries = []
    for (day, unit, _), rows in sorted(records.items()):
        first = min(r["row"] for r in rows)
        for link in rows:
            link["record_first_row"] = first
        summaries.append(
            {
                "first_row": first,
                "date": day,
                "unit": unit if unit != "ZZZ" else None,
                "marks": len(rows),
                "vector_conflicts": sum(1 - r["vector_ok"] for r in rows),
                "dialogue_matches": sum(bool(r["dialogue_row"]) for r in rows),
                "retag_matches": sum(bool(r["retag_row"]) for r in rows),
                "noise_0": sum(r["urn"] == 0 for r in rows),
                "noise_1": sum(r["urn"] == 1 for r in rows),
            }
        )
    return summaries, links


def history(root):
    """Separate, overlapping historical source. Collapse raw spelling variants of dates."""
    days = defaultdict(set)
    groups = defaultdict(list)
    for r in base.read(root / "dominica.csv"):
        d = datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
        unit = r["Unit"] if r["Unit"] != "ZZZ" else ""
        groups[d, unit].append(r)
        if unit:
            days[d].add(unit)
    seen = defaultdict(list)
    earlier_codes = defaultdict(set)
    for (day, unit), rows in sorted(groups.items()):
        (clan,) = {r["Clan"] for r in rows}
        prev = seen[unit]
        codes = [
            r["IDN"]
            for r in rows
            if r["IDN"].isdigit() and len(r["IDN"]) == 4 and r["IDN"] not in ("0000", "9999")
        ]
        repeated = set(codes) & earlier_codes[unit]
        yield {
            "date": day,
            "unit": unit,
            "clan": clan,
            "codas": len(rows),
            "named_units_on_date": len(days[day]) or None,
            "candidate_marks": len(codes),
            "candidate_codes": len(set(codes)),
            "codes_seen_earlier": len(repeated) if codes else None,
            "earlier_dates_with_unit": len(prev) if unit else None,
            "unit_gap_days": (day - prev[-1]).days if unit and prev else None,
            "median_first_gap_s": median([float(r["ICI1"]) for r in rows]),
            "three_click": sum(int(r["nClicks"]) == 3 for r in rows),
            "five_click": sum(int(r["nClicks"]) == 5 for r in rows),
        }
        if unit:
            prev.append(day)
            earlier_codes[unit].update(codes)


def merged(events):
    """For local replay only, source data licenses remain in effect."""
    return [
        {
            k: e[k]
            for k in (
                "row",
                "tag",
                "date",
                "focal",
                "ship_row",
                "urn",
                "ais",
                "view_risk",
                "dual_credit",
                "motion",
                "depth_m",
                "vertical_ms",
                "pitch_deg",
                "roll_abs_deg",
                "heading_change_deg",
                "accel_norm_sd",
            )
        }
        for e in events
    ]


def build(root, names):
    s01, retag, by_tag, historical = sources(root)
    summaries, links = link_history(root, historical, s01, retag)
    motion(root, names, s01 + retag)
    adjacent(s01)
    return {
        "deployments.csv": list(deployments(s01, retag, by_tag)),
        "recordings.csv": list(segments(s01)),
        "dialogue_context.csv": list(context(s01)),
        "dialogue_motion.csv": list(movements(s01)),
        "retag_context.csv": [
            {
                "row": e["row"],
                "tag": e["tag"],
                "ship_row": e["ship_row"],
                "view_risk": e["view_risk"],
                "dual_credit": e["dual_credit"],
                "motion": e["motion"],
                "depth_m": e["depth_m"],
                "vertical_ms": e["vertical_ms"],
                "pitch_deg": e["pitch_deg"],
                "roll_abs_deg": e["roll_abs_deg"],
                "heading_change_deg": e["heading_change_deg"],
                "accel_norm_sd": e["accel_norm_sd"],
            }
            for e in retag
        ],
        "unit_days.csv": list(history(root)),
        "historical_recordings.csv": summaries,
    }, {
        "dialogue_join.csv": merged(s01),
        "retag_join.csv": merged(retag),
        "historical_links.csv": links,
    }
