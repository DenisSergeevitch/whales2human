#!/usr/bin/env python3
"""Score resident closing after a listed appearance. Standard library only."""
from __future__ import annotations

import csv
import gzip
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MINUTES = ROOT / "experiments/whale-minutes"
SEED = 20261228
N_SHIFT = 999
FLOOR_PAIRS = 200
FLOOR_DAYS = 20
FLOOR_RECORDERS = 3
CLAIM_M = 100.0


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_inputs() -> None:
    bad = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, rel = line.split()
        path = ROOT / rel
        got = sha256(path)
        if got != digest:
            bad.append(f"{rel}: {got} != {digest}")
    if bad:
        raise SystemExit("input hash mismatch:\n" + "\n".join(bad))


def fnum(value):
    if value is None or value == "":
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def circ(a: float, b: float) -> float:
    return (a - b + 180.0) % 360.0 - 180.0


def metres(a: dict, b: dict) -> float:
    side = math.radians(circ(b["bearing"], a["bearing"]))
    r, t = a["range"], b["range"]
    deeper = b["depth"] - a["depth"]
    return math.sqrt(max(0.0, r * r + t * t - 2.0 * r * t * math.cos(side)) + deeper * deeper)


def percentile(values, q: float) -> float:
    ordered = sorted(values)
    n = len(ordered)
    if n == 1:
        return ordered[0]
    rank = (n - 1) * q
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return ordered[lo]
    w = rank - lo
    return ordered[lo] * (1.0 - w) + ordered[hi] * w


def load_days():
    days = {}
    with (MINUTES / "days.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            days[(row["recorder"], row["day"])] = row["kind"]
    return days


def read_gz(path: Path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def tick(recorder: str, whale: dict) -> bool:
    if recorder not in ("VAC2018-510", "VAC2019-510"):
        return False
    interval = fnum(whale.get("interval"))
    low = fnum(whale.get("low"))
    return interval is not None and low is not None and interval >= 1.4 and low >= 0.9


def uneven_ok(whale: dict) -> bool:
    uneven = fnum(whale.get("uneven"))
    return uneven is None or uneven < 10.0


def minute_row(raw: dict):
    clicks = fnum(raw.get("clicks")) or 0.0
    bearing = fnum(raw.get("bearing"))
    depth = fnum(raw.get("depth"))
    range_m = fnum(raw.get("range"))
    return {
        "clicks": clicks,
        "bearing": bearing,
        "depth": depth,
        "range": range_m,
    }


_CACHE = {}


def load_recorder(recorder: str):
    if recorder in _CACHE:
        return _CACHE[recorder]
    recordings = {row["recording"]: row for row in read_gz(MINUTES / "recordings" / f"{recorder}.csv.gz")}
    whales = defaultdict(list)
    for row in read_gz(MINUTES / "whales" / f"{recorder}.csv.gz"):
        whales[row["recording"]].append(row)
    minutes = defaultdict(lambda: defaultdict(dict))
    order = defaultdict(lambda: defaultdict(list))
    for row in read_gz(MINUTES / "minutes" / f"{recorder}.csv.gz"):
        minute = int(float(row["minute"]))
        minutes[row["recording"]][row["whale"]][minute] = minute_row(row)
        order[row["recording"]][row["whale"]].append(minute)
    for rec in order:
        for whale in order[rec]:
            order[rec][whale] = sorted(set(order[rec][whale]))
    packed = (recordings, whales, minutes, order)
    _CACHE[recorder] = packed
    return packed


def ranged(row) -> bool:
    return (
        row is not None
        and row["clicks"] > 0
        and row["bearing"] is not None
        and row["depth"] is not None
        and row["range"] is not None
    )


def present(row) -> bool:
    return row is not None and row["clicks"] > 0 and row["bearing"] is not None


def collect(days, shift_of=None):
    """Return eligibility counts and scored pairs. shift_of maps (recorder, recording, whale) to k."""
    counts = defaultdict(int)
    pairs = []
    recorders = sorted(p.name[:-7] for p in (MINUTES / "whales").glob("*.csv.gz"))
    for recorder in recorders:
        recordings, whales, minutes, order = load_recorder(recorder)
        for recording, whale_rows in whales.items():
            rec = recordings.get(recording)
            if rec is None:
                continue
            fit = fnum(rec.get("fit"))
            if fit is None or fit < 70.0:
                counts["drop_fit"] += 1
                continue
            day = recording[:8]
            kind = days.get((recorder, day), "")
            if kind == "other":
                counts["drop_other"] += 1
                continue
            seconds = fnum(rec.get("seconds")) or 0.0
            counts["recordings_kept"] += 1
            by_id = {row["whale"]: row for row in whale_rows}
            tracks = {}
            for whale_id, rows in minutes[recording].items():
                seq = order[recording][whale_id]
                tracks[whale_id] = [rows[m] | {"minute": m} for m in seq]
            raw = {whale_id: {row["minute"]: row for row in seq} for whale_id, seq in tracks.items()}

            for new in whale_rows:
                first = fnum(new.get("first"))
                if first is None or first < 90.0:
                    continue
                if tick(recorder, new) or not uneven_ok(new):
                    counts["drop_new_screen"] += 1
                    continue
                m = int(first // 60.0)
                new_rows = raw.get(new["whale"], {})
                appear = new_rows.get(m)
                if not present(appear):
                    continue
                if seconds < 60.0 * (m + 2):
                    counts["drop_short"] += 1
                    continue
                counts["new_tracks"] += 1
                b_new = appear["bearing"]
                for resident in whale_rows:
                    if resident["whale"] == new["whale"]:
                        continue
                    rfirst = fnum(resident.get("first"))
                    if rfirst is None or not (rfirst < first):
                        continue
                    if tick(recorder, resident) or not uneven_ok(resident):
                        counts["drop_resident_screen"] += 1
                        continue
                    seq = tracks.get(resident["whale"], [])
                    k = 0
                    if shift_of is not None:
                        k = shift_of.get((recorder, recording, resident["whale"]), 0)
                    if k and len(seq) >= 2:
                        body = seq[k:] + seq[:k]
                        rrows = {seq[i]["minute"]: body[i] for i in range(len(seq))}
                    else:
                        rrows = raw.get(resident["whale"], {})
                    if not all(present(rrows.get(mm)) for mm in (m - 1, m, m + 1)):
                        continue
                    if abs(circ(rrows[m]["bearing"], b_new)) < 15.0:
                        counts["drop_close"] += 1
                        continue
                    counts["bearing_pairs"] += 1
                    new_m, new_n = new_rows.get(m), new_rows.get(m + 1)
                    res_m, res_n = rrows.get(m), rrows.get(m + 1)
                    if not (ranged(new_m) and ranged(new_n) and ranged(res_m) and ranged(res_n)):
                        counts["drop_echo"] += 1
                        continue
                    counts["echo_pairs"] += 1
                    comparisons = []
                    for other in whale_rows:
                        if other["whale"] in (new["whale"], resident["whale"]):
                            continue
                        ofirst = fnum(other.get("first"))
                        if ofirst is None or not (ofirst < first):
                            continue
                        if tick(recorder, other) or not uneven_ok(other):
                            continue
                        orows = raw.get(other["whale"], {})
                        om, on = orows.get(m), orows.get(m + 1)
                        if not (ranged(om) and ranged(on)):
                            continue
                        if abs(circ(om["bearing"], res_m["bearing"])) < 15.0:
                            continue
                        comparisons.append((other["whale"], om, on))
                    if not comparisons:
                        counts["drop_no_comparison"] += 1
                        continue
                    close_new = metres(res_m, new_m) - metres(res_n, new_n)
                    close_cmp = sum(metres(res_m, om) - metres(res_n, on) for _, om, on in comparisons) / len(comparisons)
                    pairs.append(
                        {
                            "recorder": recorder,
                            "day": day,
                            "kind": kind,
                            "recording": recording,
                            "new": new["whale"],
                            "resident": resident["whale"],
                            "minute": m,
                            "close_new": close_new,
                            "close_cmp": close_cmp,
                            "excess": close_new - close_cmp,
                            "n_cmp": len(comparisons),
                        }
                    )
    return counts, pairs


def day_means(pairs, key):
    grouped = defaultdict(list)
    for row in pairs:
        grouped[(row["recorder"], row["day"])].append(row[key])
    return {day: sum(vals) / len(vals) for day, vals in grouped.items()}


def primary_of(pairs) -> float:
    means = day_means(pairs, "excess")
    if not means:
        return 0.0
    return sum(means.values()) / len(means)


def resident_lengths():
    lengths = []
    for path in sorted((MINUTES / "minutes").glob("*.csv.gz")):
        recorder = path.name[:-7]
        seen = defaultdict(set)
        for row in read_gz(path):
            seen[(row["recording"], row["whale"])].add(int(float(row["minute"])))
        for (recording, whale), minutes in seen.items():
            lengths.append((recorder, recording, whale, len(minutes)))
    return lengths


def verdict_of(pairs, primary, p_shift, day_lo, day_hi):
    n_pairs = len(pairs)
    days = {(row["recorder"], row["day"]) for row in pairs}
    recorders = {row["recorder"] for row in pairs}
    if n_pairs < FLOOR_PAIRS or len(days) < FLOOR_DAYS or len(recorders) < FLOOR_RECORDERS:
        return "inconclusive"
    close_new = day_means(pairs, "close_new")
    close_cmp = day_means(pairs, "close_cmp")
    mean_new = sum(close_new.values()) / len(close_new)
    mean_cmp = sum(close_cmp.values()) / len(close_cmp)
    busiest = max(days, key=lambda d: sum(1 for row in pairs if (row["recorder"], row["day"]) == d))
    without = [row for row in pairs if (row["recorder"], row["day"]) != busiest]
    primary_without = primary_of(without)
    if (
        primary > 0
        and p_shift <= 0.05
        and primary_without > 0
        and mean_new > mean_cmp
    ):
        return "exploratory_support"
    if primary <= 0 or (len(close_new) >= 8 and day_hi < CLAIM_M):
        return "failed"
    return "inconclusive"


def main() -> None:
    check_inputs()
    days = load_days()
    counts, pairs = collect(days)
    primary = primary_of(pairs)
    excess_days = list(day_means(pairs, "excess").values())
    day_lo = percentile(excess_days, 0.025) if excess_days else float("nan")
    day_hi = percentile(excess_days, 0.975) if excess_days else float("nan")

    lengths = resident_lengths()
    beat = 0
    for i in range(N_SHIFT):
        rng = random.Random(SEED + i)
        shift_of = {}
        for recorder, recording, whale, n in lengths:
            if n >= 2:
                shift_of[(recorder, recording, whale)] = rng.randrange(1, n)
        _, shifted_pairs = collect(days, shift_of)
        if primary_of(shifted_pairs) >= primary:
            beat += 1
    p_shift = (1 + beat) / (N_SHIFT + 1)
    verdict = verdict_of(pairs, primary, p_shift, day_lo, day_hi)

    days_set = sorted({(row["recorder"], row["day"]) for row in pairs})
    recorders = sorted({row["recorder"] for row in pairs})
    print(f"new_tracks {counts['new_tracks']}")
    print(f"bearing_pairs {counts['bearing_pairs']}")
    print(f"echo_pairs {counts['echo_pairs']}")
    print(f"scored_pairs {len(pairs)}")
    print(f"recorder_days {len(days_set)}")
    print(f"recorders {len(recorders)}")
    print(f"drop_echo {counts['drop_echo']}")
    print(f"drop_no_comparison {counts['drop_no_comparison']}")
    print(f"primary {primary:.6f}")
    print(f"day_spread {day_lo:.6f} {day_hi:.6f}")
    print(f"shift_p {p_shift:.4f}")
    print(f"VERDICT {verdict}")

    # checks with no separate vote
    empty_kind = [row for row in pairs if row["kind"] != ""]
    no_508 = [row for row in pairs if row["recorder"] != "BLE2018-508"]
    print(f"without_empty_kind_primary {primary_of(empty_kind):.6f} pairs {len(empty_kind)}")
    print(f"without_BLE2018-508_primary {primary_of(no_508):.6f} pairs {len(no_508)}")
    by_rec = defaultdict(list)
    for row in pairs:
        by_rec[row["recorder"]].append(row)
    for recorder in sorted(by_rec):
        print(f"recorder {recorder} pairs {len(by_rec[recorder])} primary {primary_of(by_rec[recorder]):.6f}")
    if pairs:
        raw = day_means(pairs, "close_new")
        print(f"raw_close_new {sum(raw.values()) / len(raw):.6f}")
        share = sum(1 for row in pairs if row["close_new"] > 0) / len(pairs)
        print(f"share_close_new_positive {share:.6f}")
        busiest = max(days_set, key=lambda d: sum(1 for row in pairs if (row["recorder"], row["day"]) == d))
        without = [row for row in pairs if (row["recorder"], row["day"]) != busiest]
        print(f"busiest {busiest[0]} {busiest[1]} primary_without {primary_of(without):.6f}")


if __name__ == "__main__":
    main()
