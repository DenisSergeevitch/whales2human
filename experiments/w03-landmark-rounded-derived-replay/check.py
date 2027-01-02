"""Cross-check rounded W03 replays using rational boundary partitions."""

from fractions import Fraction
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parent


def rounded_cell(value, step):
    tick, remainder = divmod(value, step)
    if remainder * 2 >= step:
        tick += 1
    center = tick * step
    half = Fraction(step, 2)
    return center, (center - half, center + half)


def cell_samples(cell, boundaries):
    """One witness from each distinct region, plus attainable boundaries."""
    low, high = cell
    edges = sorted({low, high, *(b for b in boundaries if low < b < high)})
    return edges[:-1] + [(left + right) / 2 for left, right in zip(edges, edges[1:])]


def independent(row, step, encoding):
    lag, margin = Fraction(row["lag_ms"]), Fraction(row["margin_ms"])
    b, b_cell = rounded_cell(lag, step)
    if encoding == "events":
        a, a_cell = rounded_cell(lag - margin, step)
        outcomes = {x <= 250 < y for x in cell_samples(b_cell, [250])
                    for y in cell_samples(a_cell, [250])}
    else:
        m, m_cell = rounded_cell(margin, step)
        a = b - m
        boundaries = [250, *(250 + endpoint for endpoint in m_cell)]
        outcomes = {x <= 250 < x - y for x in cell_samples(b_cell, boundaries)
                    for y in cell_samples(m_cell, [x - 250])}
    return b <= 250 < a, a > 250, outcomes.pop() if len(outcomes) == 1 else None


def main():
    scorer = runpy.run_path(str(ROOT / "score.py"))
    rows = scorer["read_rows"]()
    results = scorer["decisions"](rows)
    for row in rows:
        key = (row["date"], row["recording"], row["earlier"], row["later"])
        for (step, encoding), actual in results[key][2].items():
            expected = independent(row, step, encoding)
            if actual != expected:
                raise ValueError(f"{key}, {step}, {encoding}: {actual} != {expected}")
    scorer["summarize"](results)
    print("OK: independent rational replay agrees for all 19 published pairs.")


if __name__ == "__main__":
    main()
