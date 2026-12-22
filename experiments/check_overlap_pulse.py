"""Compare candidate centers and optionally the earlier #242 decisions."""
import csv
import sys


def cases(path, width):
    result = {}
    with open(path, encoding="utf-8", newline="") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            if len(row) != width:
                raise ValueError(("wrong field count", row[:5]))
            if "_Coda_" not in row[0]:
                if width == 13:
                    continue
                raise ValueError(row[0])
            key = tuple(row[:2])
            if key in result:
                raise ValueError(("duplicate", key))
            result[key] = row
    if not result:
        raise ValueError("no S04 cases")
    return result


def check(first, second, earlier=None):
    a, b = cases(first, 11), cases(second, 11)
    if a != b:
        raise ValueError([k for k in a.keys() | b.keys() if a.get(k) != b.get(k)])
    print("Agreed on", len(a), "decisions including all four peak lists at .70")
    if earlier:
        old = cases(earlier, 13)
        if old.keys() != a.keys():
            raise ValueError("Different S04 rows")
        for k, row in a.items():
            if row[:5] != old[k][:5] or int(row[5] != "NA") != int(old[k][5]):
                raise ValueError(("changed decision", k))
        print("Matched #242 roles by row, positions and next-mark availability.")


if __name__ == "__main__":
    check(*sys.argv[1:])
