import csv
import hashlib
from collections import Counter
from pathlib import Path

EXPECTED = '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
p = Path(__import__('sys').argv[1])
b = p.read_bytes()
assert hashlib.sha256(b).hexdigest() == EXPECTED
rows = list(csv.DictReader(p.open(encoding='utf-8-sig', newline='')))
counts = Counter(row['CodaType'] for row in rows if row['CodaType'])
old = [row for row in rows if 1 <= int(row['codaNUM2018']) <= 4930]
rare = {label for label, n in counts.items() if 1 <= n <= 5}
rare_old = [row for row in old if row['CodaType'] in rare]
print(len(rows), len(counts), min(counts.values()), max(counts.values()), len(old), len(rare), len(rare_old))
assert (len(rows), len(counts), min(counts.values()), max(counts.values()), len(old), len(rare), len(rare_old)) == (8719, 35, 6, 3589, 4930, 0, 0)
