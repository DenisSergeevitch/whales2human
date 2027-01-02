"""Check the contrasts directly by band name, without NumPy."""
import csv
from pathlib import Path
from statistics import median

with Path(__file__).with_name('levels.csv').open() as stream:
    days = list(csv.DictReader(stream))
assert len({row['file'].split('_')[-1][:8] for row in days}) == len(days) == 28


def contrast(day, hz):
    def jump(f):
        return float(day[str(f)]) - float(day[str(f - 100)])
    return jump(hz) - (jump(hz - 100) + jump(hz + 100)) / 2


series = []
for start in (1000, 2000, 3000):
    train = {f: median(contrast(d, f) for d in days[:14])
             for f in range(start, start + 1001, 100)}
    best = max(train, key=lambda f: abs(train[f]))
    sign = -1 if train[best] < 0 else 1
    test = [sign * contrast(d, best) for d in days[14:]]
    print(best, train[best], median(test), min(test), max(test))
    series.append(test)

ahead = [b > max(a, c) for a, b, c in zip(*series)]
wins = [lead and value >= 3 for lead, value in zip(ahead, series[1])]
print('ahead', sum(ahead), 'wins', sum(wins), 'of', len(wins))
