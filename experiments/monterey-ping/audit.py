"""Reconcile both calendar panels against earlier samples and reservations."""
import csv
import re
from datetime import date, timedelta
from pathlib import Path

here = Path(__file__).resolve().parent
exp = here.parent
exclude = set()
with (exp / 'monterey-accuracy-reserved.csv').open() as f:
    for visit in csv.DictReader(f):
        day = date.fromisoformat(visit['first'])
        while day <= date.fromisoformat(visit['last']):
            exclude.add(day.strftime('%Y%m%d'))
            day += timedelta(days=1)
for filename in ('monterey.sha256', 'monterey-codas/sample_windows.csv'):
    exclude.update(re.findall(r'MARS_(\d{8})_', (exp / filename).read_text()))
daily = set()
for part in ('test', 'development'):
    path = exp / 'killer-whales-monterey' / f'days-{part}.txt'
    daily.update(line.replace('-', '') for line in path.read_text().splitlines())

used, sound = set(), set()
for repeat in (False, True):
    dates = 'repeat.txt' if repeat else 'dates.txt'
    pins = 'repeat-inputs.txt' if repeat else 'inputs.txt'
    expected = []
    for year in (range(2019, 2024) if repeat else [2019, 2020, 2023]):
        days = ([1, 11, 21] if year in (2021, 2022) else [12]) if repeat else [5, 20]
        expected.extend(f'{year}{month:02}{day:02}' for month in range(1, 13) for day in days)
    rows = [line.split() for line in (here / dates).read_text().splitlines()]
    assert [r[0] for r in rows] == expected
    selected = []
    for d, key in rows:
        assert (key == 'excluded') == (d in exclude)
        if key not in ('excluded', 'absent'):
            assert re.fullmatch(d[4:6] + '/MARS_' + d + r'_14[0-5]\d[0-5]\d\.wav', key)
            assert d not in used
            selected.append(d)
            used.add(d)
    print(dates, len(selected), "selected,", len(daily.intersection(selected)), "also in #2734")
    manifest = [line.split() for line in (here / pins).read_text().splitlines()]
    assert [r[0] for r in manifest] == selected
    for d, offset, digest in manifest:
        assert digest not in sound
        sound.add(digest)
print(len(used), "distinct dates,", len(sound), "distinct hashes")
