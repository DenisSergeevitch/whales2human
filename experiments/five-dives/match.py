"""Search May 2016 tag dives using only timing, then look up clocks and photographs."""

import argparse
import csv
from collections import defaultdict
from datetime import datetime, timedelta
import hashlib
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import numpy as np

EXPERIMENTS = Path(__file__).resolve().parents[1]
PINS = {
    "IPI_dataset.xlsx": "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e",
    "Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx":
        "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
    "clall.txt": "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2",
    "dives.csv": "0b0cc639d2a9dccf965b1536e9c64f4a338645a966128b54476b2ae7e0f00e6a",
    "deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
}
# Camera-time origins and likely wearers from T-2858. No name for 133b.
CAMERA = {"sw16_133a": (datetime(2016, 5, 12, 9, 46, 55), "5987"),
          "sw16_134a": (datetime(2016, 5, 13, 12, 0, 46), "5981")}


def checked(path):
    if path.suffix == ".csv":
        digest = hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n"))
    else:
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256")
    if digest.hexdigest() != PINS[path.name]:
        raise ValueError(f"different release: {path.name}")
    return path


def rows(path):
    """Like T-2547 recount.py, read stored cells only. Pool sheets by file name."""
    with ZipFile(checked(path)) as z:
        strings = ["".join(t.text or "" for t in s.iterfind(".//{*}t"))
                   for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        for name in z.namelist():
            if not re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name):
                continue
            with z.open(name) as sheet:
                for _, row in ET.iterparse(sheet):
                    if not row.tag.endswith("}row"):
                        continue
                    cells = {}
                    for cell in row:
                        value = cell.findtext("{*}v")
                        if value:
                            col = cell.get("r").rstrip("0123456789")
                            cells[col] = strings[int(value)] if cell.get("t") == "s" else value
                    yield name, cells
                    row.clear()


def start(name):
    stamp = re.search(r"_(20\d{6})_(\d{6})", name)
    if stamp:
        return datetime.strptime("".join(stamp.groups()), "%Y%m%d%H%M%S")
    stamp = re.search(r"_(\d{12})$", name)
    if not stamp:
        raise ValueError("missing recording time")
    return datetime.strptime("20" + stamp[1], "%Y%m%d%H%M%S")


def boat_files(root, systematic=False):
    names, times, extra = set(), defaultdict(list), defaultdict(list)
    for sheet, row in rows(root / "S120/IPI_dataset.xlsx"):
        if row.get("A") != "2016":
            continue
        file, kind = row["D"].strip(), row.get("B", "")
        if kind.startswith("1"):
            names.add((sheet, file))
            target = times[file]
        elif kind == "systematic recordings":
            target = extra[file]
        else:
            raise ValueError("unknown recording type")
        t = float(row.get("E", "nan"))
        if math.isfinite(t) and t >= 0:
            target.append(t)
    dates = {f: start(f) for _, f in names}
    print("2016 sheet-files, distinct first-click names:", len(names), len(dates))
    days = {day.date() for day, _ in CAMERA.values()}
    others = {}
    extra_only = extra.keys() - dates.keys()
    for name in extra_only:
        try:
            others[name] = start(name)
        except ValueError:
            continue
    print("2016 names, undated extra names, extra names on the two dates:",
          len(extra.keys() | dates.keys()), len(extra_only) - len(others),
          sum(t.date() in days for t in others.values()))
    if systematic:
        dates, times = others, extra
    for f in sorted(dates, key=lambda f: (dates[f], f)):
        if dates[f].date() in days:
            yield dates[f], sorted(times[f])


def photographs(root):
    records = rows(root / "S1645B/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx")
    columns = {v: k for k, v in next(records)[1].items()}
    for _, row in records:
        if "F" in row.get(columns["Part"], "").upper():
            dt = datetime(1899, 12, 30) + timedelta(milliseconds=round(
                float(row[columns["DateTime"]]) * 86400000))
            yield dt, row.get(columns["IDN"], ""), row.get(columns["Adults"], "")


def photo_name(photos, dt, first):
    near = [(time, who, n) for time, who, n in photos
            if time.date() == dt.date() and abs((time - dt).total_seconds()) <= 240]
    ids = {who for _, who, _ in near}
    if not near:
        return "no-photo"
    if len(ids) != 1 or not next(iter(ids)).isdigit():
        return "ambiguous"
    if any(n != "1" for _, _, n in near):
        return "group"
    gap = (dt - max(time for time, _, _ in near)).total_seconds() + first
    return ids.pop() if 30 <= gap <= 420 else "lag"


def tag_dives(root):
    by_tag = {"sw16_133a": [], "sw16_134ad": []}
    with checked(root / "S429C/clall.txt").open() as f:
        next(f)
        for line in f:
            if "sw16_13" in line:
                _, t, label, _ = line.split()
                if label.strip('"') in by_tag:
                    by_tag[label.strip('"')].append(float(t))
    with checked(EXPERIMENTS / "behaviour-labels/deployments.csv").open() as f:
        off = {r["tag"]: int(r["off_whale_s"]) for r in csv.DictReader(f)}
    with checked(EXPERIMENTS / "labels-use/dives.csv").open() as f:
        rows = list(csv.DictReader(f))
    for tag in ("sw16_133a", "sw16_133b", "sw16_134a"):
        dives = [r for r in rows if r["tag"] == tag]
        deep = [(int(r["start_s"]), int(r["end_s"])) for r in dives if int(r["max_depth_m"]) >= 200]
        print(tag, "intervals, deep, ending before removal:", len(dives), len(deep),
              sum(b < off[tag] for a, b in deep))
        if tag not in CAMERA:
            continue
        series = np.asarray(by_tag[tag + "d" if tag == "sw16_134a" else tag])
        for a, b in deep:
            yield (tag, a), series[(series >= a) & (series < min(b, a + 600))]


def train(values, boat=False):
    raw = np.unique(values)
    if boat and len(raw):
        raw = raw[raw <= raw[0] + 180]
    ms = np.rint(raw * 1000).astype(np.int64)
    keep = []
    for i, t in enumerate(ms):
        if not keep or t - ms[keep[-1]] >= 150:
            keep.append(i)
    t = ms[keep]
    return t, raw[keep], np.array(keep)


def eligible(train):
    t = train[0]
    return len(t) >= 20 and t[-1] - t[0] >= 20000


def ticks(ms, step=0):
    # One tick = 5 ms. Step k multiplies the boat times by (4000 + k)/4000.
    return np.rint((ms * (4000 + step)) / 20000).astype(np.int64)


def fit(boat, tag):
    """All offsets in parallel. Each mark can have at most one partner."""
    last, pad = 600 * 200, 6  # 600 s in 5 ms ticks, padded for ±30 ms
    best = {}
    for step in sorted(range(-16, 17), key=lambda k: (abs(k), k)):
        diff = (tag[:, None] - ticks(boat, step)).ravel()
        # Index pad represents offset zero. The window counts both endpoints.
        diff = diff[(diff >= -pad) & (diff <= last + pad)]
        hist = np.bincount(diff + pad, minlength=last + 2 * pad + 1)
        prefix = np.empty(len(hist) + 1, dtype=np.int32)
        prefix[0] = 0
        np.cumsum(hist, out=prefix[1:])
        for mode, radius in (("main", 6), ("tight", 3)):
            lo, hi = pad - radius, pad + radius + 1
            scores = prefix[hi:hi + last + 1] - prefix[lo:lo + last + 1]
            offset = int(scores.argmax())
            count = int(scores[offset])
            if mode not in best or count > best[mode][0]:
                best[mode] = (count, step, offset)
        if step == 0:
            best["fixed"] = best["main"]
    return best


def runs(boat, tag, start_s, choice, radius):
    n, k, offset = choice
    b, br, bi = boat
    t, tr, ti = tag
    err = ticks(b - b[0], k)[:, None] + offset - ticks(t - start_s * 1000)
    i, j = np.where(abs(err) <= radius)
    if len(i) != n or len(set(i)) != n or len(set(j)) != n:
        raise ValueError("lag count differs from one-to-one pairs")

    def longest(good):
        return int(max(np.diff(np.r_[-1, np.flatnonzero(~good), n - 1])))

    def inside(gap, unit):
        return (gap >= 0.25 * unit) & (gap <= 1.5 * unit)

    adjacent = (np.diff(i) == 1) & (np.diff(j) == 1)
    kept = adjacent & inside(np.diff(b[i]), 1000) & inside(np.diff(t[j]), 1000)
    raw = (adjacent & (np.diff(bi[i]) == 1) & (np.diff(ti[j]) == 1)
           & inside(np.diff(br[i]), 1) & inside(np.diff(tr[j]), 1))
    return longest(kept), longest(raw)


def outcome(dt, first, size, wins, reverse):
    key = max(wins, key=lambda d: wins[d][0])
    n, _, offset = wins[key]
    rival = max(v[0] for d, v in wins.items() if d != key)
    back = max(v[0] for v in reverse.values())
    origin, _ = CAMERA[key[0]]
    error = (origin - dt).total_seconds() + key[1] + offset / 200 - first
    # A tie for first also fails the 20-point margin.
    passes = (5 * n >= 3 * size and 5 * (n - max(rival, back)) >= size
              and dt.date() == origin.date())
    return key, (n, rival, back), error, tuple(passes and abs(error + s) <= 120 for s in (-5, 0, 5))


def main(root, systematic=False):
    dives = {k: train(t) for k, t in tag_dives(root)}
    photos = [] if systematic else list(photographs(root))
    print("Excluded tag starts:", [k for k, t in dives.items() if not eligible(t)])
    linked = defaultdict(set)
    for i, (dt, times) in enumerate(boat_files(root, systematic), 1):
        boat = train(times, True)
        who = "-" if systematic or not times else photo_name(photos, dt, times[0])
        if not eligible(boat):
            t = boat[0]
            print(i, dt.date(), "excluded boat: raw, kept, span ms:", len(times), len(t),
                  t[-1] - t[0] if len(t) else 0, "photo:", who)
            continue
        b = boat[0] - boat[0][0]
        scores = {}
        for key, tag in dives.items():
            if not eligible(tag):
                continue
            t = ticks(tag[0] - 1000 * key[1])
            scores[key] = fit(b, t), fit(b[-1] - b[::-1], t)
        print(i, dt.date(), "original, kept, photo:", len(times), len(b), who)
        for mode in ("main", "tight", "fixed"):
            wins = {d: f[mode] for d, (f, r) in scores.items()}
            reverse = {d: r[mode] for d, (f, r) in scores.items()}
            key, counts, error, flags = outcome(dt, times[0], len(b), wins, reverse)
            if mode == "main":
                own_day = [d for d in wins if CAMERA[d[0]][0].date() == dt.date()]
                day_key, _, _, ok = outcome(dt, times[0], len(b),
                                              {d: wins[d] for d in own_day},
                                              {d: reverse[d] for d in own_day})
                if ok[1]:
                    linked["date only"].add(day_key)
            print(mode, key, "best, next, reverse:", *counts, "step, offset:", *wins[key][1:],
                  f"clock {error:+.3f}", "".join("Y" if x else "-" for x in flags))
            if flags[1]:
                linked[mode].add(key)
                run = runs(boat, dives[key], key[1], wins[key], 3 if mode == "tight" else 6)
                print("  retained, raw:", *run, "photo support:", who == CAMERA[key[0]][1])

    for mode in ("main", "tight", "fixed", "date only"):
        print(mode, "distinct tag dives:", sorted(linked[mode]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--systematic", action="store_true")
    args = parser.parse_args()
    main(args.root, args.systematic)
