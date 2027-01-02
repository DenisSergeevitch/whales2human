"""Measure within-click stereo returns. No downloads, fits or outside packages."""

import csv
import hashlib
import itertools
import json
import math
import sys
import wave
from array import array
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
PIN = "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
RATE = 120000
ARMS = ("recorded", "early", "late", "fixed", "shifted")


def check_files(folder):
    manifest = (ROOT / "experiments/stereo-caller-label.sha256").read_bytes()
    if hashlib.sha256(manifest).hexdigest() != PIN:
        raise SystemExit("Wrong manifest")
    for entry in manifest.decode().splitlines():
        digest, name = entry.split()
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise SystemExit("Input mismatch: " + name)
    return folder / manifest.decode().splitlines()[0].split()[1]


def number(raw):
    try:
        x = Decimal(raw)
        return x if x.is_finite() else Decimal(0)
    except InvalidOperation:
        return Decimal(0)


def load_table(path):
    rows, events, order = {}, defaultdict(list), {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            if row["Tag"] != "sw061b":
                if line <= 219:
                    raise ValueError("Unexpected tag")
                continue
            rec = row["REC"]
            count = int(row["nClicks"])
            times = [Decimal(row["TsTo"])]
            for i in range(1, min(count, 41)):
                delta = number(row[f"ICI{i}"])
                if delta <= 0:
                    break
                times.append(times[-1] + delta)
            events[rec].extend((t, line, i) for i, t in enumerate(times, 1))
            if line <= 219:
                order.setdefault(rec, line)
                rows[line] = row, times
    crowded = set()
    for marks in events.values():
        marks.sort()
        for a, b in itertools.pairwise(marks):
            if b[0] - a[0] <= Decimal(".020"):
                crowded.update((a[1:], b[1:]))
    keys = sorted(rows, key=lambda n: (order[rows[n][0]["REC"]], int(rows[n][0]["Whale"]), n))
    return rows, keys, crowded


def read_wav(folder, clip, duration):
    with wave.open(str(folder / "S07" / f"{clip}.wav"), "rb") as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (2, 2, RATE):
            raise ValueError("Wrong PCM format")
        if abs(f.getnframes() - (1 + Decimal(duration)) * RATE) > 2:
            raise ValueError("Bad crop mapping")
        pcm = array("h", f.readframes(f.getnframes()))
        if sys.byteorder != "little":
            pcm.byteswap()
        return pcm


def strongest(signal, center, radius):
    def height(i):
        return abs(signal[0][i]) + abs(signal[1][i])

    index = max(range(center - radius, center + radius + 1), key=height)
    return index, height(index)


def lag(signal, center, floor):
    """Return signed nanoseconds, or a rejection reason."""
    for s, noise in zip(signal, floor):
        if max(map(abs, s[center - 5 : center + 6])) < 6 * noise:
            return "weak"
    x = signal[0][center - 36 : center + 37]
    energy = sum(i * i for i in x)
    corr = []
    for h in range(-5, 6):
        y = signal[1][center - 36 + h : center + 37 + h]
        norm = energy * sum(j * j for j in y)
        if not norm:
            return "zero"
        corr.append(sum(i * j for i, j in zip(x, y)) / math.sqrt(norm))
    peak = max(corr)
    k = corr.index(peak)
    if peak < 0.70:
        return "low"
    if k in (0, 10) or corr.count(peak) > 1:
        return "ambiguous"
    a, b, c = corr[k - 1 : k + 2]
    h = k - 5 + 0.5 * (a - c) / (a - 2 * b + c)
    return round(h * 25000 / 3)


def pair(signal, a, d, floor, anchor, arm):
    peaks = []
    for step, radius in ((1, 12), (2, 24)):
        u = d * step
        if arm in ("fixed", "shifted"):
            local = []
            for channel, s in enumerate(signal):
                shift = int(arm == "shifted" and step == 1 and channel == 1)
                local.append(
                    [
                        4 * s[a - 1440 + u + j] + (s[a + j - shift] if abs(j - shift) <= 54 else 0)
                        for j in range(-70, 71)
                    ]
                )
            pos, height = strongest(local, 70, radius)
            measured = lag(local, pos, floor)
            offset = u + pos - 70
        else:
            delta = {"early": -48, "late": 48}.get(arm, 0) if step == 1 else 0
            pos, height = strongest(signal, a + u + delta, radius)
            measured = lag(signal, pos, floor)
            offset = pos - a
        peaks.append((offset, measured, height))
    (p, b, hb), (q, c, hc) = peaks
    kind = "missing"
    if isinstance(b, int) and isinstance(c, int):
        db, dc = b - anchor, c - anchor
        if abs(dc) <= 2000 and abs(db) > 4000:
            kind = "+" if db > 0 else "-"
        elif abs(db) <= 2000 and abs(dc) > 4000:
            kind = "r+" if dc > 0 else "r-"
        elif max(abs(db), abs(dc)) <= 2000:
            kind = "near"
        else:
            kind = "other"
    return [p, b, q, c, hb >= hc, kind]


def collect(folder):
    rows, keys, crowded = load_table(check_files(folder))
    cases, pending, seen = [], [], Counter()
    clips = [i for i in range(1204, 1423) if i != 1390]
    for clip, line in zip(clips, keys, strict=True):
        row, times = rows[line]
        pcm = read_wav(folder, clip, row["Duration"])
        n = int(row["nClicks"])
        for k in range(1, n + 1):
            case = [line, k, clip, row["REC"], None]
            cases.append(case)
            if len(times) != n or n > 40:
                case.append("incomplete")
            elif line in (52, 129):
                case.append("excluded")
            elif Decimal(row["Focal"]) != 0:
                case.append("label")
            else:
                t = number(row[f"IPI{k}"])
                if 1 <= t <= Decimal("1.69"):
                    case[4] = "short"
                elif Decimal("2.73") <= t <= Decimal("3.50"):
                    case[4] = "ordinary"
                else:
                    case.append("outside")
                    continue
                cue = 60000 + round((times[k - 1] - times[0]) * RATE)
                if (line, k) in crowded:
                    case.append("crowded")
                elif cue < 2400 or cue + 2400 >= len(pcm) // 2:
                    case.append("edge")
                elif max(map(abs, pcm[2 * (cue - 2160) : 2 * (cue + 2161)])) >= 32735:
                    case.append("clipped")
                else:
                    start = cue - 2400
                    patch = pcm[2 * (start - 1) : 2 * (cue + 2401)]
                    signal = [[x - y for x, y in zip(patch[c + 2 :: 2], patch[c::2])] for c in (0, 1)]
                    a, _ = strongest(signal, 2400, 240)
                    center = start + a
                    key = pcm[2 * (center - 120) : 2 * (center + 121)].tobytes()
                    seen[key] += 1
                    pending.append((case, key, signal, a, round(120 * t)))
    for case, key, signal, a, d in pending:
        if seen[key] != 1:
            case.append("duplicate")
            continue
        floor = [max(1, median(map(abs, s[a - 2100 : a - 1799]))) for s in signal]
        delay = lag(signal, a, floor)
        if isinstance(delay, str):
            case.append(delay)
            continue
        arms = ARMS if case[4] == "short" else ARMS[:1]
        case.extend(["valid", delay, {m: pair(signal, a, d, floor, delay, m) for m in arms}])
    return sorted(cases)


def summarize(groups, arm):
    counts = Counter()
    for cases in groups.values():
        trials = [x[7][arm] for x in cases]
        n = len(trials)
        kinds = Counter(x[-1] for x in trials)
        strong = Counter(x[-1] for x in trials if x[-2])
        counts.update(kinds)
        counts["codas"] += 1
        counts["anchors"] += n
        counts["readable"] += n - kinds["missing"] >= 2
        for key, symbols, tally in (
            ("positive", ["+"], kinds),
            ("negative", ["-"], kinds),
            ("strong", ["+", "-"], strong),
            ("reverse", ["r+", "r-"], kinds),
        ):
            counts[key] += any(tally[s] >= 2 and 2 * tally[s] > n for s in symbols)
    counts["witness"] = counts["positive"] + counts["negative"]
    return dict(+counts)


def panel(cases, band):
    grouped = defaultdict(list)
    for x in cases:
        if x[4] == band and x[5] == "valid":
            grouped[x[0]].append(x)
    active = {k: v for k, v in grouped.items() if len(v) >= 2}
    recs = sorted({v[0][3] for v in active.values()})
    arms = ARMS if band == "short" else ARMS[:1]

    def totals(sample):
        return {m: summarize(sample, m) for m in arms}

    result = {
        "singletons": len(grouped) - len(active),
        "total": totals(active),
        "by_rec": {},
        "drop_rec": {},
        "drop_line": {},
    }
    for rec in recs:
        result["by_rec"][rec] = totals({i: v for i, v in active.items() if v[0][3] == rec})
        result["drop_rec"][rec] = totals({i: v for i, v in active.items() if v[0][3] != rec})
    for line in active:
        result["drop_line"][line] = totals({i: v for i, v in active.items() if i != line})
    return result


def decide(short):
    summary = short["total"]
    obs = Counter(summary["recorded"])
    n = obs["codas"]
    if (
        n < 6
        or len(short["by_rec"]) < 2
        or 2 * obs["readable"] < n
        or 5 * summary["shifted"].get("positive", 0) < 4 * n
        or 10 * summary["fixed"].get("witness", 0) > n
    ):
        return "inconclusive"
    if (
        obs["strong"] < 1
        or sum(r["recorded"].get("witness", 0) > 0 for r in short["by_rec"].values()) < 2
    ):
        return "failed"
    for part in [summary, *short["drop_rec"].values()]:
        if part["recorded"].get("witness", 0) <= max(
            part["early"].get("witness", 0),
            part["late"].get("witness", 0),
            part["recorded"].get("reverse", 0),
        ):
            return "failed"
    return "recurs"


if __name__ == "__main__":
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".git/wave13"
    records = collect(data)
    out = {b: panel(records, b) for b in ("short", "ordinary")}
    out.update(cases=records, flow=Counter(c[5] for c in records), decision=decide(out["short"]))
    print(json.dumps(out, sort_keys=True, separators=(",", ":")))
