"""Usage: python3 -I experiments/catch_up_rivals.py DATA_DIR

Post hoc, written after T-929 was scored: which rival worlds give T-929's frozen model a shortage in b1, an
excess in b2 and a catch-up fraction C >= 0.5, although the wearer ignores the other voices? Synthetic data
only. DATA_DIR is used only to import T-465's and T-738's code as catch_up.py does. Nothing is written.

Worlds (times in ms; wearer codas 0.75 s with gaps theta * (1 s + Exp(3 s)); other codas 0.4 s):
- tempo: bouts of 8 wearer codas share a tempo theta ~ lognormal(0, 0.5); in each wearer gap, with probability
  0.8, an other coda ends at E + theta * U(0.5, 3) s, wherever that falls.
- foresight: theta = 1; with probability 0.8 an other coda ends at the next wearer start minus U(2, 4) s, if
  that is after E. The caller knows when the wearer will restart.
- unmarked: theta = 1; other codas begin every 1-10 s at random; a wearer coda starting 0.25-2 s after the latest
  other end in its pause is produced (its end anchors the next gap) but not annotated.
- mislabelled: as unmarked, but such a coda is annotated as another voice (Focal 0).
"""

import math
import random
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import catch_up as cu                                    # noqa: E402

BOUTS, PER, TAGS = 60, 8, 4


def world(oc, kind, seed):
    rng = random.Random(seed)
    ms = oc.U // 1000
    rows, dates = [], {}
    for k in range(TAGS):
        tag, line = f"syn{k}", 0
        dates[tag] = f"2020-01-{k + 1:02d}"

        def coda(start, focal, clicks):
            nonlocal line
            line += 1
            gap = "0.25" if clicks == 4 else "0.2"
            rows.append(oc.make_row(k * 100000 + line, tag, clicks, [gap] * (clicks - 1), start * ms, focal, dates[tag]))

        ends = []
        if kind in ("unmarked", "mislabelled"):
            s = 10_000
            for _ in range(BOUTS * PER * 3):
                s += rng.randint(1000, 10000)
                coda(s, 0, 3)
                ends.append(s + 400)
        t = 10_000
        for _ in range(BOUTS):
            theta = rng.lognormvariate(0, 0.5) if kind == "tempo" else 1.0
            wear = []
            for _ in range(PER):
                wear.append(t)
                t += 750 + round(theta * (1000 + rng.expovariate(1 / 3000)))
            for a, b in zip(wear, wear[1:]):
                E = a + 750
                if kind == "tempo" and rng.random() < 0.8:
                    coda(E + round(theta * rng.uniform(500, 3000)) - 400, 0, 3)
                elif kind == "foresight" and rng.random() < 0.8:
                    end = b - rng.randint(2000, 4000)
                    if end > E:
                        coda(end - 400, 0, 3)
            prev_end = None
            for s in wear:
                hidden = False
                if kind in ("unmarked", "mislabelled") and prev_end is not None:
                    j = bisect_right(ends, s) - 1
                    hidden = j >= 0 and ends[j] > prev_end and 250 < s - ends[j] <= 2000
                if not hidden:
                    coda(s, 1, 4)
                elif kind == "mislabelled":
                    coda(s, 0, 4)
                prev_end = s + 750
            t += 40_000
    return rows, dates


def main():
    data = Path(sys.argv[1])
    m, oc = cu.load(data)
    for kind in ("tempo", "foresight", "unmarked", "mislabelled"):
        for seed in (1, 2, 3):
            rows, dates = world(oc, kind, seed)
            ivs, _, ctx = oc.build(rows, dates, set(), censor_flags=True)
            own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
            C = cu.comp(oc, cu.design(ivs, oc.risk_sets(ivs), cu.tags_from(oc, ctx, own)))
            b = oc.fit_w(C)
            c = cu.catch_up(C, b)[0]
            print(f"{kind} world, seed {seed}: {len(ivs)} intervals; HR b0 {math.exp(b[0]):.3f}, b1 {math.exp(b[1]):.3f}, "
                  f"b2 {math.exp(b[2]):.3f}, b3 {math.exp(b[3]):.3f}; C {'undefined' if c is None else f'{c:.3f}'}")


if __name__ == "__main__":
    main()
