"""Independent reader and explicit enumeration of the primary panel. Standard library."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import groupby


def read(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
            raise ValueError("S03 version")
    with open(path, encoding="utf-8-sig") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: (r["date"], int(r["codanum"])))
    for day, records in groupby(rows, lambda r: r["date"]):
        if day in ("20230410", "20230502"):
            continue
        counts = []
        for r in records:
            gaps = [float(v) for k, v in r.items() if k.startswith("ICI") and v]
            if len(gaps) >= 2 and min(gaps) > 0:
                counts.append(len(gaps)+1)
        if len(counts) >= 20:
            short = [counts[0]]
            for x in counts:
                if x < short[-1]-1 or x > short[-1]+1:
                    short.append(x)
            if len(short) >= 8:
                yield short


def enumerate_words(seq):
    remaining = defaultdict(Counter)
    for i in range(1, len(seq)):
        remaining[seq[i-1]][seq[i]] += 1
    out = Counter()
    path = [seq[0]]

    def visit():
        if len(path) == len(seq):
            out[sum(p == q for p, q in zip(path[2:], path))] += 1
            return
        edges = remaining[path[-1]]
        for destination in edges:
            if edges[destination]:
                edges[destination] -= 1
                path.append(destination)
                visit()
                path.pop()
                edges[destination] += 1

    visit()
    return out


def main():
    actual = visits = 0
    h = {0: 1}
    for seq in read(sys.argv[1]):
        actual += sum(seq[i] == seq[i-2] for i in range(2, len(seq)))
        table = enumerate_words(seq)
        visits += sum(table.values())
        updated = Counter()
        for x in table:
            for y in h:
                updated[x+y] += h[y]*table[x]
        h = updated
    print(visits, "daily paths enumerated,", actual, "returns")
    print("joint histogram sha256", hashlib.sha256(str(sorted(h.items())).encode()).hexdigest())
    p = sum(v for k, v in h.items() if k >= actual)/sum(h.values())
    print(f"upper tail {p:.9f}")


if __name__ == "__main__":
    main()
