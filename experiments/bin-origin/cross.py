"""Exploratory crossover on spent recordings. Replay with and without local medians."""
import csv
import hashlib
from pathlib import Path
from statistics import mean
import sys

import numpy as np
import soundfile as sf

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import score


folder = Path(sys.argv[1])
pins = {name: h for h, name in (line.split() for line in
        (here / 'prefixes.sha256').read_text().splitlines())}
donors = {}
groups = {}
for row in csv.DictReader((here / 'files.csv').open()):
    path = folder / Path(row['object']).name
    if hashlib.sha256(path.read_bytes()).hexdigest() != pins[path.name]:
        raise ValueError(path.name)
    panel = row['panel']
    if row['role'] == 'donor':
        donors[panel] = score.template(sf.read(path, frames=24000000)[0])
        continue
    x = sf.read(path, frames=6000050)[0]
    for name in ('fixed', 'local'):
        for d, pulse in donors.items():
            if name == 'fixed' and d == panel:
                continue
            bits = score.score(x, pulse, local=name == 'local')[3:]
            raw, shift, w, v, _, _, s, t, _, _ = [
                np.array(list(field)) == '1' for field in bits]
            keep = ~(raw | shift)
            counts = [keep.sum(), ((w ^ v) & keep).sum(), ((s ^ t) & keep).sum()]
            key = name, panel, d
            groups.setdefault(key, {}).setdefault(row['site'], []).append(counts)

print('floor sites donor retained weak_flips strong_flips difference_pp')
for key, sites in sorted(groups.items()):
    effects = [mean(100*(w-s)/n for n, w, s in days) for days in sites.values()]
    print(*key, *np.sum([v for days in sites.values() for v in days], axis=0),
          f'{mean(effects):.4f}')
