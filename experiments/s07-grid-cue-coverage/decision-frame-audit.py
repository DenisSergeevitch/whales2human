"""After-scoring audit of the decision-frame exclusion and support ceiling."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path
from runpy import run_path


BANDS = {"recent": (200_000, 800_000), "earlier": (1_200_000, 1_800_000)}


def audit(table, audio):
    checker = run_path(str(Path(__file__).with_name("check.py")))
    crops, marks = checker["load"](table, audio)
    components = checker["reconstruction"](crops)
    intervals = [[(start, stop) for _, start, stop in members] for members in components]
    wearer = [time for time, _, role in marks if role == "1.0"]
    others = [(time, line) for time, line, role in marks if role == "0.0"]
    other_times = [time for time, _ in others]
    risk, covered = 0, 0
    tallies = {band: Counter() for band in BANDS}
    earlier_candidate_rows, earlier_candidate_components = set(), set()
    for t in range(0, 26_800_000_000, 200_000):
        preceding = bisect_right(wearer, t) - 1
        if preceding < 0 or not 1_000_000 <= t - wearer[preceding] <= 8_000_000:
            continue
        risk += 1
        frame = t * 3 // 25
        matching = [(i, spans) for i, spans in enumerate(intervals)
                    if any(start <= frame < stop for start, stop in spans)]
        if len(matching) > 1:
            raise ValueError("Decision frame belongs to multiple PCM components")
        covered += bool(matching)
        for band, (young, old) in BANDS.items():
            left = bisect_right(other_times, t - old)
            right = bisect_right(other_times, t - young)
            cues = others[left:right]
            if not cues:
                continue
            count = tallies[band]
            if not matching:
                count["no_frame"] += 1
                continue
            part, spans = matching[0]
            count["decision_frame"] += 1
            single = any(start <= round(Fraction(onset * 3, 25)) - 240 and frame <= stop
                         for onset, _ in cues for start, stop in spans)
            if single:
                count["one_crop"] += 1
            elif band == "earlier":
                earlier_candidate_rows.update(line for _, line in cues)
                earlier_candidate_components.add(part)
    print(f"Risk clocks: {risk}; decision frame: {covered}; no decision frame: {risk-covered}")
    for band, count in tallies.items():
        witnessed = count["decision_frame"]
        missing = count["no_frame"]
        one_crop = count["one_crop"]
        print(f"{band}: {witnessed+missing} cue-positive risk clocks; {missing} no decision frame; "
              f"{one_crop}/{witnessed} one crop; joining could add at most {witnessed-one_crop} clocks")
    print(f"Earlier support ceiling: {len(earlier_candidate_rows)} distinct cue rows "
          f"in {len(earlier_candidate_components)} components")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("audio", type=Path)
    args = parser.parse_args()
    audit(args.table, args.audio)
