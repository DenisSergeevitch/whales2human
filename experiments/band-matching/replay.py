"""Audit the same focal entries with two control rules. Python 3.10+, standard library."""
import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import mean

TABLE = "dswp-2014-2016-retagged-maor-2025.csv"
HASH = {
    TABLE: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60",
    "codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
    "rows.csv": "34618fc5424c305d8955766a72858dad1aeb5e68e007b226199b73f23f8e6a74",
}
# Release times from experiments/dive.py. Missing release flags remain uncertain.
RELEASE = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
           "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}


def lines(path):
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    if path.name == "rows.csv":
        raw = raw.decode("utf-8-sig").strip().encode()
    if hashlib.sha256(raw).hexdigest() != HASH[path.name]:
        raise ValueError(f"Different release of {path.name}")
    return raw.decode("utf-8-sig").splitlines()


def spectra(folder):
    stream = csv.reader(lines(folder / "clickspec.csv"))
    hz = list(map(float, next(stream)[2:]))
    assert hz == [i * 234.375 for i in range(257)]
    bands = [[j for j, f in enumerate(hz) if lo <= f <= hi]
             for lo, hi in [(1000, 17500), (18000, 26500)]]
    levels = defaultdict(dict)
    for key, j, *bins in stream:
        assert int(j) not in levels[key]
        levels[key][int(j)] = tuple(10 * math.log10(math.fsum(float(bins[z]) for z in band))
                                    for band in bands)
    assert sum(map(len, levels.values())) == 7168
    return {key: [v[j] for j in range(1, len(v) + 1)] for key, v in levels.items()}


def load(folder, audit, pairs):
    src = dict(enumerate(csv.DictReader(lines(folder / TABLE)), 2))
    metadata = {r["codanum"]: r for r in csv.DictReader(lines(folder / "codamd.csv"))}
    power = spectra(folder)
    assert len(metadata) == 1375 and power.keys() == metadata.keys()
    flagged = {int(r["line"]) for r in csv.DictReader(lines(audit))}
    assert len(flagged) == 76
    disputed = {52, 129, 2188, 2475}
    for r in csv.DictReader(lines(pairs)):
        if r["table"] == "S19A":
            ids = int(r["line"]), int(r["other_line"])
            if all(float(src[i]["Focal"] or -1) == 1 for i in ids):
                disputed.update(ids)
    blocks = defaultdict(list)
    by_id = {}
    veto = flagged | disputed
    for i, r in src.items():
        tag, start = r["Tag"], float(r["TsTo"])
        gaps = [float(r[f"ICI{j}"] or 0) for j in range(1, min(41, int(r["nClicks"])))]
        end = start + max(sum(gaps), float(r["Duration"]))
        risk = (end >= RELEASE.get(tag, math.inf) - 30 or
                (tag == "sw078c" and end >= 16346) or (tag == "sw091a" and start < 6432 <= end))
        focal, voice = float(r["Focal"] or -1), int(r["Whale"])
        valid = (i not in veto and not risk and focal in (0, 1)
                 and voice > 0 and (voice == 1) == bool(focal)
                 and 2 <= len(gaps) <= 11 and min(gaps) >= .015)
        d, m, y = r["Date"].replace("מרץ", "03").replace("מאי", "05").split("-")
        block = tag, r["REC"], r["Bout"]
        call = dict(i=i, block=block, day=f"{int(y):04}-{int(m):02}-{int(d):02}",
                    start=start, end=end, voice=voice, valid=valid, gaps=gaps,
                    t=[start + x for x in accumulate(gaps, initial=0)],
                    kind=r["guy_coda_type"], name=r["Name"])
        # Keep rejected marks in the sequence. Never jump over a vetoed row.
        blocks[block].append(call)
        by_id[r["codaNUM2018"]] = call
    kept = 0
    for key, m in metadata.items():
        a = by_id.get(key)
        if not a or not a["valid"] or a["voice"] != 1 or m["focal"] != "True":
            continue
        r = src[a["i"]]
        if (len(power[key]) != int(r["nClicks"]) or not m["whale"]
                or m["whale"].strip().upper() != a["name"].strip().upper()
                or r["IDN"] in ("", "0", "9999") or not a["kind"] or a["kind"] != m["codatype"]
                or "NOISE" in a["kind"].upper() or abs(float(r["Duration"]) - float(m["Duration"])) > .001):
            continue
        a["power"] = power[key]
        kept += 1
    assert kept == 1065
    return blocks


def eligible(blocks, counts):
    entries, controls = [], defaultdict(list)
    for block, seq in blocks.items():
        seq.sort(key=lambda a: (a["start"], a["i"]))
        for j, a in enumerate(seq):
            if "power" not in a:
                continue
            if j + 1 == len(seq) or any(p["end"] >= a["start"] for p in seq[:j]):
                counts["earlier overlap or edge"] += 1
                continue
            b = seq[j + 1]
            copied = (len(a["t"]) == len(b["t"])
                      and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) <= .002000001)
            if (not b["valid"] or copied or not .1 <= b["start"] - a["start"] <= 4
                    or (block[0] == "sw091a" and a["start"] < 6432 <= b["end"])):
                counts["next veto"] += 1
                continue
            if min(abs(x - y) for x in a["t"] for y in b["t"]) <= .010:
                counts["close marks"] += 1
                continue
            if j + 2 < len(seq) and seq[j + 2]["start"] <= a["t"][-1] + .010:
                counts["third train"] += 1
                continue
            key = block, a["day"], a["name"], a["kind"], len(a["t"])
            if b["start"] > a["t"][-1]:
                controls[key].append(a)
                counts["potential control"] += 1
            elif b["voice"] != 1:
                entries.append((key, a, b))
            else:
                counts["self overlap"] += 1
    return entries, controls

def contrast(a, peers, k, h):
    def change(row):
        lo, hi = row["power"][k]
        x, y = row["power"][h]
        return abs((y - x) - (hi - lo))

    observed = change(a)
    baseline = mean(change(p) for p in peers)
    return dict(controls=[p["i"] for p in peers], observed=observed,
                baseline=baseline, excess=observed - baseline)


def match(entries, controls, counts):
    matches = []
    for key, a, b in entries:
        k = max(j for j, t in enumerate(a["t"]) if t < b["start"])
        h = next((j for j, t in enumerate(a["t"]) if t >= b["start"] + .050), None)
        if h is None:
            counts["no later mark"] += 1
            continue
        elapsed = b["start"] - a["t"][k]
        ranked = []
        for p in controls[key]:
            if p["gaps"][k] <= elapsed:
                continue
            if (a["block"][0] == "sw091a" and min(p["start"], a["start"]) < 6432
                    <= max(p["t"][-1], a["t"][-1])):
                continue
            pace = mean(abs(math.log(a["gaps"][j] / p["gaps"][j])) for j in range(k)) if k else 0
            rank = pace + abs(p["start"] - a["start"]) / 300
            distance = max(abs(x - y) for x, y in zip(a["power"][k], p["power"][k]))
            ranked.append((rank, p["i"], distance, p))
        if not ranked:
            counts["no control"] += 1
            continue
        ranked.sort()
        regular = [p for _, _, _, p in ranked][:3]
        close = [p for _, _, distance, p in ranked if distance <= 3][:3]
        case = dict(i=a["i"], day=a["day"], k=k+1, h=h+1, b=b["i"],
                    regular=contrast(a, regular, k, h))
        if close:
            case["level"] = contrast(a, close, k, h)
        counts["matched"] += 1
        matches.append(case)
    return matches


def daily(cases):
    groups = defaultdict(list)
    for a in cases:
        groups[a["day"]].append(a)
    return dict(sorted(groups.items()))


def average(cases, rule, field="excess"):
    return mean(a[rule][field] for a in cases)


def report(matches):
    days = daily(matches)
    actual, alt = [mean(average(v, "regular", field) for v in days.values())
                   for field in ("observed", "baseline")]
    gains = [average(v, "regular") for v in days.values()]
    print(f"All {len(matches)} cases, {len(days)} dates: {actual:.4f} vs {alt:.4f} dB, "
          f"{sum(x > 0 for x in gains)} positive dates")
    common = [a for a in matches if "level" in a]
    by_day = daily(common)
    table = {d: (average(g, "regular"), average(g, "level")) for d, g in by_day.items()}
    plain, strict = map(mean, zip(*table.values()))
    print(f"Same {len(common)} cases, {len(table)} dates: {plain:+.4f} vs {strict:+.4f}")
    print("Date         n   regular    level    omit regular    omit level")
    for d, (x, y) in table.items():
        others = [v for k, v in table.items() if k != d]
        u, v = map(mean, zip(*others))
        print(f"{d}  {len(by_day[d]):3}  {x:+8.4f}  {y:+8.4f}  {u:+13.4f}  {v:+12.4f}")
    pooled = [average(common, key) for key in ("regular", "level")]
    print(f"By call: {pooled[0]:+.4f} vs {pooled[1]:+.4f}")
    d = max(table, key=lambda day: abs(table[day][1] - table[day][0]))
    delta = (table[d][1] - table[d][0]) / len(table)
    print(f"Switch only {d}: {plain + delta:+.4f}, switch all others: {strict - delta:+.4f}")
    print(f"Contribution {delta:+.4f} dB of {strict - plain:+.4f} dB")
    assert (len(matches), len(days), len(common), len(table)) == (101, 10, 59, 9)
    assert round(plain, 4) == .4134 and round(strict, 4) == -.4559


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory with the three source CSVs")
    parser.add_argument("audit", type=Path, help="pinned rows.csv from #4592")
    parser.add_argument("--private", type=Path, help="optional new local JSON file of selected pairs")
    args = parser.parse_args()
    pairs = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
    counts = Counter()
    entries, controls = eligible(load(args.folder, args.audit, pairs), counts)
    matches = match(entries, controls, counts)
    assert sum(counts.values()) == 1065
    print(dict(counts))
    report(matches)
    if args.private:
        with args.private.open("x", encoding="utf-8") as f:
            json.dump(matches, f, indent=2)
