"""A second count of the check and of the two readings, by the supervisor of the run.

Written from plan.md before the numbers of corrected.py were read. Its own loading of the
release, its own map between the two arrays, its own gates and its own match to the published
cases. Shared with corrected.py, and so not checked by this count: slow.bouts, slow.listeners,
slow.beginnings and slow.exposures, which the plan requires of any program, the azimuth of
lander.azel, the corrected calibration of listen.arrays, and the hashes of corrected.check_hashes.

Both readings of a value stored on a gate are counted: "admit" as the runs of the plan, and
"reject" (plan.md, last dated note).

Two side counts follow. The H2 formula of corrected.h2_of on the published tables of T-2038:
that part is no second program, it asks whether the formula gives the page's numbers. And what
became of the bouts that one array finds and the other does not.

    python3 -I -B experiments/slow-listeners-corrected/recount.py DATA > experiments/slow-listeners-corrected/recount.txt

DATA is the folder of 2022.parquet, 2023.parquet and 2024.parquet. Needs numpy and pyarrow.
"""
import csv, gzip, json, sys
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments" / p) for p in ("slow-listeners", "whale-minutes", "adeon", "slow-listeners-corrected")]
import slow, listen, lander

PREFIX = {"2022": "AMAR511", "2023": "AMAR700", "2024": "AMAR370"}
turn = lambda x: (np.asarray(x) + 180) % 360 - 180


def season(data, y, corrected=False, ties="admit"):
    old = {k: np.array(v) for k, v in json.load(open(ROOT / "experiments/slow-listeners/array.json"))[y].items()}
    new = listen.arrays()[y]
    t = pq.read_table(Path(data) / f"{y}.parquet", columns=["recording", "second", "loud", "low", "alike", "x", "y", "up"])
    rec = np.array(t.column("recording").to_pylist())
    col = {c: t.column(c).to_numpy(zero_copy_only=False).astype(float) for c in ("second", "loud", "low", "alike", "x", "y", "up")}
    if ties == "reject":  # a stored 11.8, 0.40 or 0.55 is read as the decimal and fails the strict >
        col["loud"], col["low"], col["alike"] = np.round(col["loud"], 1), np.round(col["low"], 2), np.round(col["alike"], 2)
    v = np.column_stack([col["x"], col["y"], col["up"]])
    if not corrected:
        v = v @ np.linalg.inv(new["T"]).T @ old["T"].T
    up = new["up"] if corrected else old["up"]
    n = np.linalg.norm(v, axis=1)
    ok = (abs(n - 1) < 0.12) & (col["loud"] > 11.8) & (col["alike"] > 0.4)
    az = lander.azel(v[ok] / n[ok][:, None], np.array(up, float))[0]
    rec, sec, loud, low = rec[ok], col["second"][ok], col["loud"][ok], col["low"][ok]
    order = np.lexsort((sec, rec))
    rec, sec, loud, low, az = rec[order], sec[order], loud[order], low[order], az[order]
    cut = np.flatnonzero(rec[1:] != rec[:-1]) + 1
    seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(gzip.open(ROOT / f"experiments/whale-minutes/recordings/{y}.csv.gz", "rt"))}
    R, B, L = {}, {}, {}
    for name in seconds:
        R[f"{PREFIX[y]}.{name}"] = seconds[name]
    for i in np.split(np.arange(len(rec)), cut):
        if len(i) < 5:
            continue
        name = f"{PREFIX[y]}.{rec[i[0]]}"
        b = slow.bouts(sec[i], az[i], loud[i], low[i])
        if not b:
            continue
        B[name] = [dict(begin=round(float(q[0]), 2), end=round(float(q[1]), 2), bearing=float(q[5]), snr=float(q[6]), exact=float(q[0])) for q in b]  # begin as slow.table writes it
        edges = np.arange(0, R[name] + slow.BIN, slow.BIN)
        L[name] = [("listener", float(c), np.histogram(x, edges)[0], np.zeros(0, int)) for c, x in slow.listeners(sec[i], az[i], [q[5] for q in b])]
    return R, B, L


def published(years):
    R, B, L = {}, {}, {}
    for y in years:
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-recordings.csv")):
            R[r["recording"]] = int(r["seconds"])
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-bouts.csv")):
            B.setdefault(r["recording"], []).append(dict(begin=float(r["begin"]), bearing=float(r["bearing"])))
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-listeners.csv")):
            if r["who"] == "listener":
                L.setdefault(r["recording"], []).append(float(r["bearing"]))
    return R, B, L


def found(pub, mine):
    """Published cases found: the beginning within 0.5 s and 4 degrees (greedy, one to one), a listener within 4 degrees.

    The last number counts those whose rebuilt bout is also a beginning of the rebuild, and so a scored case there.
    The 90 s rule runs on the rebuilt bouts, and a bout the rebuild has and the publication lacks can remove one.
    """
    R, B, L = pub
    _, B2, L2 = mine
    pairs = []
    for name, rows in B.items():
        for i, p in enumerate(rows):
            for j, q in enumerate(B2.get(name, [])):
                dt, da = abs(q["exact"] - p["begin"]), abs(float(turn(q["bearing"] - p["bearing"])))  # the match uses the unrounded begin, as the plan says
                if dt <= 0.5 and da <= 4:
                    pairs.append((dt, da, name, p["begin"], q["exact"], i, j))
    used_p, used_q, partner = set(), set(), {}
    for dt, da, name, pb, qb, i, j in sorted(pairs):
        if (name, i) not in used_p and (name, j) not in used_q:
            used_p.add((name, i)); used_q.add((name, j)); partner[(name, i)] = j
    scored = {(name, id(v)) for name, v in slow.beginnings(R, B2, slow.WINDOW)}
    bouts_all = sum(map(len, B.values()))
    cases = hit = begins = kept = 0
    for name, v in slow.beginnings(R, B, slow.WINDOW):
        begins += 1
        i = B[name].index(v)
        for bearing in L.get(name, []):
            cases += 1
            if (name, i) in used_p and any(abs(float(turn(c - bearing))) <= 4 for _, c, _, _ in L2.get(name, [])):
                hit += 1
                kept += (name, id(B2[name][partner[(name, i)]])) in scored
    return len(used_p), bouts_all, begins, cases, hit, kept


def mean_change(mine):
    R, B, L = mine
    e = slow.exposures(R, B, L)
    return len(e), float((e[:, 2] - e[:, 1]).mean()), sum(map(len, B.values())), sum(1 for _ in slow.beginnings(R, B, slow.WINDOW))


def published_h2(years):
    """corrected.h2_of, fed the published bouts and listener strings."""
    import corrected
    results = []
    for y in years:
        seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-recordings.csv"))}
        bouts, heard = {}, {}
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-bouts.csv")):
            bouts.setdefault(r["recording"], []).append((float(r["begin"]), float(r["end"])))
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{y}-listeners.csv")):
            if r["who"] == "listener":
                heard.setdefault(r["recording"], []).append({"bins": [int(ch, 36) for ch in r["clicks_in_5s"]]})
        for name in seconds:
            results.append({"year": y, "name": name, "seconds": seconds[name],
                            "frames": {"published": {"bouts": sorted(bouts.get(name, [])), "listeners": heard.get(name, [])}}})
    return corrected.h2_line("H2", corrected.h2_of(results, "published", years))


def alone(X, Y):
    """Bouts of X with no bout of Y that begins within 0.5 s in the same recording, by what Y has there."""
    total = overlap = apart = empty = 0
    for name, rows in X.items():
        for p in rows:
            total += 1
            peers = Y.get(name, [])
            if any(abs(q["begin"] - p["begin"]) <= 0.5 for q in peers):
                continue
            if any(q["begin"] < p["end"] and p["begin"] < q["end"] for q in peers):
                overlap += 1
            elif peers:
                apart += 1
            else:
                empty += 1
    return total, overlap, apart, empty


if __name__ == "__main__":
    import corrected

    data = sys.argv[1]
    corrected.check_hashes(data)
    print("A second count. Its own loading, map, gates and match to the published cases.")
    print("Shared with corrected.py: slow.bouts, slow.listeners, slow.beginnings, slow.exposures, lander.azel, listen.arrays, the hash check")
    per = {}
    for ties in ("admit", "reject"):
        per[ties] = {frame: {y: season(data, y, frame == "corrected", ties) for y in ("2022", "2023", "2024")} for frame in ("earlier", "corrected")}
        print()
        print(f"A value stored on a gate: {ties}" + (" (the runs of the plan)" if ties == "admit" else " (the other reading, counted afterwards)"))
        for frame in ("earlier", "corrected"):
            for years in (("2022", "2024"), ("2023",)):
                mine = tuple({k: v for y in years for k, v in per[ties][frame][y][s].items()} for s in range(3))
                line = f"{frame} {'+'.join(years)}:"
                if frame == "earlier":
                    fb, nb, begins, cases, hit, kept = found(published(years), mine)
                    line += f" published bouts found {fb} of {nb}, published cases found {hit} of {cases} at {begins} beginnings, {kept} of them scored in the rebuild;"
                n, m, nb2, nbeg = mean_change(mine)
                print(line, f"rebuilt bouts {nb2}, beginnings {nbeg}, cases {n}, mean change {m:+.6f}")
    print()
    print("Rows of the release stored on a gate, beside the two stored values next to it")
    for y in ("2022", "2023", "2024"):
        t = pq.read_table(Path(data) / f"{y}.parquet", columns=["loud", "alike", "low"])
        parts = []
        for name, digits, gate in (("loud", 1, 11.8), ("alike", 2, 0.40), ("low", 2, 0.55)):
            v = np.round(t.column(name).to_numpy(zero_copy_only=False).astype(float), digits)
            step = 10.0 ** -digits
            n = [int((np.abs(v - (gate + k * step)) < step / 10).sum()) for k in (-1, 0, 1)]
            parts.append(f"{name} {gate - step:.{digits}f} / {gate:.{digits}f} / {gate + step:.{digits}f}: {n[0]} / {n[1]} / {n[2]}")
        print(f"{y}: " + "; ".join(parts))
    print()
    print("The H2 formula of corrected.h2_of on the published tables of T-2038. The page has -0.66, p = 0.2029, and -0.85, p = 0.1827")
    for years in (("2022", "2024"), ("2023",)):
        print(f"{'+'.join(years)} published tables: {published_h2(years)}")
    print()
    print("Bouts with no bout under the other array that begins within 0.5 s in the same recording, a value on a gate admitted")
    sums = {}
    for y in ("2022", "2023", "2024"):
        for tag, a, b in (("earlier only", "earlier", "corrected"), ("corrected only", "corrected", "earlier")):
            total, overlap, apart, empty = alone(per["admit"][a][y][1], per["admit"][b][y][1])
            sums[tag] = [u + v for u, v in zip(sums.get(tag, [0, 0, 0, 0]), (total, overlap, apart, empty))]
            print(f"{y} {tag}: {overlap + apart + empty} of {total}; {overlap} overlap a bout there in time, {apart} are beside a bout that does not overlap, {empty} are in a recording with no bout there")
    for tag, (total, overlap, apart, empty) in sums.items():
        print(f"all three seasons {tag}: {overlap + apart + empty} of {total}; {overlap} overlap, {apart} beside, {empty} alone")
