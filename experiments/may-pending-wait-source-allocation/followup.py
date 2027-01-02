"""Apply the reviewer's reference-deletion votes to the pinned May timing sets."""

import runpy
from decimal import Decimal
from pathlib import Path

# The review supplies the new vote signs. This replay uses no acoustic inputs.
REPORTED_MARGIN = {"70017.2": "-0.393768", "70017.3": "-0.103100"}
TARGET = (70018, 3, 70017)
GUARDS = (9, 12)
WIDTHS = (30, 75)


def main():
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    cases, acoustic = scorer["load"]()
    assert len(cases) == 12
    delta, = [value for _, c, k, b, value in cases if (c, k, b) == TARGET]
    lost_credit = delta / len(cases)
    assert lost_credit == Decimal("11.07721780")

    for guard in GUARDS:
        original = scorer["bounds"](cases, acoustic, guard)
        assert [round(Decimal(v), 2) for v in original["range"]] == [
            Decimal("11.55"), Decimal("24.83")
        ]
        full_case = next(row for row in original["cases"] if tuple(row[1:4]) == TARGET)
        assert full_case[-1] == ["original"]
        keys = [(*TARGET, width, guard) for width in WIDTHS]
        for key in keys:
            row = acoustic[key]
            assert row["status"] == "ok"
            assert Decimal(row["B_margin"]) > 0 and Decimal(row["C_margin"]) > 0

        for deleted, margin in REPORTED_MARGIN.items():
            assert Decimal(margin) < 0
            adjusted = acoustic.copy()
            for key in keys:
                # Apply the reported reversal at both widths. Only the sign enters the scorer.
                adjusted[key] = dict(acoustic[key], B_margin="-1")
            result = scorer["bounds"](cases, adjusted, guard)
            case = next(row for row in result["cases"] if tuple(row[1:4]) == TARGET)
            assert case[-1] == ["both C"]
            assert len(result["cases"]) == len(cases)
            assert result["counts"] == {"original": 11, "swap": 7, "both B": 7, "both C": 8}
            lower, upper = (Decimal(v) for v in result["range"])
            for old, new in zip(original["range"], (lower, upper)):
                assert abs(Decimal(old) - new - lost_credit) < Decimal("1e-24")
            assert (round(lower, 2), round(upper, 2)) == (Decimal("0.47"), Decimal("13.75"))
            print(f"Guard {guard} ms, omit {deleted}: {lower:+.2f} to {upper:+.2f} ms")
    print("PASS conditional timing replay on 12 sets")


if __name__ == "__main__":
    main()
