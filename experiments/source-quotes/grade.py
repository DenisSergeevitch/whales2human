"""Score the readers' grades against the frozen rules."""
import csv
import math
import pathlib

HERE = pathlib.Path(__file__).parent
BAD = {"minor", "major"}


def table(name):
    with open(HERE / name) as f:
        return list(csv.DictReader(f))


def tail(k, n, p):
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def interval(k, n):
    """Clopper-Pearson 95% interval by bisection."""
    def solve(f):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) else (lo, mid)
        return lo
    low = solve(lambda p: tail(k, n, p) < 0.025) if k else 0.0
    high = solve(lambda p: 1 - tail(k + 1, n, p) > 0.025) if k < n else 1.0
    return low, high


def show(label, k, n):
    low, high = interval(k, n)
    print(f"  {label}: {k}/{n} = {k / n:.1%} (95% interval {low:.1%} to {high:.1%})")


answers, decisions = table("answers.csv"), table("decisions.csv")
split = {d["rank"]: d["grade"] for d in decisions if d["kind"] == "split"}
loose = {d["rank"] for d in decisions if d["kind"] == "loose"}
page = {r["rank"]: r["page"] for r in table("sample.csv")}
order = [p["rank"] for p in table("plants.csv")]


def final(row):
    if row["reader_1"] == row["reader_2"]:
        return row["reader_1"]
    return split[row["rank"]]


def caught(row):
    return row["reader_1"] in BAD and row["reader_2"] in BAD


for reading in "12":
    rows = [a for a in answers if a["reading"] == reading]
    true = [a for a in rows if a["version"] == "true"]
    altered = {a["rank"]: a for a in rows if a["version"] == "altered"}
    small = [a for a in rows if a["version"] == "small"]
    agree = sum(a["reader_1"] == a["reader_2"] for a in rows)
    print(f"Reading {reading}: {len(true)} statements, the two readers agree on {agree} of {len(rows)} items")
    if reading == "1":
        print("  both supported", sum(a["reader_1"] == a["reader_2"] == "supported" for a in true),
              "· flagged by both", sum(caught(a) for a in true), "· set aside, readers knew of the alterations")
        continue
    grades = {a["rank"]: final(a) for a in true}
    checked = [r for r in grades if grades[r] != "not checked"]
    wrong = [r for r in checked if grades[r] in BAD]
    print("  errors:", ", ".join(f"rank {r} {grades[r]}" for r in wrong))
    show("P1 major errors, at most 10%", sum(grades[r] == "major" for r in checked), len(checked))
    show("P2 all errors, at most 16.9%", len(wrong), len(checked))
    firsts = {}
    for r in checked:
        firsts.setdefault(page[r], r)
    show("one statement per page", sum(r in wrong for r in firsts.values()), len(firsts))
    show("strict, loose wording counts too", len(wrong) + sum(r in loose for r in checked), len(checked))
    show("if every unchecked statement were wrong", len(wrong) + 64 - len(checked), 64)
    usable = [r for r in order if grades.get(r) != "not checked"][:12]
    print(f"  control, at least 10 of 12: {sum(caught(altered[r]) for r in usable)} of {len(usable)}")
    clean = [r for r in order if grades.get(r) == "supported"]
    print(f"  control where the true version was supported: {sum(caught(altered[r]) for r in clean)} of {len(clean)}")
    print(f"  one detail changed: {sum(caught(a) for a in small)} of {len(small)}")
