"""Print search windows on the two deployment clocks. No cross-clock or REC offset assumed."""
from csv import DictReader
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
from scipy.io import loadmat, whosmat


def locate(table, folder):
    if sha256(table.read_bytes()).hexdigest() != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Use the pinned retagged CSV")
    with table.open(encoding="utf-8-sig", newline="") as f:
        rows = dict(enumerate(DictReader(f), 2))
    manifest = Path(__file__).with_name("translator") / "sensors.sha256"
    pins = {name: digest for digest, name in map(str.split, manifest.read_text().splitlines())}
    locators = {"090a": (2037, 2043, 2045, 2137, 2139, 2180, 2205, 2272, 2278),
                "090b": (2322, 2328, 2330, 2422, 2424, 2467, 2492, 2567, 2573)}
    print("case tag REC lines codaNUM2018 begin_s end_s")
    for tag, first in locators.items():
        path = folder / ("sw15_" + tag + "prh10.mat")
        if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
            raise ValueError(path.name)
        names = sorted(k for k, _, _ in whosmat(path))
        fs = loadmat(path, variable_names=["fs"])["fs"].item()
        print(path.name, fs, "Hz", *names)
        for i, line in enumerate(first, 1):
            pair = [rows[line], rows[line+1]]
            key = pair[0]["REC"]
            assert all(r["Tag"] == "sw"+tag and r["REC"] == key for r in pair)
            starts = [Decimal(r["TsTo"]) for r in pair]
            ends = []
            for start, r in zip(starts, pair):
                length = sum(Decimal(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
                assert abs(length-Decimal(r["Duration"])) < Decimal("0.00001")
                ends.append(start + length)
            assert max(starts) < min(ends)
            print(i, tag, key, f"{line}/{line+1}", "/".join(r["codaNUM2018"] for r in pair),
                  f"{min(starts):.7f}", f"{max(ends):.7f}")


if __name__ == "__main__":
    locate(*map(Path, sys.argv[1:]))
