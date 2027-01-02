"""T-2808 read the clock of the Hawaiian table from the kinds that click at night. What does its program say once the slipped columns are mended?

python3 sun.py TABLES COPY      COPY is what `python3 columns.py copy` writes"""

import pathlib
import sys
import tempfile
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "sun-clock"))
import sunclock

for name, folder in zip(("as published", "mended"), sys.argv[1:3]):
    with tempfile.TemporaryDirectory() as inputs:
        (pathlib.Path(inputs) / "ziegenhorn-2022-hawaii-hourly").symlink_to(pathlib.Path(folder).resolve())
        s = [x for x in sunclock.TABLES["Hawaii"][0](inputs) if len(x.day) >= sunclock.MIN_DATES]
    k, low, high, own, _ = sunclock.pooled(s, [x.z() for x in s], np.random.default_rng(2808))
    print(f"{name}: {k:+.2f} hours from universal time ({low:+.2f} to {high:+.2f}). One by one:", ", ".join(f"{x.name} {o:+.1f}" for x, o in zip(s, own)))
