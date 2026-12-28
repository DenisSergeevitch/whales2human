"""Rebuild #2986's recorder-day screen with and without each recording and its future."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "whale-minutes"
LABEL = {"sperm": "S", "other": "O", "": "U"}
CLOCKS = "DXPF"


def records(name):
    path = ROOT / name
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def check_inputs():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Version mismatch in {name}")


def label(rows, rate):
    """Rows are (has pulses, low). Match whale-minutes/days.py, before display rounding."""
    if not rows or rate != 16000:
        return "U"
    if 20 * sum(p for p, _ in rows) >= 3 * len(rows):
        return "S"
    if len(rows) >= 4 and median(low for _, low in rows) < 0.68:
        return "O"
    return "U"


def prefix(files, end, start, guard=1, age=0, other_hour=False):
    return [r for t in files if end[t] + timedelta(seconds=guard) <= start
            and (start - t).total_seconds() >= age and (not other_hour or t.hour != start.hour)
            for r in files[t]]


def screens(files, end, start, rate):
    """Use only one recorder-day. Keys are UTC datetimes. end is nominal start + seconds."""
    previous = prefix(files, end, start)
    elsewhere = [r for t in files if t != start for r in files[t]]
    focal = files[start]
    labels = [label(rows, rate) for rows in (elsewhere + focal, elsewhere, previous, previous + focal)]
    return dict(zip(CLOCKS, labels)), len(previous)


def dt(stamp):
    return datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")


def pace(rows, fit):
    def value(x):
        return float(x or "nan")

    intervals = [value(r["interval"]) for r in rows if value(fit) >= 70
                 and 0.5 <= value(r["uneven"]) < 10 and value(r["steady"]) >= 60
                 and value(r["interval"]) > 0]
    if len(intervals) >= 2:
        return 1000 * (max(intervals) - min(intervals))


def audit():
    check_inputs()
    published = {(r["recorder"], r["day"]): r for r in records("days.csv")}
    cases = []
    for info in records("recorders.csv"):
        name, rate = info["recorder"], int(info["samples_per_s"])
        meta = {r["recording"]: r for r in records(f"recordings/{name}.csv.gz")}
        days = defaultdict(lambda: defaultdict(list))
        for r in records(f"whales/{name}.csv.gz"):
            days[r["recording"][:8]][r["recording"]].append(r)
        for day, tracks in sorted(days.items()):
            base = published.pop((name, day))
            files = {dt(k): [(bool(r["pulses"]), float(r["low"])) for r in rows] for k, rows in tracks.items()}
            end = {dt(k): dt(k) + timedelta(seconds=float(meta[k]["seconds"])) for k in tracks}
            all_rows = [r for group in files.values() for r in group]
            n, p = len(all_rows), sum(x for x, _ in all_rows)
            expected = tuple(int(base[k]) for k in ("recordings", "whales", "with_pulses"))
            if (len(files), n, p) != expected or label(all_rows, rate) != LABEL[base["kind"]]:
                raise ValueError(f"Cannot reproduce {name} {day}")
            for stamp, rows in sorted(tracks.items()):
                t = dt(stamp)
                a, n_past = screens(files, end, t, rate)
                marks_past = sum(x for x, _ in prefix(files, end, t))
                checks = {}
                for suffix, options in (("60", {"guard": 60}), ("20", {"age": 1200}),
                                        ("H", {"age": 1200, "other_hour": True})):
                    subset = prefix(files, end, t, **options)
                    checks["P"+suffix], checks["past"+suffix] = label(subset, rate), len(subset)
                # Change an observed flag, rebuild and test both outside screens.
                flag, low = files[t][0]
                altered = {**files, t: [(not flag, low), *files[t][1:]]}
                c, _ = screens(altered, end, t, rate)
                if (a["X"], a["P"]) != (c["X"], c["P"]) or (
                    rate == 8000 and set(a.values()) | {checks[k] for k in ("P60", "P20", "PH")} != {"U"}
                ):
                    raise ValueError(f"Control failed for {name} {stamp}")
                # The S threshold sees only counts, so every erasure (or addition) has the same effect.
                marks = sum(x for x, _ in files[t])
                erase = rate == 16000 and marks > 0 and 20 * (p-1) < 3*n <= 20*p
                add = rate == 16000 and marks < len(rows) and 20*p < 3*n <= 20*(p+1)
                cases.append(dict(recorder=name, day=day, recording=stamp, place=info["place"],
                                  tracks=len(rows), rate=rate, past=n_past, **a,
                                  **checks, marked_past=marks_past, marked_here=marks,
                                  total=n, marked_total=p, erase=erase, add=add,
                                  spread_ms=pace(rows, meta[stamp]["fit"])))
    if published:
        raise ValueError("Missing recorder-days")
    return cases


def count(cases):
    return f"{len(cases)}/{len({(r['recorder'], r['day']) for r in cases})}/{sum(r['tracks'] for r in cases)}"


def primary(cases, minimum=1, suffix=""):
    eligible = [r for r in cases if r["D"] == "S" and r["past"+suffix] >= minimum]
    lost = [r for r in eligible if r["P"+suffix] != "S"]
    print(f"past{suffix} >= {minimum}: {count(lost)} lost of {count(eligible)}")
    return eligible, lost


def report(cases):
    print("Counts are recordings/recorder-days/tracks. D whole day, X without file, P past, F past + file")
    print("All", count(cases), "8 kHz", count([r for r in cases if r["rate"] == 8000]))
    eligible, lost = primary(cases)
    print("Losses by X,F labels", sorted(Counter((r["X"], r["F"]) for r in lost).items()))
    for x in (True, False):
        for f in (True, False):
            subset = [r for r in lost if (r["X"] == "S") == x and (r["F"] == "S") == f]
            print(f"  X admits {x}, F admits {f}:", count(subset))
    primary(cases, 4)
    for suffix in ("60", "20", "H"):
        primary(cases, suffix=suffix)
        print("Changed from P", count([r for r in cases if r["P"+suffix] != r["P"]]))
    for key in ("place", "day"):
        all_n = Counter(r[key] for r in eligible)
        lost_n = Counter(r[key] for r in lost)
        rates = []
        for group in sorted({r[key] for r in cases}):
            n, k = all_n[group], lost_n[group]
            if key == "place":
                print(f"  {group}: {k}/{n}")
            if n < len(eligible):
                rates.append((len(lost)-k)/(len(eligible)-n))
        if rates:
            print(f"Leave out each {key}: {min(rates):.3%} to {max(rates):.3%}")
    for label_name, rows in [("all", cases), ("no earlier tracks", [r for r in cases if not r["past"]])]:
        print(label_name, count(rows))
        for col in "XPF":
            print(" D to", col, "columns S O U")
            for src in "SOU":
                print(" ", src, *(count([r for r in rows if r["D"] == src and r[col] == dst]) for dst in "SOU"))
    for col in "XPF":
        for gate in ("S", "SU"):
            out = [r for r in cases if r["D"] in gate and r[col] not in gate]
            added = [r for r in cases if r["D"] not in gate and r[col] in gate]
            print(f"D to {col} with {gate}: lost {count(out)} added {count(added)}")
    for op in ("erase", "add"):
        print("One flag can", op, count([r for r in cases if r[op]]))
    print("After scoring: exclude days that have no other file for X")
    multi = [r for r in cases if r["total"] > r["tracks"] and r["D"] == "S"]
    print("Losses in X", count([r for r in multi if r["X"] != "S"]), "of", count(multi))
    print("After scoring: examples (recorder stamp D X P F, then P, focal and total pulses/tracks)")
    for r in cases:
        if (r["recorder"], r["recording"]) in {("BLE2019-705", "20200428T031956Z"),
                                              ("AE22023-705", "20230731T190128Z")}:
            print(r["recorder"], r["recording"], *(r[k] for k in CLOCKS),
                  *(f"{r[k]}/{r[v]}" for k, v in (("marked_past", "past"), ("marked_here", "tracks"),
                                                   ("marked_total", "total"))))
    paced = [r for r in cases if r["spread_ms"] is not None]
    print("At least two qualifying intervals", count(paced))
    for gate in ("S", "SU"):
        for col in CLOCKS:
            chosen = [r for r in paced if r[col] in gate]
            value = median(r["spread_ms"] for r in chosen) if chosen else float("nan")
            print(f"{gate:2} {col}: {count(chosen)} median spread {value:.2f} ms")


if __name__ == "__main__":
    data = audit()
    if sys.argv[1:] in (["--csv"], ["--history"]):
        columns = list(data[0]) if sys.argv[1] == "--csv" else (
            "recorder day recording P past marked_past P60 past60 P20 past20 PH pastH".split()
        )
        writer = csv.DictWriter(sys.stdout, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    else:
        report(data)
