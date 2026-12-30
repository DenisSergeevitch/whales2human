"""Post-review check of the date rows and @lwroo's proposed pair audit."""
from fractions import Fraction as F
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from margin_check import read, turns, score

data = read(sys.argv[1])
table = (here / "README.md").read_text(encoding="utf8").replace(",", "")
records = re.findall(r"^\| (\d{3}[ab]) \| (\d+) \| (\d+) \| (\d+) \|", table, re.M)
assert len(records) == len(data) == len(set(r[0] for r in records)) == 14
for tag, n, m, s in records:
    series = data[tag]
    truth = sum(map(len, series)), len(series), sum(map(turns, series))
    print(tag, *truth)
    assert truth == (int(n), int(m), int(s)) and int(s) <= int(n)-int(m)

words = sum(data.values(), [])
h = sum(F((len(w)-1)*(len(w)-2), len(w)) for w in words)
excess = sum(map(score, words))
total = F(0)
for word in words:
    n = len(word)
    for i in range(n):
        for j in range(i+1, n):
            near = j == i+1
            if near == (word[i] != word[j]):
                total += F(n-2 if near else 2, n)
assert total == h + excess
p = h/total
size = 1
while p**size >= F(1, 20):
    size += 1
print("changes", sum(map(turns, words)), "H", float(h), "favorable", float(total))
print("draws", size, "bounds", float(p**(size-1)), float(p**size), float(p**32))
