import argparse
import csv
from collections import defaultdict
from pathlib import Path
import runpy

import numpy as np

source = runpy.run_path(str(Path(__file__).with_name("score.py")))


def normalize(data):
    groups = defaultdict(list)
    for k in data:
        groups[k[0][:3], k[3]].append(k)
    z = {}
    for keys in groups.values():
        dep = np.array([k[0] for k in keys])
        depth, radius, angle = np.array([data[k][1:] for k in keys], dtype=float).T
        radius = radius/1000
        angle = np.radians(angle)
        design = np.column_stack([*[1.*(dep == name) for name in dict.fromkeys(dep)],
                                  radius, radius**2, np.cos(angle), np.sin(angle)])
        error = depth-design @ np.linalg.lstsq(design, depth, rcond=None)[0]
        z.update(zip(keys, error/error.std()))
    return z


def panel(data, exact):
    z = normalize(data)
    before = defaultdict(list)
    for k in data:
        if k[3] == 0:
            before[k[:2]].append(k)
    result = {}
    for k, row in data.items():
        if k[3] == 0:
            continue
        own = (*k[:3], 0)
        def peers(angle):
            def apart(a):
                q = data[a][3]
                if exact:
                    return source["separate"](angle, q) >= 150
                return abs((angle-q+180) % 360-180) >= 15
            return [a for a in before[k[:2]] if a[2] != k[2] and apart(a)]
        late = peers(row[3])
        early = peers(data[own][3]) if own in data else []
        r = dict(dep=k[0], file=k[1], B=k[2], line=row[0], y=z[k], own=z.get(own, np.nan))
        for name, ids in (("late", late), ("early", early)):
            r[name] = np.mean([z[a] for a in ids]) if ids else np.nan
            r[name+"_ids"] = " ".join(str(a[2]) for a in ids)
        result[k] = r
    return result


def stack(rows, *keys):
    return np.array([[r[k] for k in keys] for r in rows])


def fit(rows, *keys):
    return np.linalg.lstsq(stack(rows, *keys), stack(rows, "y").ravel(), rcond=None)[0]


def saving(rows, prediction, baseline=0):
    y = stack(rows, "y").ravel()
    return 1-((y-prediction)**2).sum()/((y-baseline)**2).sum()


def stats(rows):
    return len(rows), len({(r["dep"], r["file"][:8]) for r in rows})


def audit(ble, other, exact):
    fitting = [r for r in ble.values() if r["late_ids"]]
    history = [r for r in fitting if np.isfinite(r["own"])]
    one = fit(fitting, "late")
    own = fit(history, "own")
    both = fit(history, "own", "late")
    print("integer tenths" if exact else "parent float", "BLE", len(fitting), len(history))
    print("coefficients", *one, *own, *both)
    all_late = [r for r in other.values() if r["late_ids"]]
    novel = [r for r in all_late if not np.isfinite(r["own"])]
    for label, rows in (("all late", all_late), ("no early B", novel)):
        print(label, *stats(rows), saving(rows, stack(rows, "late") @ one))
    late = [r for r in all_late if np.isfinite(r["own"])]
    print("own", *stats(late), saving(late, stack(late, "own") @ own))
    for label, table in (("BLE", ble), ("SAV/WIL", other)):
        old = {k for k, r in table.items() if np.isfinite(r["own"]) and r["late_ids"]}
        new = {k for k, r in table.items() if r["early_ids"]}
        common = old & new
        changed = sum(table[k]["late_ids"] != table[k]["early_ids"] for k in common)
        print(label, "old new lost gained common changed", len(old), len(new),
              len(old-new), len(new-old), len(common), changed)
        for keys, screen in ((old, "late"), (new, "early"), (common, "late"), (common, "early")):
            group = [table[k] for k in sorted(keys)]
            for r in group:
                r["own_fit"] = r["own"]*own[0]
                r[screen+"_fit"] = r["own"]*both[0]+r[screen]*both[1]
            print(screen, *stats(group), saving(group, stack(group, "own", screen) @ both,
                                               stack(group, "own") @ own))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    data = [source["read"](name) for name in ("escarpment", "elsewhere")]
    tables = [panel(d, False) for d in data]
    audit(*tables, False)
    strict = [panel(d, True) for d in data]
    audit(*strict, True)
    with args.rows.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames="dep file B line y own late late_ids early early_ids own_fit late_fit early_fit".split())
        writer.writeheader()
        for table, checked in zip(tables, strict):
            print("float to exact set changes", [sum(table[k][field] != checked[k][field] for k in table)
                                                for field in ("early_ids", "late_ids")])
            writer.writerows(table.values())


if __name__ == "__main__":
    main()
