"""Post-hoc counts after the frozen score. Does not change the verdict.

Usage: python3 -I experiments/companion-depth-other-pairs/posthoc.py RETAG_CSV S06_DIR
"""
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as planned  # noqa: E402


def n_controls(cue, controls, use_depth=True, use_gap=True, use_speed=True, use_quiet=True):
    n = 0
    for ctl in controls:
        if abs(ctl["t_l"] - cue["t_l"]) <= 40.0:
            continue
        if use_depth and abs(ctl["d_l"] - cue["d_l"]) > 20.0:
            continue
        if use_gap and abs(ctl["gap"] - cue["gap"]) > 20.0:
            continue
        if use_speed and abs(ctl["speed"] - cue["speed"]) > 0.10:
            continue
        n += 1
    return n


def main():
    csv_path, s06_dir = sys.argv[1], sys.argv[2]
    planned.check_inputs(csv_path, s06_dir)
    codas = planned.load_codas(csv_path)
    depth = planned.load_depth(s06_dir)
    print("posthoc after frozen score; verdict unchanged")
    by_dir = []
    max_n = 0
    hist = Counter()
    drop_reasons = Counter()
    mapped_fail = Counter()
    for date, a, b, offset, _bound in planned.PAIRS:
        for caller, listener, caller_is_a in ((a, b, True), (b, a, False)):
            caller_focal = [c for c in codas[caller] if c["focal"]]
            listener_focal = [c for c in codas[listener] if c["focal"]]
            rec_l = depth[listener]
            gap_cues = []
            counts = Counter()
            for coda in caller_focal:
                counts["focal"] += 1
                mapped_start = planned.map_time(coda["start"], caller_is_a, offset)
                if planned.double_credit(coda, mapped_start, listener_focal):
                    counts["double"] += 1
                    continue
                mapped_end = planned.map_time(coda["end"], caller_is_a, offset)
                if not (0 <= mapped_start <= rec_l["last"] and 0 <= mapped_end <= rec_l["last"]):
                    mapped_fail[date] += 1
                    counts["unmap"] += 1
                    continue
                t_c, t_l = coda["end"], mapped_end
                rec_c = depth[caller]
                if not planned.on_wear(caller, t_c) or not planned.on_wear(listener, t_l):
                    counts["wear"] += 1
                    continue
                if not planned.covers(rec_c, t_c - 90.0, t_c + 60.0) or not planned.covers(rec_l, t_l - 90.0, t_l + 60.0):
                    counts["cover"] += 1
                    continue
                if not planned.finite_seconds(rec_c, t_c) or not planned.finite_seconds(rec_l, t_l):
                    counts["nan"] += 1
                    continue
                d_c = planned.depth_at(rec_c, t_c)
                d_l = planned.depth_at(rec_l, t_l)
                if not (math.isfinite(d_c) and math.isfinite(d_l) and d_c >= 5.0 and d_l >= 5.0):
                    counts["shallow"] += 1
                    continue
                if abs(d_c - d_l) < 10.0:
                    counts["near"] += 1
                    continue
                feat = planned.cue_features(caller, listener, t_c, t_l, depth)
                feat.update(date=date, caller=caller, listener=listener, t_l=t_l, start=coda["start"])
                gap_cues.append(feat)

            ov_start, ov_end = planned.overlap_listener(caller, listener, caller_is_a, offset, depth)
            quiet_controls = []
            room_controls = []
            caller_starts = [c["start"] for c in caller_focal]
            listener_starts = [c["start"] for c in listener_focal]
            grid = planned.grid_seconds(ov_start, ov_end)
            for t_l in grid:
                t_c = planned.unmap_time(t_l, caller_is_a, offset)
                if not planned.moment_ok(caller, listener, t_c, t_l, depth):
                    continue
                feat = planned.cue_features(caller, listener, t_c, t_l, depth)
                feat["t_l"] = t_l
                room_controls.append(feat)
                if planned.quiet(caller_starts, t_c) and planned.quiet(listener_starts, t_l):
                    quiet_controls.append(feat)

            ns = []
            for cue in gap_cues:
                n = n_controls(cue, quiet_controls)
                ns.append(n)
                hist[n] += 1
                max_n = max(max_n, n)
                if n < 8:
                    n_depth = n_controls(cue, quiet_controls, use_gap=False, use_speed=False)
                    n_gap = n_controls(cue, quiet_controls, use_depth=False, use_speed=False)
                    n_speed = n_controls(cue, quiet_controls, use_depth=False, use_gap=False)
                    n_depth_gap = n_controls(cue, quiet_controls, use_speed=False)
                    n_noquiet = n_controls(cue, room_controls)
                    print(
                        "  cue", caller, "gap", round(cue["gap"], 1),
                        "speed", round(cue["speed"], 3),
                        "depth_only", n_depth, "gap_only", n_gap, "speed_only", n_speed,
                        "depth_gap", n_depth_gap, "all", n,
                    )
                    if n_noquiet >= 8 and n < 8:
                        drop_reasons["quiet"] += 1
                    elif n_depth_gap < 8:
                        drop_reasons["depth_and_gap"] += 1
                    elif n_depth < 8:
                        drop_reasons["listener_depth"] += 1
                    elif n_gap < 8:
                        drop_reasons["gap"] += 1
                    elif n_speed < 8:
                        drop_reasons["speed"] += 1
                    else:
                        drop_reasons["joint"] += 1
            print(
                date, caller, "->", listener,
                "focal", counts["focal"],
                "unmap", counts["unmap"],
                "wear_or_cover", counts["wear"] + counts["cover"],
                "shallow", counts["shallow"],
                "near", counts["near"],
                "gap", len(gap_cues),
                "grid", len(grid),
                "room", len(room_controls),
                "quiet_room", len(quiet_controls),
                "max_controls", max(ns) if ns else 0,
                "controls", ns,
            )
            by_dir.append((date, caller, listener, len(gap_cues), max(ns) if ns else 0))
    print("max_controls_any_cue", max_n)
    print("control_hist", dict(sorted(hist.items())))
    print("first_binding", dict(drop_reasons))
    print("unmap_by_date", dict(mapped_fail))


if __name__ == "__main__":
    main()
