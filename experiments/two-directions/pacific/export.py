"""Write the original real targets to stdout. Optionally replay track prefixes."""

import csv
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parents[1])]
import beat_pace
import gather


def prefix(path, cutoffs):
    # At least 22 clicks are needed for two usable bins. Thus even a
    # track that only reaches the tracker minimum (18) later cannot enter.
    t, d = (np.load(path, allow_pickle=False) / [1e5, 1e4]).T
    full = beat_pace.follow(t, d)
    for end in sorted(cutoffs):
        n = t.searchsorted(end)
        actual = {v[0]: v for v in beat_pace.follow(t[:n], d[:n])}
        expected = {v[0]: v[v < n] for v in full if v[17] < n}
        assert actual.keys() == expected.keys()
        for k in actual:
            np.testing.assert_array_equal(actual[k], expected[k])
    print(path.stem, len(cutoffs), "prefixes matched", file=sys.stderr)


def export(folder, check=False):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow([
        "date", "forecast_s", "b_first_s", "a_first_s", "c_first_s",
        "b_log", "b_mad", "b_fraction", "b_count",
        "db_log", "db_mad", "db_fraction", "db_count",
        "a_log", "a_fraction", "c_log", "c_fraction", "mean_change",
        "da_log", "dc_log", "outcome",
        *(f"{role}_{age}_{stat}_ms" for role in "bac"
          for age in ("old", "new") for stat in ("median", "mad")),
    ])
    counts = []
    for line in (here.parents[1] / "beat-pace.sha256").read_text().splitlines():
        _, name = line.split()
        _, _, cases = gather.rows((here.parents[2], folder, name, True))
        rows = [r for r in cases if not r["risk"] and r["ok"]]
        counts.append(len(rows))
        for r in rows:
            writer.writerow([
                r["event"], r["t"], *(f"{x:.5f}" for x in r["first"]),
                *(f"{x:.12f}" for x in r["x"]), f'{r["xa"]:.12f}',
                f'{r["xc"]:.12f}', f'{r["target"]:.12f}',
                *(f"{x:.5f}" for x in r["delay"]),
            ])
        if check:
            prefix(folder / name, {r["t"] for r in rows})
    assert len(counts) == 4 and sum(counts) == 137


if __name__ == "__main__":
    export(Path(sys.argv[1]), "--prefix" in sys.argv)
