"""Bounds for a phase-blind decision, using phase spans from grid-check.py."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
from runpy import run_path

check = run_path(str(Path(__file__).with_name("grid-check.py")))
H = check["H"]


def bounds(keys, cuts, omitted):
    floor = 0
    changes = Counter()
    for events in keys:
        vote = [0,0]
        for day, label, a, b in events:
            if day != omitted:
                vote[label] += b-a
        floor += min(vote)
        choice = int(vote[1] > vote[0])
        for day, label, a, b in events:
            if day != omitted and label != choice:
                changes[a] += 1
                changes[b] -= 1
    score = high = area = 0
    for start, end in zip(cuts, cuts[1:]+[H]):
        score += changes[start]
        high = max(high,score)
        area += score*(end-start)
    assert area == floor
    return Fraction(floor/H), high


def audit(sample, source):
    phases = [check["spans"](sample, flag) for flag in (True,False)]
    for day in [None]+(sorted({row[0] for row in sample}) if source=="R" else []):
        n = Counter(l for d,l,_,_ in sample if d!=day)
        constant = min(n[0],n[1])
        assert constant
        (l1,h1),(l2,h2) = [bounds(keys,cuts,day) for cuts,keys in phases]
        assert l1 == l2
        low = -(-l1.numerator//l1.denominator)
        print(source, day or "all", "constant", constant, "uniform", l1,
              "ceiling", low, "recording", h1, "onset", h2)


if __name__=="__main__":
    from sys import argv
    if len(argv)!=3:
        raise SystemExit("usage: fixed.py R.csv D.csv")
    links = check["read"]("tools/coda-pairs.csv",check["P"])
    for source, table, path in zip("RD",["S19A","dialogues"],argv[1:]):
        raw = check["read"](path,check[source])
        omit = {int(p["click_twice"] or max(int(p["line"]),int(p["other_line"])))
                for p in links if p["table"] == table}
        audit(list(check["records"](raw, omit, source)),source)
