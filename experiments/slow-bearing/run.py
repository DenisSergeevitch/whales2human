"""Time-resolved reanalysis of the AEON slow-bout measurements. See plan.md."""
import csv
import gzip
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "slow-listeners"
TRACKS = {"AMAR511": "sides-tracks.csv.gz", "AMAR700": "tracks.csv.gz", "AMAR370": "last-tracks.csv.gz"}
YEARS = (2022, 2023, 2024)


def verify(folder):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (folder if name.endswith(".gz") else SOURCE) / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"Changed input: {name}")


def records(kind):
    for year in YEARS:
        with (SOURCE / f"{year}-{kind}.csv").open() as stream:
            for line, r in enumerate(csv.DictReader(stream), 2):
                yield year, line, r


def day(key):
    d = key.split(".")[1][:8]
    return date(int(d[:4]), int(d[4:6]), int(d[6:]))


def week(key):
    return (day(key) - date(1970, 1, 1)).days // 7


def gap(a, b):
    return (a - b + 18000) % 36000 - 18000


def units(x):
    return round(float(x) * 100)


def positions(folder):
    data = defaultdict(lambda: defaultdict(dict))
    for instrument, name in TRACKS.items():
        with gzip.open(folder / name, "rt") as stream:
            for r in csv.DictReader(stream):
                key = r["recording"]
                if r["tilt"] == "0" and key.startswith(instrument + "."):
                    track = data[key][int(r["whale"])]
                    t = int(r["second"])
                    assert t not in track
                    track[t] = units(r["bearing"])
    return data


def recount(bouts, data):
    """T-2038 used minute keys. Verify they are unique before joining by exact file."""
    by_minute = {k.split('.')[1][:13]: k for k in bouts}
    assert len(by_minute) == len(bouts)
    pairs = defaultdict(list)
    available = {k: set(data[k]) for k in bouts}
    missing = 0
    for year, _, r in records("drifts"):
        k = r["recording"]
        if k.split('.')[1][:13] not in by_minute:
            continue
        assert by_minute[k.split('.')[1][:13]] == k
        f, l = int(r["begin"]), int(r["end"])
        bearing = units(r["bearing"])
        matches = []
        for idx in available[k]:
            v = data[k][idx]
            if (min(v), max(v)) == (f, l):
                matches.append((abs(gap(sum(v.values()) / len(v), bearing)), idx))
        if matches and min(matches)[0] <= 6 + 1e-8:  # 0.06 degrees plus floating-point tolerance
            available[k].remove(min(matches)[1])
        else:
            missing += 1
            print("Unmatched drift", k, f, l, bearing)
        for _, a in bouts[k]:
            delta = gap(units(a["bearing"]), bearing)
            if 1500 <= abs(delta) <= 16500:
                t = float(a["begin"])
                support = ("before" if l+30 <= t else "after" if f-30 >= t else
                           "both" if f+30 <= t <= l-30 else "partial")
                z = float(r["z"])
                pairs[year == 2023].append((k, z if delta > 0 else -z, abs(z), support))
    print("Unmatched drifts and tracks in bout files", missing, sum(map(len, available.values())))
    for dev, group in pairs.items():
        print("Parent", "2023" if dev else "2022+2024", "pairs/files/weeks",
              len(group), len({x[0] for x in group}),
              len({week(x[0]) for x in group}), "score", round(sum(x[1] for x in group) / sum(x[2] for x in group), 6),
              Counter(x[3] for x in group))


def measure(track, caller, t, guard=False, end=None):
    """Hundredths of a second and degree. Strictly bracketing 60 s windows."""
    p = ((t - 1) // 3000 - 1) * 30
    q = ((t if end is None else end) // 3000 + 2) * 30
    anchor = p - 90 if guard else p
    if not {anchor, p-30, p} <= track.keys():
        return {"reason": "no_pre"}
    delta = gap(caller, track[anchor])
    if not 1500 <= abs(delta) <= 16500:
        return {"reason": "angle"}
    scale = 0.02 if delta > 0 else -0.02
    row = dict(p=p, q=q, side=1 if delta > 0 else -1, pre=round(scale * gap(track[p], track[p-30]), 2))
    if not {q, q+30} <= track.keys():
        return dict(row, reason="no_post")
    post = round(scale * gap(track[q+30], track[q]), 2)
    return dict(row, reason="scored", post=post, change=round(post - row["pre"], 2))


def displaced(track, caller, t, onsets, guard):
    values = []
    for shift in range(t % 3000, max(track) * 100, 3000):
        if any(abs(shift - other) < 9000 for other in onsets):
            continue
        x = measure(track, caller, shift, guard)
        if "change" in x:
            values.append(x["change"])
    return values


def ledger(bouts, data, guard=False):
    for k, events in bouts.items():
        times = [units(a["begin"]) for _, a in events]
        for line, a in events:
            t, caller = units(a["begin"]), units(a["bearing"])
            for idx, track in data[k].items():
                m = measure(track, caller, t, guard)
                row = dict(recording=k, date=day(k), week=week(k), bout_line=line, track=idx,
                           separate=guard, single=len(events) == 1,
                           clear=int(a["clicks"]) >= 7 and float(a["scatter"]) < .05, **m)
                if "change" in row:
                    v = displaced(track, caller, t, times, guard)
                    row["n_shifts"] = len(v)
                    if v:
                        row["control"] = sum(v) / len(v)
                        row["difference"] = row["change"] - row["control"]
                    if not guard:
                        for label, point in [("early", t-500), ("late", t+500), ("end", t)]:
                            alt = measure(track, caller, point, end=units(a["end"]) if label == "end" else None)
                            if "change" in alt:
                                row[label] = alt["change"]
                yield row


def grouped(rows, field):
    # Equal weights at every step. All three seasons are at the same station.
    files, days, weeks = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        files[r["recording"]].append(r[field])
    for k, values in files.items():
        days[week(k), day(k)].append(np.mean(values))
    for (w, d), values in sorted(days.items()):
        weeks[w].append(np.mean(values))
    return np.array([np.mean(v) for v in weeks.values()])


def show(name, rows, field="change"):
    if not rows:
        print(name, "no cases")
        return
    v = grouped(rows, field)
    draw = np.random.default_rng(2038).choice(v, size=(10000, len(v)))
    lo, hi = np.percentile(draw.mean(axis=1), [2.5, 97.5])
    print(f"{name:24} {len(rows):3} pairs {len(v):2} weeks {v.mean():+.6f} [{lo:+.6f},{hi:+.6f}]")
    return v


def report(rows):
    print("Pair funnel", Counter(r["reason"] for r in rows))
    valid = [r for r in rows if "change" in r]
    if not valid:
        return
    print("Bouts, tracks, files, dates", len({(r['recording'], r['bout_line']) for r in valid}),
          len({(r['recording'], r['track']) for r in valid}), len({r['recording'] for r in valid}),
          len({r['date'] for r in valid}))
    keys = sorted(f"{r['recording']},{r['bout_line']},{r['track']}\n" for r in valid)
    print("Key SHA256", hashlib.sha256("".join(keys).encode()).hexdigest())
    print("Increase, tie, decrease", *(sum(np.sign(r["change"]) == sign for r in valid) for sign in [1,0,-1]))
    print("No follow-up by caller side", Counter(r["side"] for r in rows if r["reason"] == "no_post"))
    print("Follow-up by caller side", Counter(r["side"] for r in valid))
    show("pre", valid, "pre")
    show("post", valid, "post")
    v = show("change", valid)
    paired = [r for r in valid if "control" in r]
    print("Shift count", sum(r["n_shifts"] for r in valid))
    show("paired real", paired)
    show("paired displaced", paired, "control")
    show("paired difference", paired, "difference")
    if rows[0]["separate"]:
        return
    if len(v) > 1:
        omitted = (v.sum()-v)/(len(v)-1)
        print(f"Drop one week {omitted.min():+.6f} to {omitted.max():+.6f}")
    for machine in TRACKS:
        show(machine, [r for r in valid if r["recording"].startswith(machine)])
        show("omit " + machine, [r for r in valid if not r["recording"].startswith(machine)])
    for key in ["single", "clear"]:
        show(key, [r for r in valid if r[key]])
    for key in ["early", "late", "end"]:
        kept = [r for r in valid if key in r]
        show(key+" original", kept)
        show(key+" shifted", kept, key)
        print("Lost, sign reversals, changed values", len(valid)-len(kept),
              sum(r[key]*r["change"] < 0 for r in kept), sum(r[key] != r["change"] for r in kept))
    for d in sorted({r["date"] for r in valid}):
        subset = [r for r in valid if r["date"] == d]
        print(d, len(subset), f'{grouped(subset, "change").mean():+.5f}')


def edge_check(bouts, data, lengths):
    # Post-score check. far.one scans to at least 300 s even for shorter files.
    # lander.detect has a noise entry for the last, possibly partial second.
    trimmed = {k: {i: {s: b for s, b in track.items() if 30 <= s <= lengths[k]-31}
                   for i, track in data[k].items()} for k in bouts}
    print("Post-score: only complete windows")
    for guard in [False, True]:
        rows = [r for r in ledger(bouts, trimmed, guard) if "change" in r]
        show("separate" if guard else "primary", rows)
        show("paired difference", [r for r in rows if "difference" in r], "difference")


def main(folder, output):
    verify(folder)
    data = positions(folder)
    lengths = {r["recording"]: int(r["seconds"]) for _, _, r in records("recordings")}
    bouts = defaultdict(list)
    for _, line, r in records("bouts"):
        k = r["recording"]
        assert 0 <= float(r["begin"]) <= float(r["end"]) <= lengths[k]
        bouts[k].append((line, r))
    print("Bouts, files, dates", sum(map(len, bouts.values())), len(bouts), len(set(map(day, bouts))))
    print("Bouts without tracks", sum(len(b) for k, b in bouts.items() if not data[k]))
    print("Tracks in bout files", sum(len(data[k]) for k in bouts))
    recount(bouts, data)
    rows = []
    for guard in [False, True]:
        print("Separate side window", guard)
        part = list(ledger(bouts, data, guard))
        report(part)
        rows.extend(part)
    # Post-score audit of the separate-window result on common pairs.
    scored = [{(r["recording"], r["bout_line"], r["track"]): r for r in rows
               if r["separate"] == g and "change" in r} for g in (False, True)]
    base, earlier = scored
    common = base.keys() & earlier.keys()
    print("Common pairs, changed sides, changed scores", len(common),
          sum(base[k]["side"] != earlier[k]["side"] for k in common),
          sum(base[k]["change"] != earlier[k]["change"] for k in common))
    show("Original on common pairs", [r for k, r in base.items() if k in common])
    edge_check(bouts, data, lengths)
    if output.resolve().is_relative_to(HERE.parents[1]):
        raise SystemExit("Choose a ledger path outside the repository.")
    with output.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
