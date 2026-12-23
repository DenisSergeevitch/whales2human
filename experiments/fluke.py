"""Compare bearing projections with visual and receiver histories. No position output."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from math import atan2, cos, degrees, isfinite, radians, sin
from pathlib import Path
from statistics import mean

PINS = """
969c656b69a362a00d9d07bd682f4b277f600186937ed57989f994df5fb3b184  2024-02-29aoa.csv
142271550f22405f420514ad11e442b884d53ea6e40a4469a04c7fbf1984a5e8  2024-02-29ground_truth.csv
4e263dcef21c5e3aac05c879c1604b0faf807e5559e151d10cc4c148da928d15  2024-03-01aoa.csv
806a8f6c8ed12c8b6c1bbd2baff1158898d6cd33d125e1a5ecb90a70f5da6342  2024-03-01ground_truth.csv
99041dee27b570a0d095019eddfca2600fdcd89504aba39858675a393ba77a2a  2024-03-02aoa.csv
5ab8534f7867579ed1f6243f9f92d4ce34acec36709c5dc67a4e23a945579d1a  2024-03-02ground_truth.csv
fe50070d2ff31ea7573bb159f9015274f994fe6f229b0b766754738e75db7a31  2024-03-04aoa.csv
9b1e2079284c56a8c1d0ecab0c484671033d2819c7b4999ed1bc763a82c7c4ae  2024-03-04ground_truth.csv
"""
METHODS = "late prior boat midpoint velocity early mirror other minus10 plus10 best".split()


def read_files(root):
    tables = defaultdict(dict)
    for entry in PINS.splitlines():
        if not entry:
            continue
        digest, filename = entry.split()
        raw = (root / filename).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"file mismatch {filename}")
        rows = csv.reader(raw.decode("ascii").splitlines())
        tables[filename[:10]][filename[10:-4]] = [list(map(float, r)) for r in rows]
    return tables


def dot(a, b):
    return (a * b.conjugate()).real


def project(prior, receiver, angles, rotation=0):
    choices = []
    for a in angles:
        theta = radians(a + rotation)
        ray = complex(sin(theta), cos(theta))
        distance = max(0, dot(prior - receiver, ray))
        choices.append(receiver + distance * ray)
    return sorted(choices, key=lambda p: abs(p - prior))


def score(history, target, first, last):
    # Coordinates are east + i*north, in metres from the late receiver.
    end, lon, lat, angles = last

    def local(x, y):
        return 6371000 * complex(radians(x - lon) * cos(radians(lat)), radians(y - lat))

    t, x, y = history[-1]
    prior = local(x, y)
    velocity = 0j
    if len(history) > 1:
        t0, x0, y0 = history[-2]
        velocity = (prior - local(x0, y0)) / (t - t0)
    late = project(prior, 0j, angles)
    chosen = late[0]
    mirror = 2 * dot(prior, chosen) * prior / abs(prior)**2 - chosen if prior else chosen
    _, x1, y1, a1 = first
    early = project(prior, local(x1, y1), a1)[0]
    points = [chosen, prior, 0j, prior / 2, prior + velocity * (end - t), early, mirror,
              late[-1], project(prior, 0j, angles, -10)[0], project(prior, 0j, angles, 10)[0]]
    # Target enters only here. The last column allows hindsight about side.
    truth = local(*target[1:])
    errors = [abs(p - truth) for p in points]
    tie = len(late) == 2 and abs(late[0] - prior) == abs(late[1] - prior)
    return errors + [min(errors[0], errors[7])], chosen == 0j, tie


def direction(history, target, valid, first, last):
    # Separate retrospective check. Here the answer is deliberately available.
    end, lon, lat, angles = last
    past = [a for a in valid if a[0] <= end - 60]
    before = max(past, key=lambda a: a[0]) if past else first

    def offset(p):
        return 6371000 * complex(radians(p[1] - lon) * cos(radians(lat)), radians(p[2] - lat))

    truth, prior, motion = offset(target), offset(history[-1]), -offset(before)
    if not truth or not motion:
        return None

    def error(angle, point=truth):
        azimuth = degrees(atan2(point.real, point.imag))
        return abs((angle - azimuth + 180) % 360 - 180)

    choice = min(angles, key=lambda a: error(a, prior)) if prior else angles[0]
    hdg = degrees(atan2(motion.real, motion.imag))
    axis = min(error(hdg), error(hdg + 180))
    circle = [min(error(a + turn) for a in angles) for turn in range(360)]
    floor = min(abs(p - truth) for p in project(truth, 0j, angles))
    return [circle[0], axis, error(choice), floor, *circle[1:]]


def directional_summary(rows):
    rows = [(d, i, r) for d, i, _, r in rows if r is not None]
    print("direction pairs", len(rows), "fields: oracle_deg boat_axis_deg chosen_deg free_range_m")
    for d, i, r in rows:
        print("angles", d, i, fmt(r[:4]))
    dates = sorted({d for d, _, _ in rows})
    if len(dates) < 3:
        print("direction inconclusive")
        return
    passed = True
    for omit in [None, *dates]:
        values = summary([r for r in rows if r[0] != omit])
        # Equal but opposite changes can cancel exactly across dates.
        # Keep numerical ties in the planned "as good" count.
        delta = [v - values[0] for v in values[4:]]
        ties = sum(abs(x) <= 1e-10 for x in delta)
        ties_or_better = ties + sum(x < -1e-10 for x in delta)
        print("omit", omit, fmt(values[:4]), "rotations as good", ties_or_better, "/ 359", "ties", ties)
        passed &= values[0] < values[1] and ties_or_better <= .05 * 359
    print("direction robust win", passed)


def cases(date, data):
    bytime = defaultdict(list)
    for t, x, y, *_ in data["ground_truth"]:
        if all(map(isfinite, (t, x, y))):
            bytime[t].append((x, y))
    fixes = [(t, *map(mean, zip(*bytime[t]))) for t in sorted(bytime)]
    obs = []
    # The four pinned real tracks have seven columns and acoustic-only provenance.
    for t, x, y, single, a, b, _ in data["aoa"]:
        angles = list(filter(isfinite, (a, b))) or list(filter(isfinite, (single,)))
        if angles and all(map(isfinite, (t, x, y))):
            obs.append((t, x, y, angles))
    print(date, "fixes rows/unique", len(data["ground_truth"]), len(fixes),
          "acoustic rows/valid", len(data["aoa"]), len(obs))
    for i in range(1, len(fixes)):
        start, finish = fixes[i-1][0], fixes[i][0]
        valid = [o for o in obs if start < o[0] < finish]
        if not valid:
            print(date, i, "abstain")
            continue
        first = min(valid, key=lambda o: o[0])
        last = max(valid, key=lambda o: o[0])
        err, clipped, tie = score(fixes[:i], fixes[i], first, last)
        print(date, i, len(valid), "gap/first-after/last-before (s)",
              int(finish-start), int(first[0]-start), int(finish-last[0]),
              "candidates/zero/tie", len(last[3]), int(clipped), int(tie), fmt(err))
        yield date, i, err, direction(fixes[:i], fixes[i], valid, first, last)


def fmt(values):
    return " ".join(f"{v:.3f}" for v in values)


def summary(rows):
    groups = defaultdict(list)
    for d, i, err in rows:
        groups[d].append(err)
    per_date = {d: list(map(mean, zip(*values))) for d, values in groups.items()}
    return list(map(mean, zip(*per_date.values())))


def main(root):
    print("metres", *METHODS)
    both = [r for d, data in read_files(root).items() for r in cases(d, data)]
    rows = [r[:3] for r in both]
    dates = sorted({d for d, _, _ in rows})
    print("scored", len(rows), "dates", len(dates))
    if len(dates) < 3:
        print("inconclusive")
        return
    for d in dates:
        print("only", d, fmt(summary([r for r in rows if r[0] == d])))
    runs = [summary(rows)]
    print("all", fmt(runs[0]))
    for d in dates:
        runs.append(summary([r for r in rows if r[0] != d]))
        print("omit", d, fmt(runs[-1]))
    print("odd pairs", fmt(summary([r for r in rows if r[1] % 2])))
    print("robust win", all(v[0] < min(v[1:7]) for v in runs))
    directional_summary(both)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
