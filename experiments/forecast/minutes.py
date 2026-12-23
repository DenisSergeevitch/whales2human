"""One row per whale and minute: sideways speed, depth and vertical speed, from the tracks of ../adeon/scan.py.

    python3 minutes.py OUT.csv.gz TRACKS.pkl [TRACKS.pkl ...]

Needs heading.py and vertical.py of https://github.com/DenisSergeevitch/whales2human/pull/2272, where the range is projected once."""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import heading                                                             # noqa: E402

heading.STEP = 60.0
import vertical                                                            # noqa: E402

vertical.STEP = 60.0

if __name__ == "__main__":
    rows = 0
    with gzip.GzipFile(sys.argv[1], "wb", mtime=0) as raw:
        lines = ["recording,site,whale,minute,bearing,range,side,error,depth,rate"]
        for f in vertical.load(sys.argv[2:]):
            for w, x in enumerate(f["whales"]):
                a = np.radians(x["az"])
                for m, (v, d) in enumerate(zip(f["v"][w], f["minutes"][w])):
                    if np.isfinite(v[0]) or np.isfinite(d[0]):
                        k = (x["t"] >= 60 * m) & (x["t"] < 60 * m + 60)
                        b = np.degrees(np.arctan2(np.sin(a[k]).mean(), np.cos(a[k]).mean()))
                        cell = lambda z, n: f"{z:.{n}f}" if np.isfinite(z) else ""
                        lines.append(",".join([f["name"].rsplit(".", 1)[0], f["station"], str(w), str(m), f"{b:.2f}", f"{np.median(x['r'][k]):.0f}",
                                               cell(v[0], 3), cell(v[1], 3), cell(d[1], 1), cell(d[0], 3)]))
        raw.write(("\n".join(lines) + "\n").encode())
    print(sys.argv[1], len(lines) - 1)
