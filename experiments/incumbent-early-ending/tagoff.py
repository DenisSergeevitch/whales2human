"""Repeat the first-role analysis with the sw106a tag-off cutoff from #4389."""

import argparse
from pathlib import Path
import runpy

CUTOFF_SECONDS = 30625
TAG = "sw106a"
DATE = "2014-04-16"
LARGEST_DATE = "2015-03-02"


def summary(analyses, cases):
    result, _ = analyses(cases)
    base, added = result["brier"]
    return (f'{result["issued"]} issued, {result["scored"]} scored, '
            f'Brier {base:.6f} -> {added:.6f}, gain {result["gain"]:+.6f}')


def main(input_path):
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    read, build, analyses = (scorer[name] for name in ("read", "build", "analyses"))
    decimal, row_type, horizon = (scorer[name] for name in ("D", "Row", "HORIZON"))
    cutoff = decimal(CUTOFF_SECONDS)
    records, _ = read(input_path)
    clipped = {
        rec: [
            row_type(row.key, row.start, row.role,
                     tuple(click for click in row.clicks if click < cutoff))
            for row in rows if row.start < cutoff
        ] if rec.startswith(TAG) else rows
        for rec, rows in records.items()
    }

    def window_before_release(case):
        return case["date"] != DATE or decimal(case["t"]) + horizon < cutoff

    def omit_largest(cases):
        return [case for case in cases if case["date"] != LARGEST_DATE]

    for name, margin in (("Main", ".04"), ("Strict", ".08")):
        original, _ = build(records, decimal(margin))
        # Select pairs and labels in the original sequence, then discard windows
        # that reach the cutoff. Separately replay on the truncated recs to
        # confirm that no pre-cut opportunity, reference or outcome changes.
        retained = [case for case in original if window_before_release(case)]
        rebuilt, _ = build(clipped, decimal(margin))
        if retained != [case for case in rebuilt if window_before_release(case)]:
            raise ValueError(f"{name}: truncation changed a retained case")
        overlap = [case for case in retained if case["x"][0] == 1]
        staggered = [case for case in retained if case["x"][0] == 0]
        result, _ = analyses(retained)
        negative = sum(day["interaction"] < 0 for day in result["dates"].values()
                       if day.get("gain") is not None)
        print(f"{name} original: {summary(analyses, original)}")
        print(f"{name} cut: {summary(analyses, retained)}")
        print(f"{name} original without 2 March: {summary(analyses, omit_largest(original))}")
        print(f"{name} cut without 2 March: {summary(analyses, omit_largest(retained))}")
        print(f"{name} cut shortfalls: {sum(case['x'][1] > 0 for case in overlap)}/{len(overlap)} overlap, "
              f"{sum(case['x'][1] > 0 for case in staggered)}/{len(staggered)} staggered; "
              f'{result["supported_dates"]} qualifying dates, {negative}/{result["fitted_dates"]} negative interactions')
    print("Original-sequence and truncated-tail selections agree")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    main(parser.parse_args().input)
