"""Post hoc check of W03 rounding on a shared absolute 50 ms grid."""

from fractions import Fraction
from math import floor
from pathlib import Path
import runpy

STEP = 50
HALF = Fraction(STEP, 2)
DEADLINE = 250


def round_mark(mark):
    return STEP * floor((mark + HALF) / STEP)


def event_disposition(b, a):
    # Partition the possible raw A1 residual within its half-open cell.
    edges = sorted({-HALF, HALF, *(edge for edge in (
        b - HALF - DEADLINE, b + HALF - DEADLINE,
        a - HALF - DEADLINE, a + HALF - DEADLINE,
    ) if -HALF < edge < HALF)})
    outcomes = set()
    for left, right in zip(edges, edges[1:]):
        for anchor in (left, (left + right) / 2):
            cutoff = DEADLINE + anchor
            if b - HALF <= cutoff < a + HALF:
                outcomes.add("positive")
            if cutoff < b + HALF or a - HALF <= cutoff:
                outcomes.add("negative")
    return outcomes.pop() if len(outcomes) == 1 else "ambiguous"


def lag_disposition(lag, margin):
    # A2 has rounded offset lag - margin. Both raw offsets share
    # the same A1 error, so feasibility requires a common anchor.
    slack = DEADLINE - lag
    second_threshold = slack + margin
    if slack >= STEP and second_threshold <= -STEP:
        return "positive"
    lower_anchor = max(-HALF, -HALF - slack)
    upper_anchor = min(HALF, HALF - second_threshold)
    return "ambiguous" if lower_anchor < upper_anchor else "negative"


def phase_cells(lag, a2):
    # At phase zero the raw A1 sits at the lower edge of its rounded bin.
    edges = sorted({0, STEP, (-lag) % STEP, (-a2) % STEP})
    for left, right in zip(edges, edges[1:]):
        anchor = (left + right) / 2 - HALF
        b = round_mark(anchor + lag) - round_mark(anchor)
        a = round_mark(anchor + a2) - round_mark(anchor)
        yield right - left, b, a


def main():
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    rows = scorer["read_rows"]()
    checked = 0
    always_negative = 0
    observed = {}
    for row in rows:
        lag = Fraction(row["lag_ms"])
        a2 = lag - Fraction(row["margin_ms"])
        positive_phase = Fraction(0)
        dispositions = set()
        for width, b, a in phase_cells(lag, a2):
            by_event = event_disposition(b, a)
            by_lag = lag_disposition(b, b - a)
            if by_event != by_lag:
                raise ValueError(f"Shared-grid encodings disagree for rounded offsets {(b, a)}")
            checked += 1
            dispositions.add(by_event)
            if by_event == "positive":
                positive_phase += width
        always_negative += dispositions == {"negative"}
        if row["both_split"] == "1":
            observed[f'{row["earlier"]}/{row["later"]}'] = positive_phase / STEP

    expected = {"1784/1785": Fraction(0), "1917/1918": Fraction("0.089832"),
                "A6/b6": Fraction("0.432")}
    if (checked, always_negative, observed) != (57, 16, expected):
        raise ValueError(f"Unexpected shared-grid result: {checked}, {always_negative}, {observed}")
    print(f"Encodings agree on {checked} phase cells. {always_negative}/{len(rows)} pairs always negative.")
    for pair, fraction in observed.items():
        print(f"{pair}: {float(100 * fraction):g}% definite positive over grid phase")


if __name__ == "__main__":
    main()
