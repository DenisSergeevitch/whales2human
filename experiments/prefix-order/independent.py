"""Independent decimal and rational audit of the S01 extension in plan.md.

Adapted from the earlier local within-turn checker. No shared analysis imports.
Run python3 -IB independent.py INPUT OUTPUT. Keep generated IDs private.
"""
import csv
import hashlib
import sys
from collections import defaultdict
from datetime import datetime
from decimal import Decimal as D
from fractions import Fraction
from itertools import combinations
from math import log2
from pathlib import Path
from statistics import fmean, median

import openpyxl

HASHES = {
    "old": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "codamd": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "focal": "2033d4a9eb7a008ce369b613d637b365f704a9b4295db989204623f019d90f22",
}
FLAGS = dict(sw061b=26830, sw078a=35600, sw085a=34260, sw090b=32485,
             sw106a=30655, sw106b=32175, sw114b=23390, sw119a=33470, sw119b=31620)
MS = D("0.001")


def source(folder, name):
    path = folder / (name + ".csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Unexpected release of {name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def day(s):
    raw = s["Date"].replace("מרץ", "03").replace("מאי", "05").replace("/", "-")
    return datetime.strptime(raw, "%d-%m-%Y").date()


def history(folder):
    sheet = folder / "s82.xlsx"
    assert hashlib.sha256(sheet.read_bytes()).hexdigest() == (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    wb = openpyxl.load_workbook(sheet, read_only=True, data_only=True)
    rows = wb["allcodas"].iter_rows(max_col=62, values_only=True)
    hdr = next(rows)
    ledger = {}
    for values in rows:
        if values[0] is None:
            assert values[hdr.index("TsTo")] is None
            continue
        key = str(values[0])
        assert key not in ledger
        ledger[key] = dict(zip(hdr, values))
    wb.close()
    s01 = source(folder, "old")
    catalog = {r["codaNUM2018"]: r for r in s01}
    assert len(catalog) == len(s01)
    alphabet = sorted({r["CodaType"] for r in s01 if "NOISE" not in r["CodaType"]})
    assert len(alphabet) == 25
    units, copies, named = defaultdict(set), defaultdict(list), {}
    for k, s in enumerate(s01[:4930], 1):
        key = s["codaNUM2018"]
        who, unit, n = s["IDN"], s["Unit"], int(s["nClicks"])
        w = ledger[key]
        assert int(key) == k and w["Date"].date() == day(s) and w["REC"]
        assert 2005 <= day(s).year <= 2012 and (who, unit, n) == (str(w["IDN"]), w["Unit"], w["nClicks"])
        gaps = tuple(round(D(s[f"ICI{j}"]) * 10**6) for j in range(1, n))
        assert gaps[0] == round(w["ICI1"] * 10**6) > 0
        if who.isdigit() and len(who) == 4 and who not in {"0000", "9999"}:
            units[who].add(unit)
            named[key] = s
            if n >= 4:
                copies[day(s), gaps].append(key)
    assert all(len(u) == 1 for u in units.values())
    duplicate = {q for ids in copies.values() if len({named[i]["IDN"] for i in ids}) > 1 for q in ids}
    early = {k: s for k, s in named.items() if k not in duplicate and s["CodaType"] in alphabet}
    print("Earlier known, conflicting, clean non-noise", len(named), len(duplicate), len(early))
    return catalog, ledger, alphabet, early


def reconstruct(folder, catalog, ledger, alphabet):
    # Rebuild all ordering, including marks that must never be bridged.
    ref = defaultdict(list)
    for s in source(folder, "s01"):
        tag = s["REC"][:6]
        shift = D("7446.3355") if tag == "sw133a" else 0
        ref[tag].append((D(s["TsTo"]) - shift, s["REC"], s["Whale"], int(s["nClicks"])))
    for seq in ref.values():
        seq.sort()

    md = {s["codanum"]: s for s in source(folder, "codamd")}
    pairs = {(s["prevcodanum"], s["codanum"], s["whale"]): D(s["deltasec"])
             for s in source(folder, "focal")}
    assert len(md) == 1375 and len(pairs) == 1097
    marks = {s["codaNUM2018"]: s for s in source(folder, "retag")}
    assert len(marks) == 3933 and len({s["guy_coda_type"] for s in marks.values()}) == 23
    per_tag, by_day = defaultdict(list), defaultdict(list)
    identities, names = defaultdict(set), defaultdict(set)
    eligible = set()
    for i, r in marks.items():
        date = r["day"] = day(r)
        tag, name, who = r["Tag"], r["Name"], r["IDN"]
        assert date.timetuple().tm_yday == int(tag[2:5]) and r["REC"].startswith(tag)
        per_tag[tag].append(i)
        t = r["t"] = D(r["TsTo"])
        n = int(r["nClicks"])
        gaps = r["gaps"] = tuple(D(r[f"ICI{j}"] or 0) for j in range(1, min(n, 41)))
        good = 3 <= n <= 41 and min(gaps) > 0 and abs(sum(gaps) - D(r["Duration"])) <= MS
        r["end"] = t + (sum(gaps) if good else 10)
        if r["Focal"] != "1.0":
            continue
        by_day[date, n].append(i)
        identities[tag].add(who)
        names[who].add(name)
        if not good or not r["Bout"] or r["Whale"] != "1" or who in {"", "0", "9999"} or name in {"", "UNID"}:
            continue
        if date.isoformat() == "2014-04-29" or r["end"] >= FLAGS.get(tag, 10**9) - 30:
            continue
        if i not in md or md[i]["focal"] != "True" or md[i]["whale"] != name:
            continue
        if abs(D(md[i]["Duration"]) - D(r["Duration"])) > MS:
            continue
        ipis = [D(r[f"IPI{j}"] or 0) for j in range(1, min(n, 40) + 1)]
        ipis = [v for v in ipis if 0 < v < 65535]
        if len(ipis) < 3:
            continue
        r["pulse"] = median(ipis)
        hits = [k for k, (onset, rec, role, count) in enumerate(ref[tag])
                if abs(onset - t) <= MS and role == "1" and count == n
                and (rec == r["REC"] or (r["REC"] == "sw061b00" and rec in
                                         ("sw061b002", "sw061b003", "sw061b004")))]
        if len(hits) == 1:
            r["index"], = hits
            r["full"] = ref[tag][hits[0]][1]
            eligible.add(i)
    assert all(len(x) == 1 for x in (*identities.values(), *names.values()))
    for group in by_day.values():
        for a, b in combinations(group, 2):
            x, y = marks[a], marks[b]
            if x["Tag"] != y["Tag"] and all(abs(u - v) <= 2 * MS for u, v in zip(x["gaps"], y["gaps"])):
                eligible.difference_update((a, b))
    eligible.difference_update("7565 7656 7567 7658 7568 7659 8525 8619 8527 8621".split())
    for group in per_tag.values():
        group.sort(key=lambda i: marks[i]["t"])
        for a, b in combinations(group, 2):
            if marks[a]["end"] >= marks[b]["t"]:
                eligible.difference_update((a, b))

    extra = [(w["Tag"], D(str(w["TsTo"]))) for k, w in ledger.items()
             if k not in marks and w["TsTo"] is not None and w["Tag"]]
    print("Screened before type join", len(eligible), "shortened", sum(marks[i]["REC"] == "sw061b00" for i in eligible))
    for k in list(eligible):
        r, w = marks[k], ledger[k]
        assert (w["Tag"], w["Name"], str(w["IDN"]), w["Unit"]) == (r["Tag"], r["Name"], r["IDN"], r["Unit"])
        assert w["Date"].date() == r["day"] and w["Focal"] == w["Whale"] == 1
        assert w["nClicks"] == int(r["nClicks"]) and w["Coda"] == int(r["Coda"])
        assert abs(D(str(w["TsTo"])) - r["t"]) <= MS
        s = catalog.get(k)
        if not (s and s["CodaType"] in alphabet and day(s) == r["day"]
                and all(s[f] == r[f] for f in ("Unit", "IDN", "nClicks"))
                and abs(D(s["ICI1"]) - r["gaps"][0]) <= MS):
            eligible.remove(k)
            continue
        r["CodaType"] = s["CodaType"]
    edges = {}
    for group in per_tag.values():
        for a, b in zip(group, group[1:]):
            if a not in eligible or b not in eligible:
                continue
            x, y = marks[a], marks[b]
            g = y["t"] - x["end"]
            if not (0 < g <= 3 and x["index"] + 1 == y["index"]
                    and abs(x["pulse"] - y["pulse"]) <= D(".10")
                    and int(x["Coda"]) + 1 == int(y["Coda"])
                    and all(x[f] == y[f] for f in ("full", "Bout", "IDN", "day"))):
                continue
            if any(tag == x["Tag"] and x["t"] <= t <= y["end"] for tag, t in extra):
                continue
            other = pairs.get((a, b, y["Name"]), D(-100))
            edges[b] = (a, g, abs(other - g) <= 2 * MS)
    print("Kept", len(eligible), "labels changed from S19A",
          sum(marks[k]["CodaType"] != marks[k]["guy_coda_type"] for k in eligible))
    return {k: marks[k] for k in sorted(eligible, key=int)}, edges


def losses(marks, edges, early, alphabet, strict, pooled):
    links = {b: (a, (g > 1) + (g > 2)) for b, (a, g, ok) in edges.items() if ok or not strict}
    context = {b: (marks[a]["CodaType"], band, a in links) for b, (a, band) in links.items()}
    for b, (a, band) in sorted(links.items(), key=lambda item: (marks[item[0]]["day"], int(item[0]))):
        w = marks[b]
        history = [r["CodaType"] for r in early.values() if r["IDN"] == w["IDN"] and r["Unit"] == w["Unit"]]
        past = [k for k, r in marks.items() if r["day"] < w["day"] and r["IDN"] == w["IDN"]]
        history.extend(marks[k]["CodaType"] for k in past)
        if not history:
            continue
        old, new = context[b][0], w["CodaType"]
        donors = [k for k in links if marks[k]["day"] < w["day"] and (pooled or k in past)]
        cells = [[k for k in donors if context[k][:n] == context[b][:n]] for n in range(4)]
        _, one, gap, pos = cells
        equal = sum(marks[k]["CodaType"] == context[k][0] for k in donors)
        repeat = Fraction(2 * equal + 1, 2 * len(donors) + 2)

        def prior(t):
            return Fraction(2 * history.count(t) + 1, 2 * len(history) + len(alphabet))

        def probs(t):
            def update(ids, base, weight=None):
                if not ids:
                    return base
                weight = len(ids) if weight is None else weight
                rate = Fraction(sum(marks[k]["CodaType"] == t for k in ids), len(ids))
                return (weight * rate + 4 * base) / (weight + 4)
            pa = prior(t)
            pb = update(one, pa)
            pr = repeat if t == old else (1 - repeat) * pa / (1 - prior(old))
            pg = update(gap, pb)
            pp = update(pos, pb) if pos else pg
            pm = update(gap, pb, len(pos)) if pos else pg
            return dict(A=pa, B=pb, D=update(donors, pa), R=pr if donors else pa, G=pg, P=pp, M=pm)

        matrix = {t: probs(t) for t in alphabet}
        row = dict(date=w["day"], wearer=w["Name"], previous=a, target=b,
                   old=old, observed=new, switch=int(old != new), n=len(history),
                   donors=len(donors), prior_type=len(one), prior_gap=len(gap), prior_position=len(pos))
        for model, q in matrix[new].items():
            assert sum(p[model] for p in matrix.values()) == 1
            row[model] = -log2(q)
            row["miss_" + model] = int(max(alphabet, key=lambda v: matrix[v][model]) != new)
            row["conditional_" + model] = -log2(q / (1 - matrix[old][model])) if old != new else None
        yield row


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def check(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    catalog, ledger, alphabet, early = history(folder)
    marks, edges = reconstruct(folder, catalog, ledger, alphabet)
    write(out / "private_ids.csv", [dict(key=k, category=s["CodaType"], kind="early" if k in early else "timed",
                                         previous=edges[k][0] if k in edges else None,
                                         supported=int(edges[k][2]) if k in edges else None)
                                    for k, s in {**early, **marks}.items()])
    totals = []
    for panel in ["timed", "extended", "strict"]:
        strict = panel == "strict"
        links = {b: a for b, (a, _, support) in edges.items() if support or not strict}
        print(panel, "runs", sum(a not in links for a in links.values()), "edges", len(links),
              "switches", sum(marks[a]["CodaType"] != marks[b]["CodaType"] for b, a in links.items()))
        for pooled in [False, True]:
            rows = list(losses(marks, edges, {} if panel == "timed" else early, alphabet, strict, pooled))
            method = "pooled" if pooled else "personal"
            write(out / f"private_{panel}_{method}.csv", rows)
            for date in sorted({r["date"] for r in rows}):
                group = [r for r in rows if r["date"] == date]
                switches = [r for r in group if r["switch"]]
                for suffix, data in (("all", group), ("switches", switches), ("conditional", switches)):
                    prefix = "conditional_" if suffix == "conditional" else ""
                    avg = {m: fmean(r[prefix + m] for r in data) if data else None for m in "ABDRGPM"}
                    totals.append(dict(panel=panel, method=method, date=date, sample=suffix, n=len(data), **avg))
                    if suffix == "all":
                        print(method, date, len(group), len(switches), *(f"{k}={v:.6f}" for k, v in avg.items()))
    write(out / "days.csv", totals)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
