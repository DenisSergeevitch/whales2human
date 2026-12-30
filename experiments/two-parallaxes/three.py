"""Optional T-4953 check on the published T-4935 *summary*, without importing that PR."""

import csv
import hashlib
import re
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from certificate import GAPS, M, NEAR, PRIMARY, down, margin
from geometry import sine
from parallax import certified

PIN = "8b5ee6d04dceb78bf4a1c58ba7a0a8a53579765fc69983eda085820c02530357"


def check_delays(case, block, ledger):
    # Source result is in 384/705 order, each A then B, B24/B48/P for each.
    gaps = {}
    signed = []
    for station in GAPS[case]:
        selected = {}
        for role in "AB":
            for tag in PRIMARY:
                row = ledger[case, station, role, tag]
                signed.append(tuple(int(row[k]) for k in ("d23", "d24", "d34")))
            selected[role] = int(ledger[case, station, role, "P"]["tick_delta"])
        g = GAPS[case][station]
        gaps[station] = (g, g + selected["B"] - selected["A"])
        expected = f"{station} axis/date count/contrasts "
        (line,) = [s for s in block.splitlines() if s.startswith(expected)]
        assert line.endswith("gaps in samples " + str(list(gaps[station])))
        assert F(line.removeprefix(expected).split()[0]) * 10 == int(
            ledger[case, station, "A", "B24"]["yaw10"]
        )
    lags = [
        tuple(map(int, z)) for z in re.findall(r"^  \[(-?\d+), (-?\d+), (-?\d+)\] ", block, re.M)
    ]
    assert len(lags) == 12 and signed == lags
    return gaps


def forward(primary, arcs, gaps):
    # Express both B and A as angles from each station's inward baseline.
    def interval(device, role):
        mid, radius, _ = arcs[device, role]
        value = mid if device == 384 else 180000 - mid
        assert 10000 < value - radius <= value + radius < 170000
        return value - radius, value + radius

    P = primary
    Q = 1089 - P
    a, A = interval(P, "A")
    b, B = interval(P, "B")
    f, H = interval(Q, "A")
    g, G = interval(Q, "B")
    assert min(a + f, b + g) - 20000 > 90000 and b + g - 20000 < 180000
    assert G + 10000 <= 90000 <= b - 10000 and f > G and b > A
    phi = b - A
    psi = H - g
    assert 0 <= psi - phi < 90000
    denom = sine(b + g - 20000).hi
    q = sine(g - 10000).lo
    r = q / denom
    v = sine(psi - phi).hi

    def coefficient(t):
        return 2 * M * M * sine(t // 2).lo ** 2

    k = coefficient(phi)
    C = 1 / arcs[P, "A"][2]
    other = sine(B + 10000).lo / denom * coefficient(f - G) * arcs[Q, "A"][2]
    score_q = margin(250 * other, max(gaps[Q]))
    reverse = margin(F(0), -min(gaps[Q]))

    def limit(value):
        return min(reverse, max(score_q, margin(250 * value, max(gaps[P]))))

    plain = k * r / C
    joint = max(plain, certified(r, k, v, q, C))
    return limit(plain), limit(joint), reverse


def check(source):
    text = source.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(text).hexdigest() != PIN:
        raise ValueError("Use result.txt at T-4935 c37c354")
    with Path(__file__).with_name("lags.csv").open(newline="") as file:
        ledger = {
            (int(x["case"]), int(x["station"]), x["role"], x["tag"]): x
            for x in csv.DictReader(file)
        }
    for case in (9, 18):
        block = text.decode().split(f"\ncase {case} ", 1)[1].split("\ncase ", 1)[0]
        gaps = check_delays(case, block, ledger)
        (chosen,) = [s for s in block.splitlines() if s.startswith("grid 8 highest ")]
        (all_peaks,) = [s for s in block.splitlines() if s.startswith("grid 8 all peaks ")]
        assert chosen.split("[", 1)[1] == all_peaks.split("[", 1)[1]
        entries = re.findall(r"\((\d+), (\d+), '([0-9.]+)', \d+\)", chosen)
        keys = [(d, w) for d in (384, 705) for w in "AB"]
        arcs = {k: (int(x), int(y), F(z)) for k, (x, y, z) in zip(keys, entries, strict=True)}
        before, after, rev = forward(NEAR[case], arcs, gaps)
        print(
            case,
            "36/36 base lags agree, 2/2 gap pairs agree, signed ms before / after / reverse",
            *[down(x, 6) for x in (before, after, rev)],
            "pass",
            after > 15,
        )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    check(Path(sys.argv[1]))
