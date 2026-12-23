"""Planned disproof checks for the silent-companion test.

Usage: python3 -I experiments/silent-companion/checks.py S19A.csv S06_DIR
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score as S


def future_collect(codas, depths, pair):
    """Silent moments followed within 60 s by a companion Focal coda."""
    import math

    date, x, y, _ = pair
    by_tag = {tag: [c for c in codas if c["tag"] == tag] for tag in (x, y)}
    cues = []
    control_pool = []
    for listener, companion in ((x, y), (y, x)):
        ends = S.companion_ends(codas, companion, listener, pair, 0.0)
        lo, hi = S.cuts(listener)
        t = math.ceil((lo + 300.0) / 10.0) * 10.0
        last = -1e18
        while t + 60.0 <= hi + 1e-9:
            if (
                S.companion_covered(pair, listener, companion, t)
                and S.state_ok(depths[listener], listener, t, by_tag[listener])
            ):
                future = any(t < e <= t + 60.0 for e in ends)
                past = S.cue_in_window(ends, t, 60.0)
                outcome = S.reached_30(depths[listener], t)
                if outcome is not None and future and not past and t - last >= 60.0:
                    last = t
                    cues.append(
                        {
                            "date": date,
                            "listener": listener,
                            "companion": companion,
                            "t": t,
                            "depth": S.depth_at(depths[listener], t),
                            "since": S.since_deep(depths[listener], listener, t),
                            "y": int(outcome),
                            "ends": ends,
                        }
                    )
                elif outcome is not None and not future and not past:
                    control_pool.append(
                        {
                            "date": date,
                            "listener": listener,
                            "companion": companion,
                            "t": t,
                            "depth": S.depth_at(depths[listener], t),
                            "since": S.since_deep(depths[listener], listener, t),
                            "y": int(outcome),
                        }
                    )
            t += 10.0
    matched, controls = [], []
    cue_times = {}
    for cue in cues:
        cue_times.setdefault(cue["listener"], []).append(cue["t"])
    for cue in cues:
        cands = []
        for item in control_pool:
            if item["listener"] != cue["listener"]:
                continue
            if any(abs(item["t"] - ct) < 120.0 for ct in cue_times[cue["listener"]]):
                continue
            if abs(item["depth"] - cue["depth"]) <= 1.0 and abs(item["since"] - cue["since"]) <= 60.0:
                cands.append((abs(item["t"] - cue["t"]), item["t"], item["y"]))
        cands.sort()
        chosen = cands[:5]
        if not chosen:
            continue
        matched.append(cue)
        for _dt, tc, outcome in chosen:
            controls.append({"date": date, "listener": cue["listener"], "t": tc, "y": outcome})
    return matched, controls


def own_collect(codas, depths, pair):
    date, x, y, _ = pair
    by_tag = {tag: [c for c in codas if c["tag"] == tag] for tag in (x, y)}
    cues = []
    for listener, companion in ((x, y), (y, x)):
        ends = S.companion_ends(codas, companion, listener, pair, 0.0)
        own_ends = []
        raw = []
        for c in by_tag[listener]:
            if c["focal"] not in ("1", "1.0") or c["disputed"]:
                continue
            own_ends.append(c["end"])
            raw.append((c["end"], c["row"]))
        own_ends.sort()
        raw.sort()
        last = -1e18
        for t, row in raw:
            if not S.companion_covered(pair, listener, companion, t):
                continue
            # silence rule uses the 300 s before t, which excludes a coda ending at t
            if not S.state_ok(depths[listener], listener, t, by_tag[listener]):
                # own coda ends at t, so silence looks at (t-300, t] and would see this coda.
                # The plan's own-coda check uses the same silence rule, so an own coda at t
                # cannot also be a silent moment. Skip: own coda check cannot use the silence rule unchanged.
                continue
            outcome = S.reached_30(depths[listener], t)
            if outcome is None or t - last < 60:
                continue
            last = t
            cues.append(
                {
                    "date": date,
                    "listener": listener,
                    "companion": companion,
                    "t": t,
                    "depth": S.depth_at(depths[listener], t),
                    "since": S.since_deep(depths[listener], listener, t),
                    "y": int(outcome),
                    "ends": ends,
                }
            )
    return match_like(cues, depths, pair, by_tag)


def match_like(cues, depths, pair, by_tag):
    date = pair[0]
    matched, controls = [], []
    cue_times = {}
    for cue in cues:
        cue_times.setdefault(cue["listener"], []).append(cue["t"])
    for cue in cues:
        listener, companion = cue["listener"], cue["companion"]
        lo, hi = S.cuts(listener)
        cands = []
        t = __import__("math").ceil((lo + 300.0) / 10.0) * 10.0
        while t + 60.0 <= hi + 1e-9:
            near = any(abs(t - ct) < 120.0 for ct in cue_times[listener])
            if (
                not near
                and not S.cue_in_window(cue["ends"], t, 60.0)
                and S.companion_covered(pair, listener, companion, t)
                and S.state_ok(depths[listener], listener, t, by_tag[listener])
            ):
                z = S.depth_at(depths[listener], t)
                since = S.since_deep(depths[listener], listener, t)
                if abs(z - cue["depth"]) <= 1.0 and abs(since - cue["since"]) <= 60.0:
                    outcome = S.reached_30(depths[listener], t)
                    if outcome is not None:
                        cands.append((abs(t - cue["t"]), t, int(outcome)))
            t += 10.0
        cands.sort()
        chosen = cands[:5]
        if not chosen:
            continue
        matched.append(cue)
        for _dt, tc, outcome in chosen:
            controls.append({"date": date, "listener": listener, "t": tc, "y": outcome})
    return matched, controls


def own_without_silence_block(codas, depths, pair):
    """Own Focal coda as cue. Silence means no earlier Focal coda in (t-300, t), not counting the cue itself."""
    import math

    date, x, y, _ = pair
    by_tag = {tag: [c for c in codas if c["tag"] == tag] for tag in (x, y)}
    cues = []
    for listener, companion in ((x, y), (y, x)):
        ends = S.companion_ends(codas, companion, listener, pair, 0.0)
        raw = sorted((c["end"], c["row"]) for c in by_tag[listener] if c["focal"] in ("1", "1.0") and not c["disputed"])
        last = -1e18
        for t, row in raw:
            if not S.companion_covered(pair, listener, companion, t):
                continue
            if not S.covered(listener, t - 300.0, t + 60.0):
                continue
            z = S.depth_at(depths[listener], t)
            z_prev = S.depth_at(depths[listener], t - 10.0)
            z_end = S.depth_at(depths[listener], t + 60.0)
            if None in (z, z_prev, z_end) or not (2.0 <= z <= 10.0) or not S.shallow_coverage(depths[listener], t):
                continue
            if z - z_prev >= 3.0:
                continue
            earlier = any(t - 300.0 < c["end"] < t and (c["focal"] in ("1", "1.0") or c["focal"] == "") for c in by_tag[listener])
            if earlier:
                continue
            outcome = S.reached_30(depths[listener], t)
            if outcome is None or t - last < 60.0:
                continue
            last = t
            cues.append(
                {
                    "date": date,
                    "listener": listener,
                    "companion": companion,
                    "t": t,
                    "depth": z,
                    "since": S.since_deep(depths[listener], listener, t),
                    "y": int(outcome),
                    "ends": ends,
                }
            )
    matched, controls = [], []
    cue_times = {}
    for cue in cues:
        cue_times.setdefault(cue["listener"], []).append(cue["t"])
    for cue in cues:
        listener, companion = cue["listener"], cue["companion"]
        lo, hi = S.cuts(listener)
        cands = []
        t = math.ceil((lo + 300.0) / 10.0) * 10.0
        while t + 60.0 <= hi + 1e-9:
            if any(abs(t - ct) < 120.0 for ct in cue_times[listener]):
                t += 10.0
                continue
            if S.cue_in_window(cue["ends"], t, 60.0):
                t += 10.0
                continue
            if not S.companion_covered(pair, listener, companion, t) or not S.state_ok(depths[listener], listener, t, by_tag[listener]):
                t += 10.0
                continue
            z = S.depth_at(depths[listener], t)
            since = S.since_deep(depths[listener], listener, t)
            if abs(z - cue["depth"]) <= 1.0 and abs(since - cue["since"]) <= 60.0:
                outcome = S.reached_30(depths[listener], t)
                if outcome is not None:
                    cands.append((abs(t - cue["t"]), t, int(outcome)))
            t += 10.0
        cands.sort()
        chosen = cands[:5]
        if not chosen:
            continue
        matched.append(cue)
        for _dt, tc, outcome in chosen:
            controls.append({"date": date, "y": outcome})
    return matched, controls


def report(name, matched, controls):
    d, detail = S.score_dates(matched, controls)
    print(f"{name}: matched {len(matched)} departures {sum(c['y'] for c in matched)}; controls {len(controls)} departures {sum(c['y'] for c in controls)}; D {d:.6f}")
    for row in detail:
        print(f"  {row[0]}: cues {row[2]}/{row[1]} controls {row[4]}/{row[3]} D {row[5]:.6f}")


def main():
    s19a, s06 = sys.argv[1], sys.argv[2]
    base = S.load_codas(s19a)
    depths = {tag: S.load_depth(s06, tag) for tag in S.S06_SHA}
    marked = []
    for pair in S.PAIRS:
        pair_codas = [dict(c) for c in base if c["tag"] in (pair[1], pair[2])]
        S.mark_disputed(pair_codas, pair)
        marked.extend(pair_codas)
    fut_m, fut_c, own_m, own_c = [], [], [], []
    down_m, up_m = [], []
    primary = S.run(s19a, s06, do_shifts=False)
    for pair in S.PAIRS:
        pair_codas = [c for c in marked if c["tag"] in (pair[1], pair[2])]
        m, c = future_collect(pair_codas, depths, pair)
        fut_m.extend(m)
        fut_c.extend(c)
        m, c = own_without_silence_block(pair_codas, depths, pair)
        own_m.extend(m)
        own_c.extend(c)
    report("future cue", fut_m, fut_c)
    report("own coda", own_m, own_c)
    down = [c for c in primary["matched"] if c["comp_depth"] is not None and c["comp_depth"] > 10.0]
    shallow = [c for c in primary["matched"] if c["comp_depth"] is not None and c["comp_depth"] <= 10.0]
    # controls are shared uses; report cue rates only for the companion-depth split
    print(f"companion deeper than 10 m: cues {sum(c['y'] for c in down)}/{len(down)}")
    print(f"companion at or above 10 m: cues {sum(c['y'] for c in shallow)}/{len(shallow)}")


if __name__ == "__main__":
    main()
