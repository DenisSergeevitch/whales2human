#!/usr/bin/env python3
"""Blind audit of recording-matched companion support in S01 + S82R.

Never computes real coda-form distances against real companion sets.
Verifies pinned SHA-256 hashes for DominicaCodas.csv (S01) and Results.xlsx (S82R),
applies exact eligibility and cross-ID duplicate exclusions, and counts both
per-group movable dates and synchronized whole-date permutation blocks.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import pathlib
import sys
from collections import Counter, defaultdict
from datetime import date, datetime

S01_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
S82R_SHA256 = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def audit_rows(records: list[tuple[str, str, str, int, date, str, int, tuple[int, ...]]]) -> dict:
    """Apply eligibility, duplicate exclusion, and permutation-block counting."""
    units: dict[str, set[str]] = defaultdict(set)
    marks: dict[tuple[date, tuple[int, ...]], list[tuple[int, str]]] = defaultdict(list)
    data: list[tuple[str, str, str, int, date, str, int]] = []

    for a, u, t, n, d, r, idx, gaps in records:
        if a.isdigit() and len(a) == 4 and a != "9999":
            units[a].add(u)
        data.append((a, u, t, n, d, r, idx))
        if n >= 4:
            marks[(d, gaps)].append((idx, a))

    known = {a for a, us in units.items() if len(us) == 1}
    drop = {
        idx
        for z in marks.values()
        if len({a for _, a in z if a in known}) > 1
        for idx, a in z
        if a in known
    }
    good = [x for x in data if x[0] in known and x[-1] not in drop]

    rec_callers: dict[tuple[date, str, str], set[str]] = defaultdict(set)
    for a, u, t, n, d, r, idx in good:
        rec_callers[(d, u, r)].add(a)

    counts: dict[tuple[str, str, str, int], Counter[date]] = defaultdict(Counter)
    companions: dict[tuple[tuple[str, str, str, int], date], set[str]] = defaultdict(set)
    for a, u, t, n, d, r, idx in good:
        others = rec_callers[(d, u, r)] - {a}
        if not others or "NOISE" in t.upper() or n > 10:
            continue
        g = (a, u, t, n)
        counts[g][d] += 1
        companions[(g, d)] |= others

    G = {g: sorted(d for d, cnt in c.items() if cnt >= 3) for g, c in counts.items()}
    G = {g: ds for g, ds in G.items() if len(ds) >= 4}

    def move(g: tuple[str, str, str, int], d: date) -> bool:
        return any(
            d != q and d.year == q.year and companions[(g, d)] != companions[(g, q)]
            for q in G[g]
        )

    H = {g: [d for d in ds if move(g, d)] for g, ds in G.items()}
    H = {g: ds for g, ds in H.items() if len(ds) >= 4}

    blocks: dict[tuple[int, tuple[tuple[str, str, str, int], ...]], list[date]] = defaultdict(list)
    for d in sorted(set(itertools.chain.from_iterable(G.values()))):
        blocks[(d.year, tuple(sorted(g for g in G if d in G[g])))].append(d)

    movable_sync = {
        d
        for (_, gs), ds in blocks.items()
        for d in ds
        if any(companions[(g, d)] != companions[(g, q)] for g in gs for q in ds)
    }
    B = {g: sorted(set(ds) & movable_sync) for g, ds in G.items()}
    B = {g: ds for g, ds in B.items() if len(ds) >= 4}
    sync_perm_bound = math.prod(math.factorial(len(ds)) for ds in blocks.values()) if blocks else 1

    return {
        "data": data,
        "known": known,
        "drop": drop,
        "good": good,
        "C": counts,
        "A": companions,
        "G": G,
        "H": H,
        "B": B,
        "blocks": blocks,
        "movable_sync": movable_sync,
        "sync_perm_bound": sync_perm_bound,
        "move": move,
    }


def load_pinned_inputs(root: pathlib.Path) -> list[tuple[str, str, str, int, date, str, int, tuple[int, ...]]]:
    import openpyxl

    s_path = root / "DominicaCodas.csv"
    w_path = root / "Results.xlsx"
    if hashlib.sha256(s_path.read_bytes()).hexdigest() != S01_SHA256:
        raise ValueError(f"SHA-256 mismatch for {s_path}")
    if hashlib.sha256(w_path.read_bytes()).hexdigest() != S82R_SHA256:
        raise ValueError(f"SHA-256 mismatch for {w_path}")

    book = openpyxl.load_workbook(w_path, read_only=True, data_only=True)
    rs = book["allcodas"].values
    header = next(rs)
    records = []
    with s_path.open(encoding="utf-8-sig") as f:
        for i, row in enumerate(itertools.islice(csv.DictReader(f), 4930), 1):
            b = dict(zip(header, next(rs)))
            a = row["IDN"]
            u = row["Unit"]
            t = row["CodaType"]
            n = int(row["nClicks"])
            d = datetime.strptime(row["Date"], "%d/%m/%Y").date()
            r = b["REC"]
            assert i == int(row["codaNUM2018"]) == b["codaNUM2018"]
            assert r and n == b["nClicks"] and d == b["Date"].date() and 2005 <= d.year <= 2012
            assert u == str(b["Unit"]) and a == str(b["IDN"])
            assert round(float(row["ICI1"]) * 1e6) == round(b["ICI1"] * 1e6)
            gaps = tuple(round(float(row[f"ICI{j}"]) * 1e6) for j in range(1, n))
            assert min(gaps) > 0
            records.append((a, u, t, n, d, r, i, gaps))
    book.close()
    return records


def summarize(G: dict, C: dict) -> tuple[int, int, int, int, int]:
    dates = sorted({d for v in G.values() for d in v})
    return (
        len(G),
        len({g[0] for g in G}),
        len(dates),
        sum(map(len, G.values())),
        sum(C[g][d] for g in G for d in G[g]),
    )


def run_self_test() -> None:
    """Verify exact duplicate exclusion, within-year movability, and synchronized blocks."""
    # Construct 4 dates in 2010 for caller 1001 in Unit F, type 4D (4 clicks):
    # dates 1-2 share companion 1002, dates 3-4 share companion 1003.
    # Add one cross-ID exact-gap duplicate pair on date 1 that must be dropped.
    synth = []
    idx = 0
    for day, comp in [(1, "1002"), (2, "1002"), (3, "1003"), (4, "1003")]:
        d = date(2010, 3, day)
        rec = f"REC_{day}"
        for k in range(3):
            idx += 1
            synth.append(("1001", "F", "4D", 4, d, rec, idx, (200000 + k, 200000, 200000)))
        idx += 1
        synth.append((comp, "F", "4D", 4, d, rec, idx, (250000, 250000, 250000)))
    # Cross-ID exact duplicate on day 1 (both sides must be excluded)
    idx += 1
    synth.append(("1001", "F", "4D", 4, date(2010, 3, 1), "REC_1", idx, (300000, 300000, 300000)))
    idx += 1
    synth.append(("1002", "F", "4D", 4, date(2010, 3, 1), "REC_1", idx, (300000, 300000, 300000)))

    res = audit_rows(synth)
    assert len(res["drop"]) == 2, f"expected 2 dropped duplicates, got {len(res['drop'])}"
    assert summarize(res["G"], res["C"]) == (1, 1, 4, 4, 12)
    assert summarize(res["H"], res["C"]) == (1, 1, 4, 4, 12)
    assert len(res["movable_sync"]) == 4
    assert res["sync_perm_bound"] == 24
    print("companion_support self-test PASSED")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", nargs="?", type=pathlib.Path, help="Folder containing DominicaCodas.csv and Results.xlsx")
    parser.add_argument("--self-test", action="store_true", help="Run synthetic unit tests without external inputs")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.input_dir:
        parser.error("Provide input_dir or --self-test")

    records = load_pinned_inputs(args.input_dir)
    res = audit_rows(records)
    data, known, drop, good = res["data"], res["known"], res["drop"], res["good"]
    C, G, H, B, blocks = res["C"], res["G"], res["H"], res["B"], res["blocks"]

    print(
        "rows dates REC ID0 dropped left knownIDs",
        len(data),
        len({x[4] for x in data}),
        len({x[5] for x in data}),
        sum(x[0] == "0" for x in data),
        len(drop),
        len(good),
        len(known),
    )
    print("groups callers dates group-days calls", *summarize(G, C))
    for g, ds in sorted(G.items()):
        print(
            g,
            len(ds),
            "movable changing sets",
            sum(res["move"](g, d) for d in ds),
            "by year",
            dict(Counter(d.year for d in ds)),
        )
    print("within caller/type/year, changing sets only")
    print("groups callers dates group-days calls", *summarize(H, C))
    print("synchronized exact year + eligible group blocks", sorted(map(len, blocks.values())))
    print(
        "dates with changed label possible:",
        len(res["movable_sync"]),
        "upper bound distinct synchronized permutations",
        res["sync_perm_bound"],
    )
    print("groups callers dates group-days calls", *summarize(B, C))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
