import csv
import sys
from collections import Counter
from decimal import Decimal


def ms(value):
    return round(Decimal(value)*1000)


marks = {}
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        if r["ind"] not in ("sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b"):
            continue
        tag = r["ind"][-4:]
        start = ms(r["sfromtot"])
        length = ms(r["duration"])
        if length:
            marks.setdefault((tag, start, start+length, r["label"]), r[""])

expected = set()
for day, offset, lower, upper in [("182", 1283000, 1283000, 47099000),
                                  ("186", 21907000, 21902000, 67361000)]:
    for a, b in ("ab", "ba"):
        def sequence(role):
            delta = offset if role == "b" else 0
            return sorted((s+delta, e+delta, label, key)
                          for (tag, s, e, label), key in marks.items() if tag == day+role)

        donor, recipient = sequence(a), sequence(b)
        for prior, current in zip(donor, donor[1:]):
            s, e, label, aid = current
            if label != "RC" or prior[2] != "RC" or not 1000 <= s-prior[1] <= 15000 or s < lower:
                continue
            for start, end, kind, bid in recipient:
                if kind != "RC" or start < lower:
                    continue
                tick = start + 10000*max(1, (s+3000-start+9999)//10000)
                if tick < min(e, s+13000, end) and tick+11000 <= upper:
                    expected.add((day+b, aid, bid, str(int(end-tick <= 10000))))

with open(sys.argv[2]) as f:
    observed = [(p[1], p[3], p[4], p[5]) for p in map(str.split, f) if p and p[0] == "trial"]
assert len(observed) == len(expected) and set(observed) == expected
print(sorted(Counter((tag, y) for tag, _, _, y in expected).items()))
