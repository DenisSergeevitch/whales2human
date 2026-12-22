"""T-1103. Audit the labels and reconstruct two horizontal courses in S272S."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import asin, atan2, degrees, dist
from pathlib import Path
import re
import sys

from pypdf import PdfReader

DIGEST = "9e52443864dee156527c97d5809a03172f48a2a585340fbf90f48d3acd40e031"
# Local metres read from Fig. 8.3, not a map. See the report for calibration.
A, B = (96, 70), (370, 46)
R = [(96, 128), (155, 30), (4, 0), (14, 115)]
# R1 through R4 printed beside the waveforms in Figs. 9.4 and 9.6.
ALPHA = [(82, 41, 150, 144), (163, 178, 175, 169)]


def read(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected S272S Dalhousie PDF")
    text = " ".join(PdfReader(path).pages[178].extract_text().split())
    table = re.findall(r"(\d{6}) (\d\d:\d\d:\d\d) (\d\.\d+|n/a) "
                       r"(?:inside array|[\d.]+) ([\d.]+)", text)
    if Counter(row[0] for row in table) != {"051403": 14, "061703": 8}:
        raise ValueError("Check extraction of printed p. 160")
    events = defaultdict(list)
    for session, stamp, ipi, rms in table:
        h, m, s = map(int, stamp.split(":"))
        key = None if ipi == "n/a" else round(100 * float(ipi))
        events[session].append((3600*h + 60*m + s, key, float(rms)))
    return events


def audit(rows):
    # Generous screen only. No inference of individual identity from IPI.
    multiplicity = Counter(t for t, _, _ in rows)
    missing = few = tied = last = 0
    for t, a, _ in rows:
        if a is None:
            missing += 1
            continue
        prior = {b for u, b, _ in rows if t-60 <= u < t and b is not None
                 and abs(a-b) > 5}
        if not any(abs(b-c) > 5 for b, c in combinations(prior, 2)):
            few += 1
        elif multiplicity[t] > 1:
            tied += 1
        elif t == max(multiplicity):
            last += 1
        else:
            raise ValueError("Inspect another possible cue before scoring")
    print("rows, missing IPI, <2 prior alternatives, tied, terminal, scorable",
          len(rows), missing, few, tied, last, len(rows)-missing-few-tied-last)


def bearing(p, q):
    return degrees(atan2(q[1] - p[1], q[0] - p[0]))


def gap(x, y):
    return abs((x - y + 180) % 360 - 180)


def course(p, other, angles, spread):
    target = bearing(p, other)
    rays = [bearing(p, r) for r in R]
    trials = []
    for i in range(-1800, 1800):
        h = i / 10
        errors = [gap(h, ray) - a for ray, a in zip(rays, angles)]
        trials.append((h, errors))

    def fit(omit=None):
        return min(trials, key=lambda x: sum(e*e for j, e in enumerate(x[1]) if j != omit))

    h, errors = fit()
    all_ok = [gap(v, target) for v, e in trials if max(map(abs, e)) <= 5]
    print(f"course {h:.1f}, partner {target:.1f}, offset {gap(h, target):.1f}, "
          f"max residual {max(map(abs, errors)):.2f}")
    print("courses without R1, R2, R3, R4", [fit(i)[0] for i in range(4)])
    if not all_ok:
        print("No compatible course")
        return
    for label, pad in [("printed angles", 0), ("positions", spread),
                       ("positions + course", spread + 15)]:
        lo, hi = max(0, min(all_ok)-pad), min(180, max(all_ok)+pad)
        print(f"{label} {lo:.2f} to {hi:.2f}",
              *("within" if hi <= cut else "outside" if lo > cut else "unresolved"
                for cut in (45, 90)))


def main(path):
    events = read(path)
    for session, rows in events.items():
        print(session)
        audit(rows)
    first = events["051403"]
    start = min(t for t, _, _ in first)
    rms = {i: r for t, i, r in first if t == start}
    radius = 2*(rms[295] + rms[247]) + 10
    width = degrees(asin(radius / dist(A, B)))
    print(f"separation {dist(A, B):.1f} m, stress {radius:g} m, bearing +/-{width:.2f} deg")
    course(A, B, ALPHA[0], width)
    course(B, A, ALPHA[1], width)
    later = [r for t, _, r in first if t == start + 33]
    print(f"second pair stress {2*sum(later)+10:g} m")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
