"""Compares the regular trains that the authors of S299R leave out with the other regular trains of the same whale.

  python3 -I experiments/norway-trains/fragments.py Supplement_data.csv

For each column: the whales with at least five trains of either sort, in how many of them the median of the doubtful trains is lower or higher,
and the median over these whales of both medians. Only the Python standard library."""
import collections, importlib.util, statistics, sys
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("copies", Path(__file__).resolve().with_name("copies.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)
COLUMNS = {"duration": "length, s", "ICI_first": "first interval, s", "zpeak0": "level of the first click, dB", "rms1_25": "low-band sound, dB", "odba_rms": "movement (ODBA)",
           "depth_first": "depth at the start, m", "pausedur": "pause after it, s"}


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(print(__doc__))
    head, rows, at = C.table(sys.argv[1])
    get = lambda r, c: r[at[c]].strip('"')
    trains = [i for i, r in enumerate(rows) if get(r, "label") == "RC"]
    weak = C.chosen(rows, at)["trains"]
    print(f"{len(trains):,} regular trains, {len(weak):,} doubtful, {sum(float(get(rows[i], 'ClickN')) == 1 for i in weak)} of them a single click")
    print(f"{'':30} whales  lower  higher  doubtful  others")
    for name, words in COLUMNS.items():
        values = collections.defaultdict(lambda: ([], []))
        for i in trains:
            if get(rows[i], name) not in ("NA", "NaN", "", "Inf", "-Inf"):
                values[get(rows[i], "ind")][i in weak].append(float(get(rows[i], name)))
        pairs = [(statistics.median(doubtful), statistics.median(others)) for others, doubtful in values.values() if min(len(doubtful), len(others)) >= 5]
        a, b = (statistics.median(x) for x in zip(*pairs))
        print(f"{words:30} {len(pairs):6} {sum(x < y for x, y in pairs):6} {sum(x > y for x, y in pairs):7} {a:9.2f} {b:7.2f}")


if __name__ == "__main__":
    main()
