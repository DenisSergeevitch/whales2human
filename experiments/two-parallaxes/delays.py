"""T-4953 follow-up. Clock checks conditional on valid fastest-path geometry.

Following @abarsegov's check in discussion 8184513194. A delay is the time since the corresponding fastest arrival in ms.
The two mark errors (±2 ms) are additional. Supply the A and B delays at
both stations, always in that order. Original source labels stay fixed.
"""

import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from certificate import GAPS, NEAR, down, load_picks, margin
from parallax import best_grid, collect


@dataclass(frozen=True)
class Clock:
    p: int
    q: int
    gp: int  # maximum B-minus-A gap in ticks at P
    gq: int  # minimum B-minus-A gap in ticks at Q
    length: F  # lower bound on 1450 times extra travel time, in metres

    @property
    def upper(self):
        # At 15 ms, 4 + (1470 * 15 + 20000) / 1450 = 33 ms.
        return 1000 * self.length / 1450 - 33 - F(self.gp, 16)

    @property
    def lower(self):
        return 33 - F(self.gq, 16)

    def scores(self, delta_p, delta_q):
        """Signed timing scores for A→B at P and B→A at Q. Use Δ instead of D."""
        return (margin(self.length, self.gp, late=delta_p), margin(F(0), -self.gq, late=-delta_q))

    def passes(self, delta_p, delta_q):
        return delta_p < self.upper and delta_q > self.lower

    def measured(self, delays):
        """Evaluate exact (A, B) delays by station. No absolute-delay cut here."""
        if set(delays) != {self.p, self.q}:
            raise ValueError("Both station IDs are required")
        ap, bp = delays[self.p]
        aq, bq = delays[self.q]
        if any(type(x) not in (int, F) or x < 0 for x in (ap, bp, aq, bq)):
            raise ValueError("Use nonnegative exact delays in ms")
        return self.scores(ap - bp, aq - bq)


def clock(picks, case):
    # Keep the original stations, observed ordering, adverse 64-tick re-picks
    # and the coupled four-channel coefficient. Never reorder after correction.
    p = NEAR[case]
    (q,) = (d for d in GAPS[case] if d != p)
    length = 250 * best_grid(collect(picks, case))
    return Clock(p, q, GAPS[case][p] + 64, GAPS[case][q] - 64, length)


def show(timing, delays):
    ab, ba = timing.measured(delays)
    dp, dq = (delays[d][0] - delays[d][1] for d in (timing.p, timing.q))
    passed = timing.passes(dp, dq)
    assert passed == (min(ab, ba) > 15)
    print(
        f"  delta{timing.p}={dp} delta{timing.q}={dq} "
        f"AB={down(ab, 6)} BA={down(ba, 6)} both>15={passed}"
    )


def milliseconds(text):
    try:
        value = F(text)
    except (ValueError, ZeroDivisionError) as error:
        raise argparse.ArgumentTypeError("expected a finite number of milliseconds") from error
    if value < 0:
        raise argparse.ArgumentTypeError("individual delays must be nonnegative")
    return value


def main():
    if not __debug__:
        raise RuntimeError("enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", type=int, choices=tuple(GAPS), nargs="?")
    for d in (384, 705):
        cli.add_argument(
            f"--at-{d}", type=milliseconds, nargs=2, metavar=("A", "B"), help="delays in ms"
        )
    args = cli.parse_args()
    supplied = [args.case is not None, args.at_384 is not None, args.at_705 is not None]
    if any(supplied) and not all(supplied):
        cli.error("Provide a case and both --at-384 A B and --at-705 A B, or omit all three")
    picks = load_picks(Path(__file__).with_name("lags.csv"))
    print("Conditional on fastest-path geometry. All times in ms. Delta = delay A minus delay B.")
    for case in GAPS if args.case is None else [args.case]:
        t = clock(picks, case)
        print(f"case {case} P={t.p} Q={t.q} gP={F(t.gp, 16)} gQ={F(t.gq, 16)} Wmin={t.length} m")
        print(f"  strict: delta{t.p} < {t.upper} and delta{t.q} > {t.lower}")
        if args.case is None:
            print("  Original adverse corner (A,B) at P=(25,0), Q=(0,25)")
            show(t, {t.p: (25, 0), t.q: (0, 25)})
            print("  Hypothetical equal delays at P=(40,40), Q=(60,60)")
            show(t, {t.p: (40, 40), t.q: (60, 60)})
            print("  Hypothetical unequal delays at P=(40,0), Q=(60,60)")
            show(t, {t.p: (40, 0), t.q: (60, 60)})
        else:
            try:
                show(t, {384: args.at_384, 705: args.at_705})
            except ValueError as exc:
                cli.error(str(exc))
    print("Scores rounded down. Equality or a failed inequality leaves this test inconclusive.")


if __name__ == "__main__":
    main()
