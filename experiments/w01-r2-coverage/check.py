"""Audit Reader 2's observation windows without opening any field audio."""

from __future__ import annotations

import ast
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
from io import StringIO
import os
from statistics import mean, median
import subprocess

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
INPUT_DIR = "experiments/s08-causal-6ch-w01"
INPUTS = {
    "extract_causal_6ch.py": "f03a826c950ae5984d0522d3f6c3f210b8bcef2a8d9070ce710a69b45cfa3174",
    "score.py": "25574a603bd7e41b8ce85db54d5ad1eb66778f57d2bd73efc69c180fe4944f20",
    "stratum_a_trains.csv": "00da8502658374dfa5ba26913e15371194ac1bf86fb4c25cf632b402dc0e6fd3",
    "stratum_b_trains.csv": "5f1d2f035808567cd897b5e3f660f98a5b660d73781375118aacd31802fea5d9",
}


class TextTable:
    def __init__(self, text):
        self.text = text

    def open(self, **kwargs):
        return StringIO(self.text, newline=kwargs.get("newline"))


def read_pinned(name):
    data = subprocess.check_output(["git", "show", f"{BASE}:{INPUT_DIR}/{name}"])
    if hashlib.sha256(data).hexdigest() != INPUTS[name]:
        raise ValueError(f"Digest mismatch for {name}")
    return data.decode("utf-8")


def reviewed_definitions(name, functions, constants):
    """Execute only the digest-pinned, reviewed definitions used by the replay."""
    tree = ast.parse(read_pinned(name), filename=name)
    kept = []
    found = set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in functions:
            kept.append(node)
            found.add(node.name)
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and target.id in constants:
                ast.literal_eval(node.value)
                kept.append(node)
                found.add(target.id)
    assert found == functions | constants, (name, found)
    namespace = {"csv": csv, "np": np, "median": median, "mean": mean, "defaultdict": defaultdict}
    exec(compile(ast.Module(body=kept, type_ignores=[]), name, "exec"), namespace)
    return namespace


def planted_row(label, last_gap, offsets_ms, reader, score):
    first_ms = [1000 + 40 * i for i in range(8)] + [1280 + last_gap]
    anchor = first_ms[-1]
    planted = first_ms + [anchor + dt for dt in offsets_ms]
    fs = reader["FS"]
    samples = [t * fs // 1000 for t in planted]
    sound = np.zeros((3, 2600 * fs // 1000))
    sound[:, samples] = 1.0
    first9 = [{"t": t / 1000, "dt_ab": 0, "dt_far": 0} for t in first_ms]
    picked, _ = reader["reader2_beamform_follow"](sound, 0.0, first9, reader["DEFAULT_CFG"])
    gaps = list(np.diff(picked))
    rounded_gaps = " ".join(f"{gap * 1000:.2f}" for gap in gaps)
    h10 = score["h10_left_from_gaps"](gaps, 7)
    exact_count = sum(anchor < t <= anchor + 1000 for t in planted)
    anchor_sample = samples[8]
    assert exact_count == bisect_right(samples, anchor_sample + fs) - bisect_right(samples, anchor_sample)
    assert all(round(t * fs) in samples for t in picked), (label, picked)
    return {
        "block_id": "synthetic", "train_id": label, "field_encounter": "synthetic", "date": "synthetic",
        "edge_covered_1s": 1, "same_clicks_1s_le02": 0, "ambig_clicks_1s_02_05": 0,
        "rival_clicks_1s_gt05": 0, "r1_n_probed_filled": 0, "r2_gaps_ms": rounded_gaps,
        "r2_h10_left": h10 if last_gap >= 100 else "",
    }, h10, exact_count


def check_synthetic(reader, score):
    panels = (
        ("late", (650, 700, 750), (3, 0), (3, 3), -1),
        ("inside", (350, 400, 450), (3, 3), (3, 3), 0),
        ("empty", (), (0, 0), (0, 0), 0),
    )
    for name, offsets, expected_reader, expected_fixed, expected_diff in panels:
        target, read_target, fixed_target = planted_row("forecast", 110, offsets, reader, score)
        peer, read_peer, fixed_peer = planted_row("ordinary", 40, offsets, reader, score)
        data = StringIO()
        writer = csv.DictWriter(data, fieldnames=target)
        writer.writeheader()
        writer.writerows([target, peer])
        records = score["load_reader_trains"]([TextTable(data.getvalue())], "r2")
        assert len(records) == 2 and records[0]["k_click"] == 9 and records[0]["pace"] == 0.04
        assert all(r["h_counts"] is None for r in records)
        for match_previous in (False, True):
            matches = score["match_peers"](records, prev_gap_match=match_previous)
            assert len(matches) == 1 and matches[0]["n_peers"] == 1, (name, matches)
            assert matches[0]["diff"] == expected_diff, (name, matches)
        assert (read_target, read_peer) == expected_reader, (name, read_target, read_peer)
        assert (fixed_target, fixed_peer) == expected_fixed, (name, fixed_target, fixed_peer)
        fixed_diff = int(fixed_target <= 2) - int(fixed_peer <= 2)
        print(f"{name}: Reader 2 {read_target}/{read_peer}, fixed {fixed_target}/{fixed_peer}, "
              f"hit difference {expected_diff:+d} versus {fixed_diff:+d}")
        if read_peer != fixed_peer:
            print(f"  ordinary click 9: missed planted arrivals at +{', +'.join(map(str, offsets))} ms")


def row_key(row):
    return row["block_id"], row["train_id"]


def exact_opening(gaps):
    first = gaps[:8]
    if len(first) != 8 or min(first) < 15 or max(first[:2]) > 230:
        return None
    large = int(first[1] > first[0])
    start = large + 1 if first[large] >= 100 else 0
    pace = median(first[start:start + 6])
    return pace if 30 <= pace <= 60 else None


def recount_peers(rows, match_previous):
    """Enumerate candidate support directly in decimal milliseconds."""
    eligible = []
    for row in rows:
        gaps = tuple(map(Decimal, row["r2_gaps_ms"].split()))
        pace = exact_opening(gaps)
        coverage = row.get("r2_edge_covered_1s", row["edge_covered_1s"])
        if pace is not None and coverage == "1":
            eligible.append((row_key(row), row["field_encounter"], gaps, pace))
    covered_forecasts = 0
    peer_support = Counter()
    for key, encounter, gaps, pace in eligible:
        k = next((i + 1 for i, gap in enumerate(gaps) if i >= 7 and gap >= 100), None)
        if k is None:
            continue
        covered_forecasts += 1
        for other_key, other_encounter, other_gaps, other_pace in eligible:
            if other_key == key or other_encounter != encounter or len(other_gaps) < k:
                continue
            if any(gap >= 100 for gap in other_gaps[7:k]):
                continue
            if abs(sum(gaps[:k]) - sum(other_gaps[:k])) > 100 or abs(pace - other_pace) > 10:
                continue
            if match_previous and abs(gaps[k - 2] - other_gaps[k - 2]) > 10:
                continue
            peer_support[key] += 1
    return len(eligible), covered_forecasts, len(peer_support), sum(min(n, 3) for n in peer_support.values())


def describe(records):
    issued = [r for r in records if r["issued"]]
    covered = [r for r in issued if r["edge_ok"]]
    return (f"eligible {len(records)}, abstain {len(records) - len(issued)}, "
            f"edge covered {sum(r['edge_ok'] for r in records)}/{len(records)}, "
            f"issued {len(issued)}, hits {sum(r['h10_hit'] for r in covered)}/{len(covered)} covered")


def check_tables(score):
    seen = set()
    for stratum in ("a", "b"):
        text = read_pinned(f"stratum_{stratum}_trains.csv")
        rows = list(csv.DictReader(StringIO(text)))
        keys = {row_key(row) for row in rows}
        assert len(keys) == len(rows) and not seen & keys, f"Duplicate train in {stratum}"
        seen.update(keys)
        records = score["load_reader_trains"]([TextTable(text)], "r2")
        print(f"Stratum {stratum.upper()}: rows {len(rows)}, {describe(records)}")
        for match_previous in (False, True):
            label = "previous-gap" if match_previous else "standard"
            matches = score["match_peers"](records, prev_gap_match=match_previous)
            covered = [r for r in records if r["edge_ok"]]
            direct = recount_peers(rows, match_previous)
            published = (len(covered), sum(r["issued"] for r in covered), len(matches),
                         sum(r["n_peers"] for r in matches))
            assert published == direct, (stratum, label, published, direct)
            print(f"  {label}: {len(matches)} matched forecasts, {published[-1]} peer slots (decimal check agrees)")
        by_group = defaultdict(list)
        for rec in records:
            by_group[(rec["date"], rec["fe"])].append(rec)
            if rec["issued"] and rec["edge_ok"] and not rec["h10_hit"]:
                print(f"  miss {rec['train_id']}: click {rec['k_click']}, {rec['h10_left']} later clicks")
            if not rec["edge_ok"]:
                print(f"  uncovered {rec['train_id']}")
        for (date, encounter), group in sorted(by_group.items()):
            print(f"  {date} {encounter}: {describe(group)}")
        date_sizes = Counter(r["date"] for r in records)
        for date, size in sorted(date_sizes.items()):
            if size == max(date_sizes.values()):
                print(f"  without largest date {date}: {describe([r for r in records if r['date'] != date])}")


def main():
    reader = reviewed_definitions(
        "extract_causal_6ch.py", {"beamform_cut", "reader2_beamform_follow"}, {"FS", "DEFAULT_CFG"}
    )
    score = reviewed_definitions(
        "score.py", {"parse_gaps", "parse_ints", "opening_pace", "h10_left_from_gaps", "end60_left_from_gaps",
                     "load_reader_trains", "match_peers"}, {"MAX_H", "MAX_GAP"}
    )
    check_synthetic(reader, score)
    check_tables(score)
    print("Reader 2 observation-window audit verified")


if __name__ == "__main__":
    main()
