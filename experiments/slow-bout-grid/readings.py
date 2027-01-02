"""The 16 grid starts under two readings the plan did not name, counted after the run by the supervisor.

    python3 -I -B experiments/slow-bout-grid/readings.py DATA admit full
    python3 -I -B experiments/slow-bout-grid/readings.py DATA admit rounded
    python3 -I -B experiments/slow-bout-grid/readings.py DATA reject full
    python3 -I -B experiments/slow-bout-grid/readings.py DATA reject rounded

The four outputs, in that order, are readings.txt. "admit full" is the run of the plan, and its lines
must agree with starts.csv. Loading, the turn, the score and H2 are those of grid.py. The counts of
bouts with no bout within 0.5 s elsewhere are written again here and do not call grid.py.
"""
import bisect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid


def lonely(X, Y):
    """Bouts of X with no bout of Y beginning within 0.5 s in the same recording."""
    n = 0
    for name, rows in X.items():
        peers = sorted(q["begin"] for q in Y.get(name, []))
        for p in rows:
            i = bisect.bisect_left(peers, p["begin"] - 0.5)
            n += not (i < len(peers) and peers[i] <= p["begin"] + 0.5)
    return n


def three(values, fmt):
    v = sorted(values)
    return " ".join(format(x, fmt) for x in (v[0], (v[7] + v[8]) / 2, v[15]))


def main(data, ties, begin):
    grid.TIES, grid.BEGIN = ties, begin
    print(f"reading ties {ties} begin {begin}")
    loaded = {y: grid.load_year(data, y) for y in grid.YEARS}
    every = {}
    for array in ("earlier", "corrected"):
        got = {}
        for c in grid.STARTS:
            seasons = {y: grid.build(loaded[y][array], c) for y in grid.YEARS}
            every[(array, c)] = {k: v for y in grid.YEARS for k, v in seasons[y][1].items()}
            for label, years in grid.PAIRS:
                g = grid.score_frame(*grid.merge(seasons[y] for y in years))
                got[(label, c)] = g
                c1, c2, h2 = g["c1"], g["c2"], g["h2"]
                print(f"start {array} {label} c={c:.2f} bouts {g['bouts']} beginnings {g['beginnings']} cases {g['cases']} "
                      f"mean {c1['mean']:+.6f} interval {c1['low']:+.6f} {c1['high']:+.6f} band {c1['band_low']:+.6f} {c1['band_high']:+.6f} verdict {c1['verdict']} | {c2['verdict']} "
                      f"h2 {h2['points']:.4f} p {h2['p']:.4f}")
        for label, _ in grid.PAIRS:
            block = [got[(label, c)] for c in grid.STARTS]
            p = [g["h2"]["p"] for g in block]
            apart = [g["c1"] for g in block if (g["c1"]["high"] < 0 or g["c1"]["low"] > 0) and not g["c1"]["band_low"] <= g["c1"]["mean"] <= g["c1"]["band_high"]]
            print(f"summary {array} {label} mean {three([g['c1']['mean'] for g in block], '+.6f')} "
                  f"h2_points {three([g['h2']['points'] for g in block], '.4f')} h2_p {three(p, '.4f')} "
                  f"p_at_or_under_0.05 {sum(x <= 0.05 for x in p)} interval_leaves_out_0 {sum(g['c1']['high'] < 0 or g['c1']['low'] > 0 for g in block)} "
                  f"and_outside_random_moments {len(apart)} "
                  f"hunting {sum(g['c1']['verdict'] == grid.HUNTING for g in block)} not_answered {sum(g['c2']['verdict'] == grid.NOT_ANSWERED for g in block)} of 16")
    for array, other in (("earlier", "corrected"), ("corrected", "earlier")):
        base = every[(array, 0.0)]
        total = sum(map(len, base.values()))
        lost = sorted(lonely(base, every[(array, c)]) for c in grid.STARTS[1:])
        somewhere = 0
        for name, rows in base.items():
            for p in rows:
                somewhere += any(lonely({name: [p]}, every[(array, c)]) for c in grid.STARTS[1:])
        print(f"bouts {array} at_0 {total} lost_to_other_array {lonely(base, every[(other, 0.0)])} "
              f"lost_to_another_start {lost[0]} {lost[7]} {lost[14]} stable {total - somewhere}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
