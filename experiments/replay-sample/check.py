"""Check the replay records against the guide. Standard library only.

Usage: python3 -I experiments/replay-sample/check.py GUIDE [LOGS]

GUIDE is experiments/README.md at the pinned commit. Each quoted expectation
must occur in its own section and equal the quoted output at the stated
precision. With LOGS, a folder of RANK.log files, each printed output must
also occur in its log.
"""
import csv
import math
import pathlib
import re
import sys
from decimal import Decimal, InvalidOperation

HERE = pathlib.Path(__file__).parent
NUM = re.compile(r"[-+−]?(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
PLAIN = re.compile(r"[-+−]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")  # commas separate CSV fields


def value(text):
    try:
        return Decimal(text.replace(",", "").replace("−", "-").rstrip("."))
    except InvalidOperation:
        return None


def agrees(token, line):
    """Does any number in the line equal the token at the token's precision?"""
    found = NUM.search(token)
    want = value(found.group()) if found else None
    if want is None:
        return None
    half = Decimal(1).scaleb(want.as_tuple().exponent) / 2
    for scale in (1, 100, 1000, Decimal("0.01"), Decimal("0.001")):
        for text in NUM.findall(line) + PLAIN.findall(line):
            got = value(text)
            if got is not None and abs(abs(got * scale) - abs(want)) <= half:
                return "yes" if scale == 1 else f"x{scale}"
    return "no"


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    mid, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (mid - half) / d, (mid + half) / d


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main():
    guide = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    logs = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else None
    parts = re.split(r"(?m)^## ", guide)[1:]
    flat = lambda s: re.sub(r"\s+", " ", s)
    sample = {r["rank"]: flat(parts[int(r["section"]) - 1]) for r in read("sample.csv")}
    rows, bad, by_hand = read("numbers.csv"), 0, []
    for r in rows:
        if r["guide"] not in sample[r["rank"]] or r["stated"] not in r["guide"]:
            bad += 1
            print("not in guide", r)
        if logs and r["how"] == "printed":
            log = flat((logs / f"{r['rank']}.log").read_text(encoding="utf-8", errors="replace"))
            if r["output"] not in log:
                bad += 1
                print("not in log", r)
        result = agrees(r["stated"], r["output"])
        if result is None or result == "no":
            by_hand.append(r)
    print(f"{len(rows)} values, {bad} quotes missing, {len(rows) - len(by_hand)} agree by arithmetic, "
          f"{len(by_hand)} read by hand")
    for r in by_hand:
        print("  ", r["rank"], "|", r["stated"], "|", r["output"])
    classes = [r["class"] for r in read("sections.csv")]
    total = len(classes)
    print(" ".join(f"{c} {classes.count(c)}" for c in "ABCDE"), "of", total)
    for label, k in (("A or B", total - sum(c in "CDE" for c in classes)), ("C", classes.count("C"))):
        low, high = wilson(k, total)
        print(f"{label} {k}/{total}, Wilson 95% {100 * low:.1f} to {100 * high:.1f}%")


if __name__ == "__main__":
    main()
