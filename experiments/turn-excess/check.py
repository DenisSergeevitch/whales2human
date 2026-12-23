"""Independently reconstruct the turn-excess forecasts and check frozen rows."""

import csv
import hashlib
import sys
from decimal import Decimal
from math import floor
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat

DEV = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
LATER = ("097a", "100b", "103a", "115b", "134a")
RELEASE = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def checked(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    return path


def read_calls(root, tags):
    wanted = set(tags)
    calls = {}
    with checked(root / "retag.csv", RETAG).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"].removeprefix("sw")
            if tag not in wanted:
                continue
            focal, whale = float(r["Focal"] or "nan"), int(r["Whale"] or 0)
            role = 0 if focal == 1 and whale == 1 else 1 if focal == 0 and whale > 1 else None
            gaps = tuple(Decimal(r[f"ICI{k}"] or 0) for k in range(1, 41))
            calls.setdefault(tag, []).append((line, Decimal(r["TsTo"]), role,
                                               r["IDN"], gaps))
    return calls


def load_sensor(root, tag):
    pins = Path(__file__).parents[1] / "translator" / "sensors.sha256"
    (digest, name), = (x.split() for x in pins.read_text().splitlines()
                       if f"_{tag}prh" in x)
    mat = loadmat(checked(root / name, digest), squeeze_me=True,
                  variable_names=["p", "head", "pitch", "roll", "fs"])
    fs = Decimal(str(mat["fs"]))
    data = np.column_stack([mat[k] for k in ("p", "head", "pitch", "roll")])
    if tag in RELEASE:
        data = data[:floor(fs * (RELEASE[tag] - 30))]
    return fs, data


def angle(a, b):
    dot = np.sum(a * b, axis=-1)
    return np.degrees(np.arccos(np.clip(dot, -1, 1)))


def vectors(h, p):
    return np.column_stack((np.cos(p) * np.cos(h), np.cos(p) * np.sin(h), np.sin(p)))


def excess(v):
    turn = angle(v[:-1], v[1:]).sum()
    direct = angle(v[0], v[-1])
    return np.log1p(max(0., turn - direct))


def select(day, fs, data):
    seq = sorted(day, key=lambda c: (c[1], c[0]))
    # Stream arrivals only through each issue. Unseen starts cannot veto
    # a decision. Stop extending each earlier train at its first future mark.
    def competitor(row, t):
        for j, u, _, _, gaps in seq:
            if u > t+1:
                break
            if j == row:
                continue
            if u >= t-Decimal(".1"):
                return True
            for g in gaps:
                u += g
                if u > t+1:
                    break
                if u >= t-Decimal(".1"):
                    return True
        return False

    selected, ready = [], -float("inf")
    for c in seq:
        row, t, role, wearer, gaps = c
        a, b = gaps[:2]
        if role != 1 or min(a, b) < Decimal(".015") or a + b > 1 or t < ready:
            continue
        start, end = floor((t-15)*fs), floor((t+1)*fs)
        if start < 0 or end >= len(data) or not np.isfinite(data[start:end+1]).all():
            continue
        if competitor(row, t):
            continue
        ready = t + 4
        selected.append(c)
    return selected


def features(day, fs, data):
    histories = {role: sorted(c[1] for c in day if c[2] == role) for role in (0, 1)}
    out = []
    for c in select(day, fs, data):
        row, t, role, wearer, gaps = c
        ix = [floor((t + s) * fs) for s in range(-15, 7)]
        if ix[-1] >= len(data) or not np.isfinite(data[ix[0]:ix[-1]+1]).all():
            continue
        x = data[ix]
        # Each tick is independently floored; q is onset + 1 second.
        q = 16
        v = vectors(x[:, 1], x[:, 2])
        h = [x[q, 0], x[q, 2], np.sin(x[q, 3]), np.cos(x[q, 3])]
        for lag in (2, 8):
            h.extend(x[q, [0, 2]] - x[q-lag, [0, 2]])
        h.extend(angle(v[i], v[i+1]) for i in range(q-8, q))
        h.extend((excess(v[q-8:q-3]), excess(v[q-4:q+1])))
        for role_id in (0, 1):
            prev = [u for u in histories[role_id] if t-10 <= u < t]
            h.extend((len(prev), float(t-prev[-1]) if prev else 10))
        h.append(float(gaps[0] + gaps[1]))
        out.append((row, float(abs(gaps[0]-gaps[1])/(gaps[0]+gaps[1])),
                    excess(v[q+1:q+6]), h))
    return out


def ridge(train, test):
    y, x = train[:, 0], train[:, 1:]
    active = np.ptp(x, axis=0) > 0
    x = x[:, active]
    mu, sd = x.mean(0), x.std(0)
    z = (x-mu)/sd
    design = np.vstack((z, np.sqrt(10)*np.eye(len(mu))))
    beta = np.linalg.lstsq(design, np.r_[y-y.mean(), np.zeros(len(mu))], rcond=None)[0]
    return y.mean() + ((test[:, active]-mu)/sd) @ beta


def panel(root, tags, csv_path):
    needed = set(tags) | set(DEV)
    calls = read_calls(root, needed)
    wearers, samples = {}, {}
    for tag in sorted(needed):
        day = calls.get(tag, [])
        wearers[tag] = {c[3] for c in day if c[2] == 0 and c[3] != "9999"}
        fs, data = load_sensor(root, tag)
        samples[tag] = features(day, fs, data)
    predicted = {}
    for tag in tags:
        train_rows = [s for d in DEV if d != tag and not wearers.get(d, set()) & wearers[tag]
                      for s in samples[d]]
        test_rows = samples[tag]
        if not test_rows:
            continue
        tr_y = np.array([s[2] for s in train_rows])
        tr_x = np.array([s[3] for s in train_rows])
        te_x = np.array([s[3] for s in test_rows])
        history = ridge(np.column_stack((tr_y, tr_x)), te_x)
        source = ridge(np.column_stack((tr_y, tr_x, [s[1] for s in train_rows])),
                       np.column_stack((te_x, [s[1] for s in test_rows])))
        for s, h, p in zip(test_rows, history, source):
            predicted[tag, s[0]] = (s[2], h, p, s[3][-6], s[1], (s[2]-h)**2-(s[2]-p)**2)
    check(csv_path, predicted)
    return {row: values[:3] for (_, row), values in predicted.items()}


def check(path, predicted):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fields = "observed history source repeat imbalance saved".split()
        if reader.fieldnames != ["tag", "row", *fields]:
            raise ValueError("Unexpected forecast columns")
        seen = set()
        largest = 0.
        for item in reader:
            key = (item["tag"], int(item["row"]))
            if key in seen or key not in predicted:
                raise ValueError(f"Duplicate or unexpected row {key}")
            seen.add(key)
            actual = np.array([float(item[k]) for k in fields])
            expected = np.asarray(predicted[key])
            largest = max(largest, np.max(np.abs(actual-expected)))
            if not np.isfinite(actual).all() or np.max(np.abs(actual-expected)) > 1e-6:
                raise ValueError(f"Forecast mismatch at {key}: {actual} != {expected}")
    missing = predicted.keys() - seen
    if missing:
        raise ValueError(f"Missing {len(missing)} rows, including {next(iter(missing))}")
    print(f"{path.name}: {len(seen)} rows agree, max difference {largest:.3g}")


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: python3 -I experiments/turn-excess/check.py D early.csv [later.csv]")
    root = Path(sys.argv[1]).resolve()
    dev = panel(root, DEV, Path(sys.argv[2]))
    if len(sys.argv) == 4:
        later = panel(root, LATER, Path(sys.argv[3]))
        # Retrospective links only. Run after closing both comparisons.
        audit = Path(__file__).resolve().parents[1] / "incoming" / "audit.py"
        run_path(str(audit))["paired"](root / "retag.csv", dev, later)


if __name__ == "__main__":
    main()
