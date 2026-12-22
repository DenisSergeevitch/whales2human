"""Compare the two replays of #349 and summarize excerpt influence."""
from math import isfinite
from pathlib import Path
import sys


def read(path):
    heading, *rows = Path(path).read_text(encoding="utf8").splitlines()
    if heading.split() != "scenario n yes history pace reverse phase".split():
        raise ValueError("Wrong header")
    data = {}
    for row in rows:
        key, n, yes, *values = row.split()
        loss = tuple(map(float, values))
        if key in data or len(loss) != 4 or not all(isfinite(x) and 0 <= x <= 1 for x in loss):
            raise ValueError(row)
        data[key] = (int(n), int(yes), loss)
    return data


def verify(left, right):
    if left.keys() != right.keys() or len(left) != 51:
        raise ValueError("Expected 51 matching scenarios")
    for key, (n, yes, loss) in left.items():
        other = right[key]
        if (n, yes) != other[:2] or any(abs(x-y) > 1e-9 for x, y in zip(loss, other[2])):
            raise ValueError(key)
    by_tag = {}
    for key, (n, _, _) in left.items():
        if key.startswith("omit:"):
            # One view per day. A tag with only one REC vanishes on deletion.
            by_tag.setdefault(key[5:11], []).append(key)
    if len(by_tag) != 7 or sum(map(len, by_tag.values())) != 40:
        raise ValueError("Unexpected excerpt grouping")
    print("51 scenarios agree")
    for preserve in (True, False):
        gains = []
        for keys in by_tag.values():
            if (len(keys) > 1) == preserve:
                for key in keys:
                    base, pace, _, _ = left[key][2]
                    gains.append((base - pace, key))
        print("All dates" if preserve else "Date lost", len(gains),
              "nonpositive", sum(x <= 0 for x, _ in gains))
        for x, key in (min(gains), max(gains)):
            print(key, f"{x:+.9f}")


if __name__ == "__main__":
    verify(read(sys.argv[1]), read(sys.argv[2]))
