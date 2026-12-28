"""Recompute the ADEON report contrasts without printing positions."""
import hashlib
import itertools
import math
import re
import sys
from pathlib import Path

from pypdf import PdfReader

DIGESTS = {
    "EN626": "7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29",
    "AR040": "c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87",
}
R = 6_371_000
PAIR = r"(\d{2})[°o]?(\d{2}\.\d+)’?[N]/?(\d{2,3})[°o]?(\d{2}\.\d+)’?[W]"
ROW = re.compile(r"([A-Z]{3})" + PAIR + r"(\d{4}-\d\d-\d\d)\d\d:\d\d" + PAIR + r"(\d{3})")


def point(fields, digits):
    lat, minutes, west, wminutes = fields
    if not all(len(m.split(".")[1]) == digits and float(m) < 60 for m in (minutes, wminutes)):
        raise ValueError("Unexpected coordinate precision")
    return (math.radians(int(lat) + float(minutes) / 60),
            -math.radians(int(west) + float(wminutes) / 60),
            math.radians(0.5 * 10**-digits / 60))


def reports(folder):
    tables = []
    for name, digest in DIGESTS.items():
        path = folder / (name + ".pdf")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected version of {name}")
        pdf = PdfReader(path)
        page = 4 if name == "EN626" else 5
        rows = {}
        for line in pdf.pages[page].extract_text().splitlines():
            m = ROW.fullmatch("".join(line.split()))
            if m:
                site, *f = m.groups()
                if site in rows:
                    raise ValueError("Duplicate site")
                rows[site] = point(f[:4], 3), point(f[5:9], 4), f[4], int(f[9])
        expect = set("BLE CHB SAV WIL HAT VAC".split())
        if name == "EN626":
            expect.add("JAX")
        if rows.keys() != expect:
            raise ValueError(f"Check Table 2 in {name}")
        tables.append(rows)
    paragraph = "".join(pdf.pages[4].extract_text().split())
    hits = re.findall(r"The(BLE|JAX)landerwasvisibleon.*?ismarkedat" + PAIR, paragraph)
    if [h[0] for h in hits] != ["BLE", "JAX"]:
        raise ValueError("Check the two EK80 marks")
    return *tables, {h[0]: point(h[1:], 4) for h in hits}


def distance(a, b):
    lat, lon, _ = a
    phi, lam, _ = b
    east = R * (lam - lon) * math.cos((lat + phi) / 2)
    north = R * (phi - lat)
    return east, north, math.hypot(east, north)


def envelope(a, b):
    lat, lon, da = a
    phi, lam, db = b
    half = da + db
    mean = (lat + phi) / 2
    # All sites are in the northern hemisphere. Cosine decreases here.
    bounds = []
    for sign in (-1, 1):
        x = max(0, abs(lam - lon) + sign * half) * math.cos(mean - sign * half / 2)
        y = max(0, abs(phi - lat) + sign * half)
        bounds.append(R * math.hypot(x, y))
    corners = [distance((lat + i*da, lon + j*da, 0), (phi + k*db, lam + l*db, 0))[2]
               for i, j, k, l in itertools.product((-1, 1), repeat=4)]
    assert bounds[0] - 1e-7 <= min(corners) <= max(corners) <= bounds[1] + 1e-7
    assert bounds[1] - max(corners) < 0.001
    return bounds


def compare(label, a, b):
    east, north, d = distance(a, b)
    lo, hi = envelope(a, b)
    print(f"{label} {east:+.3f} {north:+.3f} {d:.3f} {lo:.3f} {hi:.3f}")
    return d, lo, hi


def run(folder):
    old, new, marks = reports(folder)
    print("contrast site east_m north_m distance_m rounding_lo_m rounding_hi_m")
    for table in (old, new):
        for site, (drop, bottom, date, _) in table.items():
            compare(f"drop-bottom_{date} {site}", drop, bottom)
    for site in new:
        compare("bottom18-bottom19 " + site, old[site][1], new[site][1])
    for site in marks:
        compare("bottom18-mark19 " + site, old[site][1], marks[site])
    compare("bottom19-mark19 BLE", new["BLE"][1], marks["BLE"])
    h = new["BLE"][3] - old["BLE"][3]
    assert h == 32
    print("\nBLE assignments from A to B, same columns")
    cases = {
        "a": compare("mark-table19 BLE", marks["BLE"], new["BLE"][1]),
        "b": compare("table18-mark BLE", old["BLE"][1], marks["BLE"]),
        "b_table": compare("table18-table19 BLE", old["BLE"][1], new["BLE"][1]),
    }
    print("\ncase D_m dz_m target_horizontal_m combined_m each_m combined_floor_m each_floor_m")
    for case, (d, lo, hi) in cases.items():
        for target in (89.037, 250, 280):
            for dz in (0, h):
                flat = math.sqrt(target**2 - dz**2)
                gap, floor = abs(d - flat), max(0, flat - hi, lo - flat)
                assert floor <= gap
                print(f"{case} {target:.3f} {dz} {flat:.3f} {gap:.3f} {gap/2:.3f} "
                      f"{floor:.3f} {floor/2:.3f}")


if __name__ == "__main__":
    run(Path(sys.argv[1]))
