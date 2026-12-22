"""Compare the two independently built lists without assuming the same order."""
import csv
import sys


def load(path):
    rows = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.reader(f, delimiter="\t"):
            key = (r[0], r[1])
            if len(r) != 17 or key in rows:
                raise ValueError((key, "check fields or duplicate"))
            rows[key] = r
    return rows


def compare(left, right):
    a, b = load(left), load(right)
    if not a or a.keys() != b.keys():
        raise ValueError(("missing or different cases", sorted(a.keys() ^ b.keys())[:10]))
    for key in a:
        for k, (v, w) in enumerate(zip(a[key], b[key])):
            same = abs(float(v)-float(w)) <= 1e-12 if k in (6, 9, 10) else v == w
            if not same:
                raise ValueError((key, k+1, v, w))
    print(f"Matched {len(a)} unique cases across all 17 fields (probability tolerance 1e-12).")


if __name__ == "__main__":
    compare(*sys.argv[1:])
