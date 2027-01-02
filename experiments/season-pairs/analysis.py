"""Recompute the comparisons in the adjacent plan from the pinned release."""

from csv import DictReader
from datetime import date
from hashlib import sha256
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(name)
    return data.decode("utf-8-sig").splitlines()


rows = read('seen-but-silent/references.csv',
            '059f928c079a4a429e91573babbff03e9ccc5193deeab9598d977d969d36c7a7')


days = {(r['station'], date.fromisoformat(r['day']), r['group'])
        for r in DictReader(rows) if r['group'] in ('pinniped', 'humpback')}


def count(a, b, gap):
    i = j = pairs = 0
    while i < len(a) and j < len(b):
        if a[i] + gap < b[j]:
            i += 1
        elif b[j] + gap < a[i]:
            j += 1
        else:
            i += 1
            j += 1
            pairs += 1
    return pairs


def augment(a, b, gap):
    match = {}

    def add(x, seen):
        for y in b:
            if abs(x-y) <= gap and y not in seen:
                seen.add(y)
                if y not in match or add(match[y], seen):
                    match[y] = x
                    return True
        return False

    return sum(add(x, set()) for x in a)


def audit(label, retained):
    pairs = [[sorted(d.toordinal() for s, d, c in retained if s == site and c == group)
              for group in ['pinniped', 'humpback']] for site in stations]

    def capacity(gap):
        number = sum(count(a, b, gap) for a, b in pairs)
        assert number == sum(augment(a, b, gap) for a, b in pairs)
        return number

    sizes = [sum(len(pair[i]) for pair in pairs) for i in [0, 1]]
    target = (min(sizes)+1)//2
    cap = [capacity(gap) for gap in (0, 7, 30, date.max.toordinal())]
    answer = 'NA' if not target else 'impossible'
    if 0 < target <= cap[-1]:
        low, high = -1, date.max.toordinal()
        while high-low > 1:
            mid = (low+high)//2
            if capacity(mid) >= target:
                high = mid
            else:
                low = mid
        answer = high
    print(label, *sizes, target, *cap, answer)


stations = sorted({s for s, d, c in days})
print('subset pinniped humpback target within-0 7 30 any minimum-days')
audit('all', days)
for site in stations:
    audit(site, {r for r in days if r[0] == site})
    audit('omit-'+site, {r for r in days if r[0] != site})
for year in sorted({d.year for s, d, c in days}):
    audit('omit-'+str(year), {r for r in days if r[1].year != year})
