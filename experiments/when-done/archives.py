"""Unchanged estimator on the post-2018 Caribbean and Mediterranean catalogues.
Assign no caller/receiver labels to these rows. Read only the pinned data files.
"""

from __future__ import annotations
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, datetime
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from endpoint import Estimate, Integral, U, CAP, inputs, evaluate, floor_loss

BOOK = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
MED = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
# Published exclusion IDs, not observations. #3340, 3dc8741d1156e2afa3e551c01db761d65c5b0955.
SECOND = {
    *range(135, 149),
    278,
    279,
    1029,
    1030,
    *range(1032, 1039),
    2976,
    3090,
    3091,
    3092,
    3095,
    3096,
    5917,
    6101,
}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def parse_sheet(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == BOOK
    with ZipFile(path) as z:
        assert sum(x.file_size for x in z.infolist()) < 70000000
        books = ET.fromstring(z.read("xl/workbook.xml"))
        assert books.find(NS + "sheets")[1].get("name") == "FULL"
        texts = [
            "".join(s.text or "" for s in i.iter(NS + "t"))
            for i in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        with z.open("xl/worksheets/sheet2.xml") as f:
            header = None
            for _, r in ET.iterparse(f):
                if r.tag != NS + "row":
                    continue
                vals = {}
                for c in r.iterfind(NS + "c"):
                    k = c.get("r").rstrip("0123456789")
                    v = c.findtext(NS + "v")
                    vals[k] = texts[int(v)] if c.get("t") == "s" else v
                r.clear()
                if header is None:
                    header = vals
                    assert header["G"] == "Year" and header["O"] == "ICI1"
                elif vals.get("G") in ("2019", "2020"):
                    yield {key: vals.get(i) for i, key in header.items()}


def gaps(r, n, maximum):
    if not 3 <= n <= maximum + 1:
        return None
    vals = [Decimal(r.get("ICI" + str(i)) or "0") for i in range(1, maximum + 1)]
    if any(v <= 0 for v in vals[: n - 1]) or any(v != 0 for v in vals[n - 1 :]):
        return None
    # Source Excel strings occasionally exceed 22 decimal places.
    return tuple(round(Fraction(v) * U) for v in vals[: n - 1])


def extra(root):
    stats = Counter()
    seen = set()
    groups = defaultdict(list)
    for r in parse_sheet(root / "S28V" / "rsos211737_si_002.xlsx"):
        stats["S28V.rows"] += 1
        g = gaps(r, int(r["NumClicks"]), 40)
        if not g:
            stats["S28V.bad_length_or_gaps"] += 1
            continue
        try:
            day = date(*(int(r[k]) for k in ("Year", "Month", "Day"))).isoformat()
        except (ValueError, TypeError):
            stats["S28V.bad_date"] += 1
            continue
        ident = (r["LocName"], day, g)
        if ident in seen:
            stats["S28V.repeat"] += 1
            continue
        seen.add(ident)
        groups["S28V"].append((day, g, 0))
    path = root / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv"
    assert len(SECOND) == 33 and hashlib.sha256(path.read_bytes()).hexdigest() == MED
    seen.clear()
    found = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["S782M.rows"] += 1
            codanum = int(r["codanum"])
            if codanum in SECOND:
                found.add(codanum)
                stats["S782M.repeat"] += 1
                continue
            if r["codacontam"] != "clean":
                stats["S782M.other_quality"] += 1
                continue
            n = int(r["nclicks"])
            g = gaps(r, n, 9)
            if not g:
                stats["S782M.bad_length_or_gaps"] += 1
                continue
            day = datetime.strptime(r["date"], "%m/%d/%Y").date().isoformat()
            loc = r["loc"]
            ident = (loc, day, g)
            if ident in seen:
                stats["S782M.further_repeat"] += 1
                continue
            seen.add(ident)
            for key in ["S782M", "S782M." + loc] + (["S782M.lt10"] if n < 10 else []):
                groups[key].append((day, g, 0))
    assert found == SECOND
    return groups, stats


def decompose(rows, model):
    """Two oracle floors and an independent sum of excess risks by rank."""
    last = np.zeros(CAP, dtype=int)
    gaps = [[] for _ in range(CAP)]
    for _day, g, edge in rows:
        if edge or len(g) < 2:
            continue
        last[min(CAP, len(g) + 1) - 1] += 1
        for i, d in enumerate(g[2:], 3):
            gaps[min(CAP, i) - 1].append(d)
    n = int(sum(last))
    loss = evaluate(rows, model, 3, U, False, True)
    assert loss["rows"] == n
    star = 0.0
    for end_count, h in zip(last, gaps):
        if end_count and h:
            star += (
                end_count
                / n
                * floor_loss(int(end_count), np.sort([min(x / U, 1) * 1000 for x in h]))
            )
    # At every cell, weight squared probability deviations by exposure.
    knots = sorted(set(model.knots) | {v for h in gaps for v in h if v < U})
    w = np.array([(y - x) / U * 1000 / n for x, y in zip(knots, knots[1:])])
    alive = np.array(
        [
            len(v)
            - np.searchsorted(
                np.array(sorted(v), dtype=object),
                np.array(knots[:-1], dtype=object),
                side="right",
            )
            for v in gaps
        ]
    )
    total = last[:, None] + alive
    truth = last[:, None] / np.maximum(1, total)
    pooled = n / (n + np.sum(alive, axis=0))
    pfit = np.vstack(
        [
            model.fits[k][1][
                np.searchsorted(
                    np.array(model.knots, dtype=object),
                    np.array(knots[:-1], dtype=object),
                    side="right",
                )
                - 1,
                0,
            ]
            ** 0.5
            for k in range(1, CAP + 1)
        ]
    )
    information = float(np.sum(total * (truth - pooled) ** 2, axis=0) @ w)
    mismatch = float(np.sum(total * (truth - pfit) ** 2, axis=0) @ w)
    assert abs(star + information - loss["oracle"]) < 1e-8
    assert abs(star + mismatch - loss["count"]) < 1e-8
    assert abs(information - mismatch - loss["gap"]) < 1e-8
    return dict(
        **loss, oracle_rank=float(star), information=information, mismatch=mismatch
    )


def run(root, path, save=None):
    original = inputs(path)
    model = Integral(Estimate(g for d, g, z in original.pop("S19A")))
    extra_groups, flow = extra(root)
    if save:
        with save.open("x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["domain", "day", "edge", "ticks"])
            for domain, group in extra_groups.items():
                for d, g, e in group:
                    writer.writerow([domain, d, e, " ".join(map(str, g))])
    return dict(
        input_counts=flow,
        domains={
            k: decompose(v, model) for k, v in {**original, **extra_groups}.items()
        },
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("data", type=Path)
    ap.add_argument("gaps", type=Path)
    ap.add_argument("--local-cache", type=Path)
    args = ap.parse_args()
    print(
        json.dumps(
            run(args.data, args.gaps, args.local_cache), indent=2, allow_nan=False
        )
    )
