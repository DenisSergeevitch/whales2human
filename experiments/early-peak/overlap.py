"""Check UTC dates against pinned public lists, without reading sound."""

import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

ROOT = 'https://raw.githubusercontent.com/AlexandrYZ/whales2human/'
LISTS = [
    (3377, '339795d23c78f954a7c69019f5261c5ecc4df964', 'fade-warning/inputs'),
    (3377, '339795d23c78f954a7c69019f5261c5ecc4df964', 'fade-warning/extra'),
    (3397, 'cb897dcc3edc82959f42d02a467763c3461042f9', 'next-gap-trend/inputs'),
    (3579, 'ba1b3a08a337d97f414fb3ad0b7b3761efcd9d9b', 'secondary-delay/inputs'),
    (3581, 'fbf3e676ba987d68f4fd3c6b9da38d2d20265bf7', 'alternating-level/inputs'),
]


def dates(lines):
    return Counter(
        datetime.strptime(row['file'].split('.')[2], '%Y%m%dT%H%M%SZ').date()
        for row in csv.DictReader(lines)
    )


with Path(__file__).with_name('inputs.csv').open() as manifest:
    selected = dates(manifest)
assert len(selected) == 31 and set(selected.values()) == {48}
prior = set()
for pr, revision, path in LISTS:
    with urlopen(f'{ROOT}{revision}/experiments/{path}.csv', timeout=45) as response:
        others = dates(response.read().decode().splitlines())
    prior.update(others)
    print(pr, path, len(others), 'dates, shared', len(selected.keys() & others.keys()))
assert selected.keys().isdisjoint(prior)
print(len(selected), 'selected dates outside', len(prior))
