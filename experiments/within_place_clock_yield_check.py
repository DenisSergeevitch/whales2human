#!/usr/bin/env python3
"""Independent metadata-only check of the frozen model's estimability."""
import csv
import hashlib
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "hawaii-codas-false-alarms-minutes.csv"
SHA = "669f8d732e035f68fb097efb376e1d388f9719bd5a37a0a86a296e51590cbf28"
LO, HI = datetime(2017, 11, 9, 0, 55), datetime(2017, 11, 9, 2, 55)


def main():
    assert hashlib.sha256(DATA.read_bytes()).hexdigest() == SHA
    rows = []
    with DATA.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            time = datetime.fromisoformat(r["unit"][:10]) + timedelta(seconds=float(r["start"]))
            if LO <= time <= HI:
                continue
            rows.append((r["place"], r["unit"][:10], bool(r["other_species"]), time.hour // 6))

    places, dates = sorted({r[0] for r in rows}), sorted({r[1] for r in rows})
    # Independently build intercept + treatment-coded place/date, species flag,
    # and (for the full matrix) clock indicators, without reading alarm counts.
    base = [[1.0] + [float(r[0] == p) for p in places[1:]]
            + [float(r[1] == d) for d in dates[1:]] + [float(r[2])] for r in rows]
    full = [row + [float(r[3] == b) for b in (1, 2, 3)] for row, r in zip(base, rows)]
    r0, r1 = int(np.linalg.matrix_rank(np.asarray(base))), int(np.linalg.matrix_rank(np.asarray(full)))
    print(f"rows={len(rows)} places={len(places)} dates={len(dates)}")
    print(f"base_rank={r0} full_rank={r1} clock_rank_increment={r1-r0}/3")
    assert (len(rows), len(places), len(dates), r0, r1) == (10473, 27, 37, 41, 43)
    print("PASS: frozen three-df clock test is not estimable; no alarm counts read")


if __name__ == "__main__":
    main()
