"""Check H and F in all 77 original recordings.

python -IB witness.py TABLE_FOLDER PRIVATE_MOVEMENT_CSV

Share only the checked recording iterator and track construction up to raw
echo residuals with the reconstruction. Select recordings before opening
the CSV. Compare every slot including newcomers and all empty files.
"""
import ast
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tracking import tracks
import lander  # loaded and checked by tracking
from build import files


def originals(path, names):
    """Load only the named original functions from the pinned sources."""
    code = (HERE.parent / path).read_bytes()
    hashes = dict(line.split()[::-1] for line in (HERE / "inputs.sha256").read_text().splitlines())
    if sha256(code).hexdigest() != hashes[path]:
        raise ValueError(f"changed source {path}")
    tree = ast.parse(code)
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    scope = {"np": np}
    exec(compile(tree, path, "exec"), scope)
    return [scope[k] for k in names]


runmed, sperm, separation, copy_share = originals(
    "adeon/neighbours.py", ("runmed", "sperm", "separation", "copy_share"))
line, move = originals("newcomer-course/newcomer_course.py", ("line", "move"))


def descending(w):
    t, z = w["t"][w["paired"]], w["dep"][w["paired"]]
    bins = np.floor(t / 20)
    ids, counts = np.unique(bins, return_counts=True)
    groups = [bins == b for b in ids[counts >= 3]]
    x = np.array([t[g].mean() for g in groups])
    y = np.array([np.median(z[g]) for g in groups])
    for stop in range(4, len(x) + 1):
        if y[0] >= 650 or y[stop-1] - y[0] < 60 or x[stop-1] - x[0] < 60:
            continue
        a, b = np.polyfit(x[:stop], y[:stop], 1)
        if .6 <= a <= 2.2 and np.median(abs(y[:stop] - a * x[:stop] - b)) < 20:
            return True
    return False


def reconstruct(raw, accepted, depth, cutoff=np.inf):
    t = raw["t"]
    k = accepted[(t[accepted] < cutoff) & (t[accepted] + raw["delay"][accepted] < cutoff)]
    if len(k) < 15:
        return None
    earlier = t[t < cutoff]
    mask = np.zeros(len(earlier), bool)
    mask[k] = True

    def smooth(values, width):
        return np.interp(earlier, t[k], runmed(values, width))

    az = smooth(np.degrees(np.unwrap(np.radians(raw["raw_az"][k]))), 15)
    el = smooth(raw["raw_el"][k], 15)
    lag = smooth(raw["delay"][k], 5)
    r, dep = lander.locate(el, lag, depth)
    return dict(t=earlier, paired=mask, az=az, el=el, r=r, dep=dep)


def recording(d, up, depth, low):
    roster = []
    for raw in tracks(d, up, depth, low):
        pairs = np.flatnonzero(raw["paired"])
        residuals = raw["off"][pairs]
        if not np.isfinite(residuals).all() or not np.all(raw["delay"][pairs] > 0):
            raise ValueError("invalid raw pair")
        keep = pairs[abs(runmed(residuals, 15)) <= 5]
        full = reconstruct(raw, keep, depth)
        if full is not None and sperm(full):
            roster.append((full, raw, keep))

    out = {}
    for i, (b, _, _) in enumerate(roster):
        t = b["t"][0]
        new = move(b, t, t + 150) if descending(b) else None
        if new is None:
            continue
        h, f = {}, {}
        for j, (a, raw, keep) in enumerate(roster):
            if i == j or a["t"][-1] < t + 30 or separation(a, b) < 5:
                continue
            if max(copy_share(a["t"], b["t"]), copy_share(b["t"], a["t"])) >= .25:
                continue
            prefix = reconstruct(raw, keep, depth, t)
            for k, end in enumerate((t, t - 120)):
                row = move(a, end - 120, end)
                if row is None or abs((row[4] - new[4] + 180) % 360 - 180) < 12:
                    continue
                h[j, k] = row
                cut = None if prefix is None else move(prefix, end - 120, end)
                if cut is not None:
                    f[j, k] = cut
        if h:
            for arm, rows in (("H", h), ("F", f)):
                if rows.keys() == h.keys():
                    out[i, "B", i, -1] = tuple(new)
                    for (j, k), row in rows.items():
                        out[i, arm, j, k] = tuple(row)
    return out


def verify(folder, private):
    expected, checked, chosen = {}, set(), {}
    for dep, stamp, run, d, up, depth, low in files(folder):
        file = str(dep), str(stamp)
        if file in checked:
            raise ValueError(f"duplicate recording {file}")
        checked.add(file)
        rows = recording(d, up, depth, low)
        if rows:
            chosen.setdefault(dep, []).extend(rows)
            for slot, row in rows.items():
                expected[file + (str(stamp)[:8], str(run)) + slot] = row
    if len(checked) != 77 or len(chosen) != 4:
        raise ValueError(f"missing qualifying deployment, found {sorted(chosen)}")

    actual = {}
    fields = "along across error_along error_across bearing range depth".split()
    with private.open(newline="") as stream:
        for r in csv.DictReader(stream):
            file = r["deployment"], r["stamp"]
            if file not in checked or r["arm"] not in ("B", "H", "F"):
                continue
            key = file + (r["day"], r["run"], int(r["newcomer"]), r["arm"],
                          int(r["whale"]), int(r["k"]))
            if key in actual:
                raise ValueError(f"duplicate CSV key {key}")
            actual[key] = tuple(float(r[f]) for f in fields)
    if expected.keys() != actual.keys():
        raise ValueError(f"missing {sorted(expected.keys()-actual.keys())[:5]}, "
                         f"extra {sorted(actual.keys()-expected.keys())[:5]}")
    for key, row in expected.items():
        if row != actual[key]:
            raise ValueError(f"{key} reconstructed {row}, CSV {actual[key]}")
    print(f"{len(checked)} recordings checked, {len(expected)} B/H/F rows agree in all seven fields")
    for dep, rows in sorted(chosen.items()):
        for arm in ("B", "H", "F"):
            slots = [k for (_, a, _, k) in rows if a == arm]
            print(dep, arm, slots.count(-1), "newcomers,", slots.count(0), "near,", slots.count(1), "early")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
