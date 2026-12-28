#!/usr/bin/env python3
"""Recount frozen candidate pairs without importing the study pipeline."""
import json
import sys

DATES = ("2023-12-11", "2023-12-18", "2023-12-19")


def main():
    if len(sys.argv) not in (2, 4):
        raise SystemExit(f"usage: {sys.argv[0]} TRACKS.json [CANDIDATES.json VERDICTS.json]")
    with open(sys.argv[1]) as f:
        tracks = json.load(f)["tracks"]
    groups = {}
    for track in tracks:
        key = track["date"], track["ref"], track["local_track_id"]
        groups.setdefault(key, []).extend(track["reference_times_us"])

    daily = {date: [0, None] for date in DATES}
    overall_min = None
    candidates = 0
    for (date, _, _), times in groups.items():
        times.sort()
        stats = daily.setdefault(date, [0, None])
        for i, start in enumerate(times):
            for stop in times[i + 1:]:
                gap = stop - start
                if gap <= 0:
                    continue
                if stats[1] is None or gap < stats[1]:
                    stats[1] = gap
                if overall_min is None or gap < overall_min:
                    overall_min = gap
                if gap > 40000:
                    break
                stats[0] += 1
                candidates += 1

    for date in sorted(daily):
        count, smallest = daily[date]
        print(f"manifest_date={date} candidate_pairs={count} smallest_positive_gap_us={smallest}")
    print(f"manifest_groups={len(groups)}")
    print(f"manifest_candidate_pairs={candidates}")
    print(f"manifest_smallest_positive_gap_us={overall_min}")

    if len(sys.argv) == 4:
        with open(sys.argv[2]) as f:
            candidate_rows = json.load(f)["candidates"]
        with open(sys.argv[3]) as f:
            verdict_rows = json.load(f)["verdicts"]
        candidate_ids = [row["id"] for row in candidate_rows]
        verdict_ids = [row["id"] for row in verdict_rows]
        print(f"candidate_json_rows={len(candidate_ids)}")
        print(f"verdict_json_rows={len(verdict_ids)}")
        print(f"candidate_count_agreement={len(candidate_ids) == candidates}")
        print("verdict_id_agreement="
              f"{len(candidate_ids) == len(set(candidate_ids)) and set(candidate_ids) == set(verdict_ids)}")


if __name__ == "__main__":
    main()
