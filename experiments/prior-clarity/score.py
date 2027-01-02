"""Measure conditions on one recorder and count opportunities on paired tags."""

import csv
import hashlib
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, combinations, pairwise
from math import log10
from pathlib import Path
from statistics import mean, median
from subprocess import run

ROOT = Path(__file__).resolve().parents[1]
parent = runpy.run_path(str(ROOT / "two_listeners.py"))
URL = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"
data = Path(sys.argv[1])
rows = parent["load"](data / "retagged.csv")
with (data / "retagged.csv").open(encoding="utf-8-sig", newline="") as src:
    table = dict(enumerate(csv.DictReader(src), 2))


def clicks(m):
    return list(
        accumulate(
            (
                D(table[m.line][f"ICI{i}"])
                for i in range(1, min(41, int(table[m.line]["nClicks"])))
            ),
            initial=m.onset,
        )
    )


def steady(m):
    v = [table[m.line][f"IPI{i}"] for i in range(1, 4)]
    if not all(v) or any(D(x) <= 0 or D(x) == 65535 for x in v):
        return None
    return max(map(D, v)) - min(map(D, v)) <= D(".09")


clips = defaultdict(list)
peaks = defaultdict(list)
for m in rows:
    clips[m.rec].append(m)
    peaks[m.tag].extend((t, m.line) for t in clicks(m))


def shared(m):
    return any(
        abs(t - p) <= D(".002") and i != m.line
        for t in clicks(m)[:3]
        for p, i in peaks[m.tag]
    )


history = {}
for rec in clips.values():
    external = sorted(
        (m for m in rec if m.external and 4 <= len(m.gaps) <= 39 and min(m.gaps) > 0),
        key=lambda m: (m.onset, m.line),
    )
    history.update({b: a for a, b in pairwise(external)})


def screen(m, allow_shared=False):
    a = history.get(m)
    if a is None:
        return "first"
    if not D(".2") <= m.onset - a.end <= 30:
        return "age"
    if steady(a) is None:
        return "unrated"
    if {m.line, a.line} & {52, 129}:
        return "lost"
    if not allow_shared and (shared(m) or shared(a)):
        return "shared"
    return "kept"


def audio_list():
    first = {}
    for m in rows[:218]:
        first.setdefault(m.rec, m.line)
    order = sorted(
        rows[:218], key=lambda m: (first[m.rec], int(table[m.line]["Whale"]), m.line)
    )
    files = {
        m: f"{i}.wav"
        for m, i in zip(order, (i for i in range(1204, 1423) if i != 1390), strict=True)
    }
    targets = [
        m for m in order if m.external and 4 <= len(m.gaps) <= 39 and min(m.gaps) > 0
    ]
    print("061b", Counter(map(screen, targets)))
    return {m: files[m] for m in targets if screen(m) == "kept"}


def inputs(fetch):
    from concurrent.futures import ThreadPoolExecutor

    pins = {
        Path(p).name: h
        for h, p in (
            s.split()
            for s in (ROOT / "stereo-caller-label.sha256").read_text().splitlines()
        )
    }

    def verify(pair):
        m, name = pair
        path = data / name
        if fetch and not path.exists():
            temp = path.with_suffix(".part")
            run(
                [
                    "curl",
                    "-fsSL",
                    "--retry",
                    "3",
                    "--max-time",
                    "240",
                    URL + name,
                    "-o",
                    str(temp),
                ],
                check=True,
            )
            if hashlib.sha256(temp.read_bytes()).hexdigest() != pins[name]:
                raise ValueError(name)
            temp.rename(path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
        return m, path

    with ThreadPoolExecutor(5) as pool:
        yield from pool.map(verify, audio_list().items())


if "--fetch" in sys.argv:
    print("verified clips", len(list(inputs(True))))
    sys.exit()


def paired(allow_shared):
    pairs, _, _ = parent["inventory"](rows, False)
    groups = defaultdict(list)
    for x, y in pairs:
        groups[x.rec, y.rec].append((x, y))
    counts = defaultdict(Counter)
    kept = []
    for x, y in pairs:
        case = parent["assess"](x, y, groups[x.rec, y.rec], clips, {}, {})
        c = counts[x.day]
        c["matched"] += 1
        if not case["aligned"] or case["early"]:
            continue
        c["eligible"] += 1
        supported = any(
            k.startswith("supported:") for d in case["starts"] for k in d.values()
        )
        c["supported"] += supported
        reasons = [screen(m, allow_shared) for m in (x, y)]
        if reasons != ["kept", "kept"]:
            c[next(s for s in reasons if s != "kept")] += 1
            continue
        a, b = history[x], history[y]
        if (a, b) not in pairs or abs(x.onset - y.onset - a.onset + b.onset) > D(".1"):
            c["different prior"] += 1
        elif steady(a) == steady(b):
            c["tie"] += 1
        else:
            c["A" if steady(a) else "B"] += 1
            c["supported split"] += supported
            kept.append(((x.rec, y.rec), steady(a), supported))
    print("Allow shared clicks", allow_shared)
    for day in sorted(counts):
        print(day, dict(counts[day]))
    rev = {g for g, v, _ in kept if any(h == g and w != v for h, w, _ in kept)}
    print(
        "reversing excerpts, opportunities, supported",
        len(rev),
        sum(g in rev for g, _, _ in kept),
        sum(s for g, _, s in kept if g in rev),
    )


paired(False)
paired(True)


def offsets(m):
    return list(range(38400, 57600, 1200)) + [
        59760 + round((t - m.onset) * 120000) for t in clicks(m)[:3]
    ]


def levels(m, path):
    import wave
    from struct import iter_unpack

    with wave.open(str(path)) as f:
        n = f.getnframes()
        if (f.getnchannels(), f.getframerate(), f.getsampwidth()) != (
            2,
            120000,
            2,
        ) or abs(n - 120000 * (1 + D(table[m.line]["Duration"]))) > 2:
            raise ValueError(path.name)
        channels = zip(*iter_unpack("<hh", f.readframes(n)))
    starts = offsets(m)
    values = []
    for channel in channels:
        powers = []
        for i in starts:
            block = channel[i : i + 1200]
            if len(block) != 1200:
                raise ValueError(path.name)
            if min(block) == -32768 or max(block) == 32767:
                return None
            mu = mean(block)
            powers.append(mean((x - mu) ** 2 for x in block))
        b, s = median(powers[:16]), median(powers[16:])
        if min(b, s) <= 0:
            return None
        values.extend((10 * log10(b), 10 * log10(s / b)))
    return values


def differences(group, shift):
    labels = [r[1] for r in group]
    shifted = labels[shift:] + labels[:shift]
    return [
        median(v for v, label in zip(col, shifted) if label)
        - median(v for v, label in zip(col, shifted) if not label)
        for col in zip(*(row[2] for row in group))
    ]


def show(name, vec):
    print(name, *(f"{v:+.6f}" for v in vec))


def audio():
    recs, roles = defaultdict(list), defaultdict(list)
    windows = []

    def role(m):
        return (m.rec, table[m.line]["Bout"], table[m.line]["Whale"])

    rejected = Counter()
    for m, path in inputs(False):
        v = levels(m, path)
        prior = steady(history[m])
        if v is None:
            rejected[prior] += 1
        else:
            info = ((m.onset, m.line), prior, v)
            recs[m.rec].append(info)
            if role(m) == role(history[m]):
                roles[role(m)].append(info)
            windows.append([m.onset * 120000 + t for t in offsets(m)])
    print(
        "overlapping clip pairs",
        sum(
            any(abs(a - b) < 1200 for a in x for b in y)
            for x, y in combinations(windows, 2)
        ),
    )
    print("rail/zero", rejected, "B1, contrast1, B2, contrast2")
    summarize(recs)
    print("post hoc: within local role")
    summarize(roles)


def summarize(recs):
    observed, rotated = {}, []
    for rec, group in sorted(recs.items()):
        group.sort()
        k = sum(row[1] for row in group)
        print(rec, "steady/unsteady", k, len(group) - k)
        if 0 < k < len(group):
            observed[rec] = differences(group, 0)
            show("within", observed[rec])
            rotated.append(
                list(
                    map(
                        mean,
                        zip(*(differences(group, i) for i in range(1, len(group)))),
                    )
                )
            )
    if observed:
        show("mean", map(mean, zip(*observed.values())))
        show("rotated", map(mean, zip(*rotated)))
    if len(observed) > 1:
        for rec in observed:
            show(
                "without " + str(rec),
                map(mean, zip(*(v for k, v in observed.items() if k != rec))),
            )


audio()
