"""Check every paired decision and optionally the earlier B-only prefix audit."""
import csv
import sys
from collections import Counter


def read(path):
    rows = {}
    with open(path, newline="", encoding="utf-8") as stream:
        for row in csv.reader(stream, delimiter="\t"):
            if len(row) != 13 or row[0] in rows:
                raise ValueError(("width or duplicate", row[:2]))
            rows[row[0]] = row
    if not rows:
        raise ValueError("No observations")
    return rows


def check(first, second, previous=None):
    a, b = read(first), read(second)
    if a != b:
        raise ValueError([key for key in a.keys() | b.keys() if a.get(key) != b.get(key)])
    print("Both calculations agree on", len(a), "B pairs and all 13 fields")
    print("Matched A and full", *(sum(int(r[j]) for r in a.values()) for j in (9, 10)))
    local = [r for r in a.values() if r[8] != "NA"]
    print("Post hoc sign agreement on local cues", sum(r[5] == r[8] for r in local), "of", len(local))
    if previous:
        with open(previous, encoding="utf-8") as stream:
            old = Counter((r[3], r[5], r[6], r[7], r[8]) for r in map(str.split, stream)
                          if r[:2] == ["prefix", "pair"])
        current = Counter((*r[:3], str(int(r[11] != "NA")), str(int(r[12] != "NA")))
                          for r in a.values())
        if current != old:
            raise ValueError("B matching or target availability changed since #242")
        print("Agreed with #242 on lines, positions and both continuation flags")


if __name__ == "__main__":
    check(*sys.argv[1:])
