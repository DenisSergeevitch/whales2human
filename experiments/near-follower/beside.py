"""Four counts by the supervisor, made after the trial. None of them moves the gate.

    python3 -I -B experiments/near-follower/beside.py > experiments/near-follower/beside.txt

1. The near forecasts counted again by code that does not call near.py (ranges and which minutes hold a value only).
2. An anchor: the machinery of the trial on the whole test layout, with no range cut, beside what T-2331 and T-5544 published.
3. The trial with the planted gain fixed at its expected value, so that only the upper end F is drawn.
4. The trial again on its own random numbers, with the planted gain taken from the rows a real score has:
   the measured rows after the follower, not the copy from before it that only a made-up study can keep.
No score of the test seasons is computed. 1 reads ranges; it and near.load_seasons build the forecast rows with the
windows of forecast.py, which take means of the real speeds, and every later step replaces those speeds by made-up ones.
"""
import csv
import gzip
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "forecast")]
import forecast as F
import near

warnings.simplefilter("ignore")


def count():
    total, near_rows = 0, {1200: [0, set()], 1000: [0, set()]}
    for name in near.TEST_FILES:
        rows = list(csv.DictReader(gzip.open(HERE.parent / "forecast" / f"{name}.csv.gz", "rt")))
        tracks = {}
        for x in rows:
            tracks.setdefault((x["recording"], x["whale"]), {})[int(x["minute"])] = x
        keys = list(tracks)
        v, b, e, rec, site = F.table("side", name)  # for the median bearing of a track and whether it has any value
        mid, whole = np.nanmedian(b, 1), np.nanmean(v, 1)
        at = {k: i for i, k in enumerate(keys)}
        same = {}
        for k in keys:
            same.setdefault(k[0], []).append(k)
        has = lambda k, m: 0 <= m < 30 and m in tracks[k] and tracks[k][m]["side"] != ""
        for k in keys:
            if not np.isfinite(whole[at[k]]):
                continue
            day = tracks[k][min(tracks[k])]["site"] + k[0].split(".")[1][:8]
            for m in range(30):
                if not (has(k, m - 2) or has(k, m - 1)) or not (has(k, m + 1) or has(k, m + 2)):
                    continue
                for j in same[k[0]]:
                    if j == k or not np.isfinite(whole[at[j]]) or abs(F.turn(mid[at[j]] - mid[at[k]])) < F.APART:
                        continue
                    past = [tracks[j][q]["range"] for q in (m - 2, m - 1) if has(j, q)]
                    if not past:
                        continue
                    total += 1
                    if "" in past:
                        continue
                    for cut, (n, days) in near_rows.items():
                        if sum(map(float, past)) / len(past) < cut:
                            near_rows[cut][0] += 1
                            days.add(day)
    print(f"1. counted again: test forecasts {total}, under 1.2 km {near_rows[1200][0]} on {len(near_rows[1200][1])} days, under 1 km {near_rows[1000][0]} on {len(near_rows[1000][1])} days")


def cell(layout, share, rng):
    speed, err = near._fill_course(layout, 0.68, rng, near.STUDIES)
    y, o, x, y0 = near._measured(layout, speed, err, share)
    point, low, high = near._intervals(y, o, x, layout["w"], layout["g"], layout["n_days"])
    raw = near.parts_of(y0, o, x, layout["w"])
    gain = lambda asked, wrong: np.array([float(near.skills_of(near.adjust(raw[s], asked, *near.nominal_variance(layout, wrong)))) for s in range(near.STUDIES)])
    return point, high, gain


def three(a):
    return ", ".join(f"{v:.2f}" for v in np.percentile(a, [5, 50, 95]))


def main():
    loaded = near.load_seasons()
    why = near.refusal(loaded)  # the plan stops every program when the count or a check fails
    if why:
        sys.exit(f"beside refused: {why}")
    count()
    rows, cat = near.select(loaded, 1e9)
    layout = near.make_layout(rows, cat, 1)
    point, high, gain = cell(layout, 0.0, np.random.default_rng(7))
    print(f"2. whole test layout, {layout['rows']} forecasts on {layout['n_days']} days, nobody follows, error 0.68, {near.STUDIES} studies; 5th, 50th and 95th percentile")
    print(f"   what the companion adds: {three(point)}; its upper end F: {three(high)} (T-2331 found an upper end of 3.9 on the real whales)")
    print(f"   planted gain of a fifth at 0.68: {three(gain(0.2, 0.68))}; of a tenth: {three(gain(0.1, 0.68))} (T-5544 has 3.0 and 2.5 on the development season)")
    print(f"   a fifth still excluded in {int(np.sum(gain(0.2, 0.81) > high))} of {near.STUDIES}, a tenth in {int(np.sum(gain(0.1, 0.81) > high))}")
    rows, cat = near.select(loaded, 1200.0)
    print("3. under 1.2 km, error 0.68: studies that call a fifth still excluded, by the rule of the plan and with the gain fixed at its expected value")
    for copies in near.LAYOUTS:
        layout = near.make_layout(rows, cat, copies)
        rng = np.random.default_rng(7)
        fixed = near.expected_parts(layout, 0.68, 0.2, nominal=0.81)  # drawn at 0.68, the rule subtracts at 0.81
        got = []
        for share in (0.0, 0.2):
            point, high, gain = cell(layout, share, rng)
            got += [int(np.sum(gain(0.2, 0.81) > high)), int(np.sum(fixed > high))]
        print(f"   {layout['n_days']} days, expected gain {fixed:.4f}: nobody follows {got[0]} and {got[1]} of {near.STUDIES}; a fifth is there {got[2]} and {got[3]} of {near.STUDIES}")
    as_scored(loaded)


def as_scored(loaded):
    """Every cell of the trial in its order, so the random numbers are the trial's. Printed: 1.2 km, error 0.68."""
    print("4. under 1.2 km, error 0.68, the random numbers of the trial: studies that call a share still excluded")
    print("   plan: gain from the rows before the follower; scored: gain from the measured rows, as near.py score would take it")
    rng = np.random.default_rng(20270102)
    for copies in near.LAYOUTS:
        for cut in (1200.0, 1000.0):
            rows, cat = near.select(loaded, cut)
            layout = near.make_layout(rows, cat, copies)
            for wrong in near.WRONGS:
                for share in near.SHARES:
                    speed, err = near._fill_course(layout, wrong, rng, near.STUDIES)
                    if cut != 1200.0 or wrong != 0.68:
                        continue
                    y, o, x, y0 = near._measured(layout, speed, err, share)
                    high = near._intervals(y, o, x, layout["w"], layout["g"], layout["n_days"])[2]
                    vx, vo = near.nominal_variance(layout, 0.81)
                    said = []
                    for asked in (0.1, 0.2, 0.4):
                        for rows_used in (y0, y):
                            gain = near.skills_of(near.adjust(near.parts_of(rows_used, o, x, layout["w"]), asked, vx, vo))
                            said.append(int(np.sum(gain > high)))
                    print(f"   {layout['n_days']} days, world {share}: a tenth plan {said[0]} scored {said[1]}; a fifth plan {said[2]} scored {said[3]}; two fifths plan {said[4]} scored {said[5]}; of {near.STUDIES}")


if __name__ == "__main__":
    main()
