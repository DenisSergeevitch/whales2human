"""Rebuild T-426 twice and hold its training and evaluation moments fixed."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import stroke_pause as parent

LIMIT = {
    "106a": 30625,
    "106b": 32120,
    "114b": 23360,
    "119a": 33440,
    "119b": 31580,
    "061b": 26800,
    "078a": 35570,
    "078b": np.inf,
    "078c": 16346,
    "085a": 34230,
    "090a": 36851,
    "090b": 32480,
}
DATES = parent.DEV_DATES


def calibration():
    path = HERE / "nose-axis/stays.csv"
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"
    ):
        sys.exit("Unexpected calibration")
    stays = defaultdict(list)
    with path.open(newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["tag"][-4:]
            if tag in LIMIT and (r["drifts"] == "1" or float(r["off"]) >= 20):
                matrix = np.array(
                    [[float(r[f"{axis}_{dim}"]) for dim in "xyz"] for axis in ("forward", "right", "up")]
                )
                stays[tag].append((int(r["from_s"]), int(r["to_s"]), matrix))
    return stays


def reconstruct(root, stays):
    pins = parent.manifest()
    all_rows, dates = parent.load_codas(root, pins)
    rows = [r for r in all_rows if r["tdate"] in DATES]
    flags = parent.flag_duplicates(rows)
    for tag in LIMIT:
        if dates[tag] not in DATES or not (root / parent.sensor_name(tag, pins)).is_file():
            sys.exit(f"Missing development tag: {tag}")
    print("development annotations", len(rows), "flagged", len(flags))

    def revised(path, variable_names):
        data = loadmat(path, variable_names=[*variable_names, "A"])
        pitch = data["pitch"]
        for a, b, matrix in stays[Path(path).name[5:9]]:
            section = slice(a * 10, b * 10)
            rotated = data["A"][section] @ matrix.T
            cosine = rotated[:, 0] / np.linalg.norm(rotated, axis=1)
            pitch[section] = np.arcsin(np.clip(cosine, -1, 1)).reshape(pitch[section].shape)
        return data

    tables = []
    for loader in (loadmat, revised):
        with patch.object(parent, "loadmat", loader):
            cases, _, cues, controls, sensors = parent.build(root, pins, rows, dates, flags)
        if set(sensors) != set(LIMIT) or any(s["fs"] != 10 for s in sensors.values()):
            sys.exit("Unexpected tags or rate")
        for arm, counts in (("cue", cues), ("grid", controls)):
            total = sum(counts.values(), Counter())
            print(arm, total.total(), dict(sorted(total.items())))
        table = {(r["tag"], r["cue"], r["line"] or r["t"]): r for r in cases}
        if len(table) != len(cases):
            sys.exit("Duplicate case")
        digest = hashlib.sha256()
        for line in sorted(
            f"{tag} {row['line']} {row['t']:.9f} {row['Y']}\n" for (tag, _, _), row in table.items()
        ):
            digest.update(line.encode())
        print("labels", digest.hexdigest())
        tables.append(table)
    return *tables, {r["line"] for r in rows if 0 in r["gaps"]}


def score(label, rows, dates=DATES):
    folds = parent.lodo(rows, dates)
    if set(folds) != set(dates) - {"2015-03-19"}:
        sys.exit(f"{label}: different scoring dates")
    gain = mean(f["gain"] for f in folds.values())
    print(label, f"{gain:+.10f}", *(f"{v['gain']:+.9f}" for v in folds.values()))
    return gain


def counts(rows):
    return [
        (sum(r["Y"] for r in rows if r["cue"] == arm), sum(r["cue"] == arm for r in rows))
        for arm in (1, 0)
    ]


def replay(old, new):
    for name, table, expected, target in (
        ("published", old, (15, 95), 0.0000687),
        ("revised", new, (12, 97), -0.0002027),
    ):
        rows = list(table.values())
        print(name, counts(rows))
        gain = score(name, rows)
        if counts(rows)[0] != expected or abs(gain - target) > 5e-8:
            sys.exit("Parent replay mismatch")


def displaced(rows):
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    for group in by_tag.values():
        group.sort(key=lambda r: r["t"])
        for i, row in enumerate(group):
            yield dict(row, cue=group[i - len(group) // 2]["cue"])


def compare(old, new, zero, stays):
    keys = sorted(old.keys() & new.keys())
    a, b = [old[k] for k in keys], [new[k] for k in keys]
    if any((x["date"], x["t"]) != (y["date"], y["t"]) for x, y in zip(a, b)):
        sys.exit("Time mismatch")
    for table, other in ((old, new), (new, old)):
        print("exclusive", counts([table[k] for k in table.keys() - other.keys()]))
    print("shared", counts(a), counts(b))
    for arm in (1, 0):
        transitions = Counter((old[k]["Y"], new[k]["Y"]) for k in keys if k[1] == arm)
        print("cue" if arm else "grid", sorted(transitions.items()))
    for key in sorted(old.keys() | new.keys()):
        if key[1]:
            before = old.get(key, {}).get("Y", "-")
            after = new.get(key, {}).get("Y", "-")
            if before != after:
                print("cue change", key[0], key[2], before, after)
    for date in DATES:
        print(date, *(counts([r for r in rows if r["date"] == date]) for rows in (a, b)))
    gain_a = score("shared original", a)
    gain_b = score("shared revised", b)
    print("same-moment reversal", gain_a > 0 > gain_b)
    labels = score("labels only", [dict(x, Y=y["Y"]) for x, y in zip(a, b)])
    score("history only", [dict(y, Y=x["Y"]) for x, y in zip(a, b)])
    if gain_a > 0 > labels:
        for arm in (1, 0):
            score(
                f"labels for cue={arm}",
                [dict(x, Y=y["Y"]) if x["cue"] == arm else x for x, y in zip(a, b)],
            )
    for date in DATES:
        for name, rows in (("original", a), ("revised", b)):
            score(
                f"omit {date} {name}",
                [r for r in rows if r["date"] != date],
                [d for d in DATES if d != date],
            )

    def safe(x, y):
        t = x["t"]
        return (
            max(x["phase"], y["phase"]) < 1
            and x["line"] not in zero
            and t + 15 < LIMIT[x["tag"]]
            and not any(t - 30 <= edge <= t + 15 for lo, hi, _ in stays[x["tag"]] for edge in (lo, hi))
        )

    keep = [k for k in keys if safe(old[k], new[k])]
    for table, rows in ((old, a), (new, b)):
        guarded = [table[k] for k in keep]
        print("guarded", counts(guarded))
        score("guarded", guarded)
        score("displaced", list(displaced(rows)))


def deletions(old, new):
    """Post hoc influence audit on original measurements only."""
    dropped = old.keys() - new.keys()
    cues = {k for k in dropped if k[1]}
    controls = dropped - cues

    def refit(name, exclude):
        return score(name, [v for k, v in old.items() if k not in exclude])

    loss = refit("omit exclusive cues", cues)
    refit("omit exclusive controls", controls)
    if loss < 0:
        refit("omit late exclusive cues", {k for k in cues if old[k]["Y"]})
        for key in sorted(cues):
            refit(f"omit line {key[2]}", {key})


if __name__ == "__main__":
    stays = calibration()
    old, new, zero = reconstruct(Path(sys.argv[1]), stays)
    replay(old, new)
    compare(old, new, zero, stays)
    deletions(old, new)
