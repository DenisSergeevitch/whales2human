"""Offline decision replay from delay features alone. Python 3.11+, standard library."""

import csv
from itertools import combinations
from pathlib import Path


NOV = (78, 79, 80, 81)
GRIDS = ((129, 144), (146, 161), (163, 178))
BUCKET = (145, 162, 179)
JAN = tuple(i for grid, end in zip(GRIDS, BUCKET) for i in (*grid, end))
SLOTS = NOV + JAN
CELLS = [(i, j) for i in SLOTS for j in (NOV if i in NOV else (i,))]
INPUTS = ("hyd1", "hyd2", "hyd3", "hyd4")
BUOYS = "ABCD"
SHIFTS = (0, 13700)
FIELDS = ("slot", "start", "buoy", "template", "shift", "distinct",
          "lag1", "lag2", "rho1", "rho2", "model")


def read(path):
    result = {}
    with path.open(encoding="ascii", newline="") as stream:
        table = csv.DictReader(stream, delimiter="\t")
        assert tuple(table.fieldnames) == FIELDS
        for row in table:
            i, j = int(row["slot"]), int(row["start"])
            b, ch, shift = row["buoy"], row["template"], int(row["shift"])
            lag = (int(row["lag1"]), int(row["lag2"]))
            r = (float(row["rho1"]), float(row["rho2"]))
            assert all(-1.000001 <= v <= 1.000001 for v in r)
            key = (i, j, b, ch, shift)
            assert key not in result
            result[key] = (lag, min(map(abs, r)) >= .15, int(row["distinct"]), float(row["model"]))
    assert len(result) == 1104
    return result


def local(r, i, h, shift=0):
    lag, strong, _, _ = r[i, i, "-", h, shift]
    return strong and min(lag) >= 120 and max(lag) <= 235 and abs(lag[0] - lag[1]) <= 10


def useful(r, i):
    return [h for h in INPUTS if local(r, i, h) and not local(r, i, h, 13700)
            and r[i, i, "-", h, 0][2]]


def fits(r, i, j, b, h, shift, gate):
    lag, strong, _, model = r[i, j, b, h, shift]
    if not strong:
        return False
    if h == "speaker":
        return gate == "raw" or max(abs(u - model) for u in lag) <= 800
    if gate == "raw":
        return True
    near = r[i, i, "-", h, 0][0]
    corrected = [u + v for u, v in zip(lag, near)]
    if max(abs(d - model) for d in corrected) > 800:
        return False
    if gate == "inputs":
        return True
    drive = r[i, j, b, "speaker", shift][0]
    return (fits(r, i, j, b, "speaker", shift, gate)
            and max(abs(a - d) for a, d in zip(corrected, drive)) <= 100)


def support(r, i, j, shift=0, gate="joint", count=2, buoys=BUOYS):
    hs = ("speaker",) if gate in ("drive", "rawdrive") else useful(r, i)
    size = 1 if gate in ("drive", "rawdrive") else count
    if gate == "rawdrive":
        gate = "raw"
    best = ""
    # Require one fixed subset of inputs throughout a buoy comparison.
    for subset in combinations(hs, size):
        found = "".join(b for b in buoys
                        if all(fits(r, i, j, b, h, shift, gate) for h in subset))
        if len(found) > len(best):
            best = found
    return best


def matches(r, **options):
    return [(i, j) for i, j in CELLS if len(support(r, i, j, **options)) >= 3]


def report(r):
    print("slot | useful inputs | good near matches (including duplicate channels)")
    for i in SLOTS:
        print(i, ",".join(useful(r, i)) or "-", sum(local(r, i, h) for h in INPUTS))
    print("slot start | raw ADC | raw DAC | range ADC | range DAC | joint | shifted joint")
    for i, j in CELLS:
        gates = ("raw", "rawdrive", "inputs", "drive", "joint")
        print(i, j, *(support(r, i, j, gate=g) or "-" for g in gates),
              support(r, i, j, 13700) or "-")
    for gate in ("raw", "rawdrive"):
        print(gate, "aligned", matches(r, gate=gate), "shifted", matches(r, gate=gate, shift=13700))
    reused = []
    for i, j in matches(r, gate="rawdrive", shift=13700):
        for b in support(r, i, j, shift=13700, gate="rawdrive"):
            x, y = (r[i, j, b, "speaker", t][0] for t in SHIFTS)
            reused.extend(u == v + 13700 for u, v in zip(x, y))
    print("raw shifted drive windows reusing aligned sample", sum(reused), "of", len(reused))
    for i, j in ((80, 78), (81, 79)):
        print(i, j, "all input pair votes",
              {a[-1] + c[-1]: "".join(b for b in BUOYS if all(
                  fits(r, i, j, b, h, 0, "joint") for h in (a, c)))
               for a, c in combinations(useful(r, i), 2)})
    for g in ("inputs", "drive", "joint"):
        print(g, "aligned", matches(r, gate=g), "shifted", matches(r, gate=g, shift=13700))
    print("one input", matches(r, count=1))
    for b in BUOYS:
        print("omit", b, matches(r, buoys=BUOYS.replace(b, "")))
    near_shifts = sum(local(r, i, h, 13700) for i in SLOTS for h in INPUTS)
    good = matches(r)
    grid = [sum((i, i) in good for i in group) for group in GRIDS]
    nov = [(i, j) for i, j in good if i in NOV]
    ends = sum((i, i) in good for i in BUCKET)
    print("grid", grid, "bucket", ends, "local shifted", near_shifts, "Nov", nov)
    if min(grid) == 0 or sum(grid) < 4 or ends or near_shifts or matches(r, shift=13700):
        print("UNRESOLVED: control or coverage gate failed")
    elif nov != [(80, 78), (81, 79)]:
        print("FAILED: different November pattern")
    else:
        print("SUPPORTED: November pattern and controls")


def earlier(r, path):
    p = {}
    controls = {"early": [], "displaced": [], "duplicates": []}
    with path.open(encoding="ascii") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            i, j = int(row["slot"]), row["start"]
            lag = int(row["lag1"]), int(row["lag2"])
            high = min(abs(float(row["rho1"])), abs(float(row["rho2"]))) >= .15
            z = (i, j, row["buoy"], row["channel"], int(row["shift_s"]))
            assert z not in p
            p[z] = lag, high
            if row["channel"] == "speaker":
                group = ("duplicates" if row["buoy"] == "-" else
                         "displaced" if z[-1] else "early" if j.startswith("E") else "")
                if group:
                    controls[group].extend(abs(float(row[k])) for k in ("rho1", "rho2"))
    assert len(p) == 684
    for kind, scores in controls.items():
        print(kind, "drive windows", len(scores), "largest absolute score", f"{max(scores):.8f}")
    def vote(i, key, b, t):
        lag, high = p[i, key, b, "speaker", t]
        return high and abs(lag[1] - lag[0]) <= 100

    def agree(i, key, b, h):
        delta, strong = p[i, key, b, h, 0]
        delay = r[i, i, "-", h, 0][0]
        direct = p[i, key, b, "speaker", 0][0]
        return strong and max(abs(v + u - t) for v, u, t in zip(delta, delay, direct)) <= 100

    duplicate = [(i, j) for i in NOV for j in NOV if i != j and vote(i, str(j), "-", 0)]
    print("drive duplicates", duplicate)
    print("slot start | aligned | with shared inputs | earlier | later")
    aligned, shifted, omitted = [], [], {b: [] for b in BUOYS}
    for i in NOV:
        for key in ("E0", "E1", "78", "79", "80", "81"):
            groups = ["".join(b for b in BUOYS if vote(i, key, b, t)) for t in (0, -2, 2)]
            evidence = ["".join(b for b in groups[0] if all(agree(i, key, b, h) for h in hs))
                        for hs in combinations(useful(r, i), 2)]
            shared = max(evidence, key=len, default="")
            print(i, key, groups[0] or "-", shared or "-", groups[1] or "-", groups[2] or "-")
            if max(map(len, groups[1:])) >= 3:
                shifted.append((i, key))
            if len(groups[0]) >= 3:
                aligned.append((i, key))
                for b in BUOYS:
                    if len(groups[0].replace(b, "")) >= 3:
                        omitted[b].append((i, key))
    print("aligned", aligned, "shifted", shifted)
    print("omit", omitted)
    if duplicate or shifted or [(i, k) for i, k in aligned if k.isdigit()] != [(80, "78"), (81, "79")]:
        print("UNRESOLVED: earlier test control or coverage failure")
    elif any(k.startswith("E") for _, k in aligned):
        print("FAILED: an earlier start matched")
    else:
        print("SUPPORTED: no earlier hit under the fixed search")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled.")
    rows = read(Path(__file__).with_name("peaks.tsv"))
    report(rows)
    earlier(rows, Path(__file__).with_name("early-peaks.tsv"))
