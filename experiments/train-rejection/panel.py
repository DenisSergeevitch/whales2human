"""Timing-only coverage of the precommitted S09 train swaps."""
from collections import defaultdict
from math import dist, isfinite
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from s09_wideband_hear import FS, load_records_from_rows


def position(track, sample):
    i = min(max(round(sample / FS), 0), len(track["x"]) - 1)
    return tuple(track[axis][i] for axis in "xyz")


def allowed(group, ref, partner):
    # Both quartets must remain in order, with no upper limit across the split.
    for ticks in zip(*group):
        for i, (a, b) in enumerate(zip(ticks, ticks[1:])):
            if b <= a or (i != 3 and not FS // 5 <= b - a <= 5 * FS // 2):
                return False
    for i, (a, b) in enumerate(group):
        x = position(ref, a)
        y = position(partner, b)
        other = group[(i + 4) % 8][1]
        z = position(partner, other)
        if not all(map(isfinite, x + y + z)):
            return False
        if abs(a - b) / FS > dist(x, y) / 1400 + 0.1:
            return False
        if abs(a - other) / FS <= max(1.0, dist(x, z) / 1400 + 0.1):
            return False
    return True


def choose(rows, positions, buoy):
    groups = []
    for track, matches in rows.items():
        ordered = sorted(matches)
        for i in range(len(ordered) - 7):
            eight = tuple(ordered[i:i + 8])
            if allowed(eight, *positions):
                groups.append((eight[0][0], track, eight))
    used, kept = set(), []
    for _, track, eight in sorted(groups):
        marks = {(k, t) for pair in eight for k, t in enumerate(pair)}
        if used.isdisjoint(marks):
            kept.append((track, eight))
            used.update(marks)
    return buoy, len(groups), kept


def panel():
    records = load_records_from_rows(ROOT / "s09-wideband-rows")
    if len(records) != 19 or "2023-12-19" not in records or FS != 100000:
        raise ValueError("changed #2110 inventory")
    del records["2023-12-19"]
    print("date ref tracks clicks matched_by_partner valid_by_partner disjoint_by_partner chosen n_eights")
    selected = {}
    for dt, rec in sorted(records.items()):
        ref = rec["ref_buoy"]
        pos = rec["buoy_tracks"]
        choices = []
        totals = []
        for buoy in sorted(rec["other_buoys"]):
            by_track = defaultdict(list)
            matches = rec["partner_matches"][buoy]
            for i, partner in matches:
                query = rec["sw_clicks"][i]
                by_track[query["whale"]].append((query["c"], partner["c"]))
            totals.append(len(matches))
            choices.append(choose(by_track, (pos[ref], pos[buoy]), buoy))
        winner, _, kept = max(choices, key=lambda row: len(row[2]))
        if len(kept) >= 5:
            selected[dt] = (ref, winner, kept)
        print(dt, ref, rec["n_sw_tracks"], rec["n_sw_clicks"],
              ",".join(f"{r[0]}:{n}" for r, n in zip(choices, totals, strict=True)),
              ",".join(str(v) for _, v, _ in choices),
              ",".join(str(len(k)) for _, _, k in choices), winner, len(kept))
    print("eligible dates", len(selected), "of", len(records),
          "eights", sum(len(v[2]) for v in selected.values()))
    print("coverage", "pass" if len(selected) >= 5 else "stop")
    return selected


if __name__ == "__main__":
    panel()
