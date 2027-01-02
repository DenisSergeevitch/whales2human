"""Independent recount using released angles and extrema of each one-second run."""
import csv
import hashlib
import math
import statistics
import sys
from pathlib import Path

from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "galapagos-ocean/extensions/dominica/retag_context.csv"
MED = statistics.median


def find(pressure, start, end, row):
    def depth(k):
        return MED(pressure[k-4:k+1])

    hits = []
    for k in range(start + 64, end):
        if abs(depth(k) - float(row["depth_m"])) <= .000005:
            if abs((depth(k-10) - depth(k-60)) / 5 - float(row["vertical_ms"])) <= .000005:
                hits.append(k)
    if len(hits) != 1:
        raise ValueError(f"{len(hits)} matches")
    return hits[0]


def surface(pressure, body, start, f):
    samples = []
    last = None
    for k in range(start + 10, f - 309, 10):
        p = statistics.mean(pressure[k:k+10])
        if p < 3 and abs(p - statistics.mean(pressure[k-10:k])) < .15:
            samples.append([MED(body[k:k+10, axis]) for axis in (1, 2)])
            last = k + 10
    if len(samples) < 12:
        raise ValueError("No reference")
    recent = samples[-120:]
    mid = len(recent) // 2

    def angle(group):
        y, z = map(MED, zip(*group))
        return math.degrees(math.atan2(y, z))

    print("available", len(samples), "age", (f-last)/10)
    return [angle(g) for g in (recent, recent[:mid], recent[mid:])]


def check(q, r, p, levels):
    def classify(z):
        def centered(i):
            return (r[i] - z + 180) % 360 - 180

        if any(abs(centered(i)) > 20 or abs(p[i]) > 60 for i in range(q-20, q+1)):
            return "out"
        for sign in (-1, 1):
            count = 0
            for i in range(q+1, q+101):
                if abs(p[i]) <= 60 and centered(i) * sign >= 35:
                    count += 1
                    if count == 10:
                        return "bank"
                else:
                    count = 0
        return "no"

    labels = [classify(z) for z in [0, *levels]]
    print(q, *labels)
    if labels[0] == "out":
        return
    lo = max(r[q-20:q+1]) - 20
    hi = min(r[q-20:q+1]) + 20
    after = r[q+1:q+101]
    if min(after) - hi <= -180 or max(after) - lo >= 180:
        raise ValueError("Independent nonwrapping bound inapplicable")
    # Positive runs survive through z = min(run) - 35. Negative runs
    # start at z = max(run) + 35. The open interval between means no bank.
    runs = [r[i:i+10] for i in range(q+1, q+92) if max(map(abs, p[i:i+10])) <= 60]
    left = max(map(min, runs), default=-math.inf) - 35
    right = min(map(max, runs), default=math.inf) + 35
    changed = []
    if labels[0] == "bank":
        if max(lo, left) < min(hi, right):
            changed.append(max(left, -right))
    else:
        if left >= lo:
            changed.append(-left)
        if right <= hi:
            changed.append(right)
    print(f"  [{lo:.5f},{hi:.5f}] bank iff z <= {left:.5f} or z >= {right:.5f}",
          f"flip={min(changed):.5f}" if changed else "flip=none")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main(folder):
    if digest(TABLE) != "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda":
        raise ValueError("Context table changed")
    with TABLE.open() as stream:
        rows = list(csv.DictReader(stream))
    for name, line, a, b in (("sw14_119aprh10.mat", 3537, 6970, 333630),
                             ("sw15_078aprh10.mat", 1335, 20, 355380)):
        path = folder / name
        if digest(path) + "  S06/" + name not in (ROOT / "inputs.sha256").read_text().splitlines():
            raise ValueError(name)
        data = loadmat(path, squeeze_me=True, variable_names=["Aw", "roll", "pitch", "p", "fs"])
        if data["fs"] != 10:
            raise ValueError("Sampling rate")
        pressure = data["p"].tolist()
        row, = [r for r in rows if int(r["row"]) == line]
        f = find(pressure, a, b, row)
        if line == 1335:
            # Post-score check of the T-1927 fault at 3999.1 seconds.
            bridged = pressure.copy()
            bridged[39991] = (pressure[39990] + pressure[39992]) / 2
            if find(bridged, a, b, row) != f:
                raise ValueError("Locator changed after pressure repair")
            print("3999.1 s bridge preserves unique locator")
        r = list(map(math.degrees, data["roll"]))
        p = list(map(math.degrees, data["pitch"]))
        print(name, f)
        levels = surface(pressure, data["Aw"], a, f)
        print("levels", *(f"{z:.5f}" for z in levels))
        for onset in (f, f-150):
            print(f"prior={math.remainder(r[onset-1]-r[onset-20],360):.5f}")
            for q in (onset+10, onset+11):
                check(q, r, p, levels)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
