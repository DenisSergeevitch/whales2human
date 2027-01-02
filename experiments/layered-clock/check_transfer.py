"""Recalculate date transfer with a separate filter and lag implementation."""

from pathlib import Path
import sys
import json
import numpy as np
from scipy.signal import filtfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_front import long_set
from check_calibration import signal, NUM, DEN
from transfer_data import VIEW, available
from transfer import EXCLUDED, GROUPS


def check(extra, expected):
    assert [s for x in GROUPS for s in x[1]] == list(VIEW)
    drive = [signal(extra, "u" + str(i)) for i in range(129)]
    for key in ("fixed", "longer"):
        report = expected[key]
        n = 1 if key == "fixed" else 3
        shift = 65000 if n == 1 else 265000
        samples = []
        ids = []
        coverage = [0, 0]
        false = [0, 0]
        key27 = {}
        for day, indices in GROUPS:
            for index in indices:
                for code in VIEW[index]:
                    stem = str(index) + code
                    z = np.fromfile(extra / ("x" + stem + ".f64"), "<f8").reshape(2, 4)
                    distance = np.linalg.norm(z[0, :3] - z[1, :3])
                    pressure = []
                    if 0 not in available(index, code):
                        continue
                    for channel in available(index, code):
                        w = np.stack(
                            [
                                np.fromfile(extra / f"p{stem}{channel}_{k}.f32", "<f4")
                                for k in range(n)
                            ]
                        )
                        pressure.append(filtfilt(NUM, DEN, w.astype(float).ravel(), padlen=27))
                    if day == EXCLUDED:
                        key27.setdefault(str(index), []).append(
                            [
                                k
                                for k in indices
                                if long_set(drive[k], pressure, shift)[1] is not None
                            ]
                        )
                        continue
                    good = long_set(drive[index], pressure, shift)
                    bad = long_set(drive[index + 1], pressure, shift)
                    for j in range(2):
                        coverage[j] += int(good[j] is not None and bad[j] is None)
                        false[j] += int(bad[j] is not None)
                    if None not in good[:2] and bad[:2] == (None, None):
                        ids.append(day)
                        samples.append(
                            [abs(distance - 1469.1 * (v / 100000 - 0.00095)) for v in good[:2]]
                        )
        assert len(samples) == report["common"]
        assert report["key_control_27"] == key27
        for j, kind in enumerate(("strongest", "earliest")):
            assert coverage[j] == report["coverage"][kind]["correct"]
            assert false[j] == report["coverage"][kind]["decoy"]
            for d in ["all"] + sorted({day for day in ids}):
                section = report["aggregate"] if d == "all" else report["dates"][d]
                v = [row[j] for day, row in zip(ids, samples) if d in ("all", day)]
                assert len(v) == section[kind]["n"]
                rms = np.linalg.norm(v) / np.sqrt(len(v))
                assert abs(section[kind]["rms_m"] - rms) < 1.0e-6
        print(
            key,
            "coverage",
            coverage,
            "paired",
            len(samples),
            "days",
            len(set(ids)),
            "control matched",
        )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("check_transfer.py EXTRA REPORT")
    check(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))
