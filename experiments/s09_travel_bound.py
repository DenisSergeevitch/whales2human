"""Audit #68's published within-receiver lags, in milliseconds."""

import hashlib
import re
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path


BUOYS = "ABCD"
REPORT = Path(__file__).resolve().parents[1] / "theories/failed/s09-arrival-order.md"
REPORT_BLOB = "1cc21784f9380657098533b42d0dc2676e94f8a8"
NUMBER = r"[+-]?\d+\.\d+"


def delays():
    raw = REPORT.read_bytes().replace(b"\r\n", b"\n")
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if blob != REPORT_BLOB:
        raise ValueError(f"Unexpected #68 report blob {blob}")
    report = raw.decode("utf-8").replace("−", "-")

    elements = {}
    pooled = {}
    for line in report.splitlines():
        if not re.match(r"^\| [A-D] \| ", line):
            continue
        buoy, _, _, values, pick = (cell.strip() for cell in line.split("|")[1:-1])
        picks = [D(value) for value in values.split(", ")]
        if len(picks) != 4 or buoy in elements:
            raise ValueError(f"Unexpected element row at buoy {buoy}")
        elements[buoy] = (min(picks), max(picks))
        pooled[buoy] = (D(pick), D(pick))
    if set(pooled) != set(BUOYS):
        raise ValueError("Incomplete four-buoy table")

    def published_list(pattern):
        match = re.search(pattern, report)
        if not match:
            raise ValueError(f"Published list missing: {pattern}")
        values = [D(value) for value in re.findall(NUMBER, match[1])]
        return dict(zip(BUOYS, ((value, value) for value in values), strict=True))

    earlier = published_list(r"gave N minus E of ([^\n]+?) ms\.")
    next_e = published_list(r"gives N minus E of ([^\n]+?) ms at A–D\.")

    # Recompute the specific joint nearby-peak substitution requested in review.
    peaks = re.search(
        r"Other detected peaks within 30 ms of E were at "
        rf"A ({NUMBER}), C {NUMBER} and D ({NUMBER}) ms\. "
        rf"For N they were at A ({NUMBER}) and",
        report,
    )
    if not peaks:
        raise ValueError("Published nearby-peak shifts missing")
    a_e, d_e, a_n = map(D, peaks.groups())
    nearby = pooled.copy()
    nearby["A"] = tuple(value + a_n - a_e for value in pooled["A"])
    nearby["D"] = tuple(value - d_e for value in pooled["D"])
    return {
        "selected pooled": pooled,
        "selected elements": elements,
        "earlier reversal": earlier,
        "next E": next_e,
    }, nearby


def score(intervals, budget):
    latest_lower = max(lo - budget for lo, _ in intervals.values())
    earliest_upper = min(hi + budget for _, hi in intervals.values())
    span = max(D(0), latest_lower - earliest_upper)
    negative = "".join(b for b, (_, hi) in intervals.items() if hi + budget < 0)
    positive = "".join(b for b, (lo, _) in intervals.items() if lo - budget > 0)
    shifts = (-latest_lower, -earliest_upper) if latest_lower > earliest_upper else None

    # Independent pairwise check: force the closest possible lag difference
    # separately for each pair of receivers and take the strongest constraint.
    pair_floor = max(
        max(D(0), a[0] - b[1] - 2 * budget, b[0] - a[1] - 2 * budget)
        for a, b in combinations(intervals.values(), 2)
    )
    if span != pair_floor:
        raise AssertionError((span, pair_floor))
    return span, negative, positive, shifts


def audit(name, intervals):
    print(f"\n{name}")
    print("omit,budget_ms,span_floor_ms,travel_floor_ms,e_to_n_witnesses,"
          "n_to_e_witnesses,reversal_common_shift_open_ms,"
          "common_lag_budget_ms,e_to_n_budget_ms,n_to_e_budget_ms")
    for omitted in ("", *BUOYS):
        kept = {b: v for b, v in intervals.items() if b != omitted}
        nominal_span, _, _, _ = score(kept, D(0))
        common_lag_budget = nominal_span / 2
        e_to_n_budget = max(D(0), max(-hi for _, hi in kept.values()))
        n_to_e_budget = max(D(0), max(lo for lo, _ in kept.values()))
        for budget in (D(0), D(10), D(30)):
            span, negative, positive, shifts = score(kept, budget)
            shift_text = f"({shifts[0]} .. {shifts[1]})" if shifts else "empty"
            print(f"{omitted or 'none'},{budget},{span},{span / 2},"
                  f"{negative or '-'},{positive or '-'},{shift_text},"
                  f"{common_lag_budget},{e_to_n_budget},{n_to_e_budget}")


def audit_associations(pooled, next_e, nearby):
    print("\npost hoc pulse association and peak sensitivity")
    print("use_next_e_at,travel_floor_0_ms,travel_floor_10_ms,"
          "e_to_n_witnesses_10_ms,n_to_e_witnesses_10_ms")
    for choices in product((False, True), repeat=len(BUOYS)):
        replaced = "".join(b for b, use_next in zip(BUOYS, choices) if use_next)
        intervals = {b: (next_e if b in replaced else pooled)[b] for b in BUOYS}
        nominal, _, _, _ = score(intervals, D(0))
        span, negative, positive, _ = score(intervals, D(10))
        print(f"{replaced or 'none'},{nominal / 2},{span / 2},"
              f"{negative or '-'},{positive or '-'}")

    audit("post hoc nearby peaks at A and D", nearby)


if __name__ == "__main__":
    cases, nearby = delays()
    for case, bounds in cases.items():
        audit(case, bounds)
    audit_associations(cases["selected pooled"], cases["next E"], nearby)
