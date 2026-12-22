"""Independent recount of the event table and its rotations, Python + Poppler."""
import argparse
from collections import Counter
import subprocess


def parse(path):
    raw = subprocess.check_output(["pdftotext","-raw",path,"-"],text=True)
    h, a = raw.split("Hydrophone A")
    order = [line.split() for line in h.splitlines() if line.startswith("11:")]
    elapsed = [line.split()[-1] for line in a.splitlines() if ":" in line]
    if len(elapsed) != 82 or len(order) != 82:
        raise ValueError("Unexpected raw layout")
    clocks = [{},{}]
    for fields, minute in zip(order, elapsed, strict=True):
        if len(fields) == 1:
            continue
        tod, label, _ = fields
        mins, secs = map(int, minute.split(":"))
        clocks[0][label] = mins*60+secs
        if tod.count(":") == 2:
            _,m,s = map(int,tod.split(":"))
            clocks[1][label] = (m-16)*60+s
    return clocks


def count(table, role, h, blocks):
    origin = min(table.values())
    length = max(table.values())-origin+1
    width = 300 if blocks else length
    # Invert the problem. For every cue collect the shifts bringing *any*
    # eligible target onto its h subsequent bins. Count each shift once per cue.
    freq = Counter()
    n = 0
    for name,cue in table.items():
        block,offset = divmod(cue-origin,width)
        if name[0]!=role or block>=length//width or offset+h>=width:
            continue
        n += 1
        freq.update({(cue+step-other)%width
                     for step in range(1,h+1)
                     for key,other in table.items()
                     if key[0]!=role and (other-origin)//width == block})
    nums = [freq[i] for i in range(1,width)]
    return freq[0], n, sum(nums), len(nums), sum(v>=freq[0] for v in nums)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf")
    a,w = parse(cli.parse_args().pdf)
    check = a | {"E9":round(402.141), "E28":round(846.539)}
    for label, marks in zip(("A","wall","approx"),(a,w,check),strict=True):
        for h in (10,5,15):
            for blocks in (False,True):
                for role in "ET":
                    hit,n,total,k,tail = count(marks,role,h,blocks)
                    print(label,"block" if blocks else "whole",h,role,
                          f"{hit}/{n} mean {total/k:.3f} tail {tail}/{k}")
