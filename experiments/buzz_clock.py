"""T-148. Audit time origins before aligning two tagged whales. No stroke data used."""
import argparse
import csv
import hashlib
import io
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pyreadr

TABLE = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
AUDIT = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
# Published attachment times (S95T Table 1, S101T Table 3.7).
ON = {
    "sw05_199a": "2005-07-18 13:05:47", "sw05_199b": "2005-07-18 14:43:15",
    "sw05_199c": "2005-07-18 16:57:12", "sw17_182a": "2017-07-01 17:00:35",
    "sw17_182b": "2017-07-01 17:17:16", "sw17_186a": "2017-07-05 17:03:51",
    "sw17_186b": "2017-07-05 23:08:53",
}


def compare(rows, starts, delta):
    # Multiset intersection. Never credit the same marked start twice.
    edges = np.r_[rows.sfromtot.to_numpy(), rows.sfromtot.iloc[-1] + 60]
    assert np.allclose(np.diff(edges), 60)
    k = np.searchsorted(edges, starts - delta, side="right") - 1
    observed = rows.nBUZZ.to_numpy()
    valid = (k >= 0) & (k < len(rows))
    counts = np.bincount(k[valid], minlength=len(rows))
    shared = np.minimum(counts, observed)
    return int(np.nansum(shared)), int(counts[np.isfinite(observed)].sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("audit", type=Path)
    args = parser.parse_args()
    for file, expected in [(args.table, TABLE), (args.audit, AUDIT)]:
        if hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Wrong input bytes for {file.name}")
    frames = pyreadr.read_r(str(args.table))
    m, e = frames["mtab"], frames["etab"]
    times = defaultdict(list)
    with ZipFile(args.audit) as z, z.open("IsojunnoMiller_2018_btab.csv") as data:
        for row in csv.DictReader(io.TextIOWrapper(data, encoding="utf-8")):
            if row["ind"] in ON:
                times[row["ind"]].append(float(row["sfromtot"]))
    print("tag origin_minus_attachment_s btab mtab_starts recording_hit/covered attachment_hit/covered")
    for tag, clock in ON.items():
        rows = m.loc[m.Tag_ID == tag].sort_values("Start_UTC")
        offsets = (rows.Start_UTC - pd.Timestamp(clock)).dt.total_seconds() - rows.sfromtot
        delta = int(round(offsets.iloc[0]))
        assert np.allclose(offsets, delta, rtol=0, atol=1e-5)
        starts = np.array(times[tag])
        print(tag, delta, len(starts), int(rows.nBUZZ.sum()),
              *("%s/%s" % compare(rows, starts, d) for d in (0, delta)))
        if tag.startswith("sw17"):
            for session in e.loc[e.Tag_ID == tag].itertuples():
                if session.Session in ("HPAS", "MPAS", "CAS"):
                    if session.Start_UTC >= rows.Start_UTC.max():
                        print("  outside coverage", session.Session, session.Start_UTC)
                        continue
                    # Do not select the receiving bin by its experimental label.
                    lo = session.Start_UTC - pd.Timedelta(minutes=10)
                    seen = rows.loc[rows.Start_UTC.between(lo, session.End_UTC) & rows.SELmax.notna()]
                    lag = (seen.Start_UTC.min() - session.Start_UTC).total_seconds()
                    print("  first SEL bin", session.Session, session.Start_UTC,
                          "offset s, recorded / attachment", round(lag, 1), round(lag - delta, 1))


if __name__ == "__main__":
    main()
