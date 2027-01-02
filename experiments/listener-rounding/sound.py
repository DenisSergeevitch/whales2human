"""Six preselected recordings. Check real scalar choices with frozen geometry."""
import hashlib
import os
from pathlib import Path
import sys
import tempfile

import duckdb
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from release import SLOW, UNIT, calibration, release, rows
from search import partition, score
from verify import words

STAMPS = ("20220825T220110Z", "20220927T160110Z", "20221011T200110Z",
          "20221017T062110Z", "20240812T012124Z", "20240812T110124Z")


def main(folder, audio):
    files = {f.stamp: f for f in release(folder)}
    sys.path.insert(0, str(SLOW))
    import slow
    manifest = {r["recording"].split(".")[1]: r for r in rows(SLOW / "sha256.csv")}
    print("UTC, usable, optional, admitted, mask, N D (none / actual / all / printed)")
    for stamp in STAMPS:
        f, info = files[stamp], manifest[stamp]
        year = int(stamp[:4])
        path = audio / Path(info["file"]).name
        with path.open("rb") as stream:
            assert path.stat().st_size == int(info["bytes"])
            assert hashlib.file_digest(stream, "sha256").hexdigest() == info["sha256"]
        wave, rate = sf.read(path, dtype="float32", always_2d=True)
        assert wave.shape[1] == 4 and rate == 16000
        d = slow.lander.usable(slow.lander.detect(wave.T)[0]).astype("f4")
        del wave
        q = duckdb.execute("""
            SELECT second, loud, alike, x, y, up FROM read_parquet(?)
            WHERE recording = ? ORDER BY second
        """, [str(folder / f"{year}.parquet"), stamp]).fetchnumpy()
        expected = np.column_stack([q[k] for k in ("second", "loud", "alike", "x", "y", "up")])
        basis, _, _, _ = calibration(year)
        v = d[:, 2:5].astype(float) @ basis.T
        check = np.column_stack([d[:, 0], d[:, 1].round(1), d[:, 7].round(2),
                                 v.round(3).astype("f4")])
        assert np.array_equal(check, expected)
        assert np.all(np.diff(d[:, 0]) > 0)
        raw = d[np.searchsorted(d[:, 0], f.times)]
        assert np.array_equal(raw[:, 0], f.times)
        admit = (raw[:, 1] > 11.8) & (raw[:, 7] > 0.4)
        assert admit[f.flags == 0].all()
        mask = sum(bit for bit, yes in zip(f.bits(), admit) if yes)
        leaves = list(partition(f))
        leaf, = [x for x in leaves if mask & ~x.free == x.on]
        # The caller exclusion is already fixed in f. Run the original search.
        actual = slow.listeners(f.times[admit], f.angles[admit] / UNIT, [])
        roster = tuple(sorted((int(c), words(t, f.splits)) for c, t in actual))
        assert roster == leaf.roster
        summary = [score(x, f.splits) for x in (leaves[0].roster, roster,
                                                leaves[-1].roster, f.printed)]
        print(stamp, len(d), f.full.bit_count(), mask.bit_count(), mask, *summary)
        if stamp == "20221017T062110Z":
            print("  October optional index, passes original cuts, loud, alike")
            for i, j in enumerate(np.flatnonzero(f.flags)):
                print(" ", i, int(admit[j]), f"{raw[j, 1]:.7f}", f"{raw[j, 7]:.7f}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    with tempfile.TemporaryDirectory() as cache:
        os.environ["NUMBA_CACHE_DIR"] = cache
        main(Path(sys.argv[1]), Path(sys.argv[2]))
