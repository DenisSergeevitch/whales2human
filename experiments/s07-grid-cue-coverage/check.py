"""Verify cue support using pairwise PCM edges and a wearer-anchored clock."""

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import wave


def load(table, audio_dir):
    pins_path = Path(__file__).resolve().parents[1] / "stereo-caller-label.sha256"
    manifest = pins_path.read_bytes()
    assert sha256(manifest).hexdigest() == "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383"
    pins = {parts[1]: parts[0] for line in manifest.splitlines() if (parts := line.decode().split())}
    assert sha256(table.read_bytes()).hexdigest() == pins["S19A/dswp-2014-2016-retagged-maor-2025.csv"]
    with table.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    by_rec = defaultdict(list)
    for row in rows[:218]:
        assert row["Tag"] == "sw061b"
        by_rec[row["REC"]].append(row)
    mapped = [r for group in by_rec.values() for r in sorted(group, key=lambda r: int(float(r["Whale"])))]
    marks = sorted((round(float(row["TsTo"])*10**6), line, row["Focal"])
                   for line, row in enumerate(rows, 2) if row["Tag"] == "sw061b")
    crops = []
    for number in range(1204, 1423):
        raw = (audio_dir / f"{number}.wav").read_bytes()
        assert sha256(raw).hexdigest() == pins[f"S07/{number}.wav"]
        with wave.open(BytesIO(raw)) as source:
            size = source.getnframes()
            assert (source.getframerate(), source.getnchannels(), source.getsampwidth(), source.getcomptype()) == (120000, 2, 2, "NONE")
            pcm = memoryview(source.readframes(size)).cast("I")
        assert len(pcm) == size
        if number == 1390:
            continue
        row = mapped[len(crops)]
        assert abs(size - (1+Fraction(row["Duration"]))*120000) <= Fraction(5, 2)
        nominal = round(Fraction(row["TsTo"])*120000 - 60000)
        onset = round(float(row["TsTo"])*10**6)
        crops.append((nominal, number, onset, pcm))
    return sorted(crops, key=lambda crop: crop[:2]), marks


def reconstruction(crops):
    edges = defaultdict(dict)
    for left, right in combinations(range(len(crops)), 2):
        first, second = crops[left], crops[right]
        nominal = second[0]-first[0]
        if nominal >= len(first[3])+20:
            continue
        shifts = []
        for shift in range(nominal-20, nominal+21):
            i, j = max(shift, 0), max(-shift, 0)
            length = min(len(first[3])-i, len(second[3])-j)
            if length > 0 and first[3][i:i+length] == second[3][j:j+length]:
                shifts.append(shift)
        assert len(shifts) <= 1
        if shifts:
            edges[left][right] = shifts[0]
            edges[right][left] = -shifts[0]
    assigned = {}
    components = []
    for root, first in enumerate(crops):
        if root in assigned:
            continue
        assigned[root] = first[0]
        queue = [root]
        for node in queue:
            for neighbor, shift in edges[node].items():
                expected = assigned[node]+shift
                if neighbor in assigned:
                    assert assigned[neighbor] == expected
                    continue
                assigned[neighbor] = expected
                queue.append(neighbor)
        components.append([(crops[j][2], assigned[j], assigned[j]+len(crops[j][3])) for j in queue])
    assert len(components) == 148
    return components


def witness(left, right, intervals, join):
    """Grow a right frontier through strictly overlapping intervals."""
    paths = [end for start, end in intervals if start <= left < end]
    if not paths:
        return False
    reach = max(paths)
    if join:
        while (extended := max(end for start, end in intervals if start < reach)) > reach:
            reach = extended
    return right <= reach


def recount(parts, marks, pad=0):
    wearer = [(at, row) for at, row, role in marks if role == "1.0"]
    others = [(at, row) for at, row, role in marks if role == "0.0"]
    stops = [at for at, _ in wearer]
    opportunities = []
    risk = 0
    for idx, (at, _) in enumerate(wearer):
        t0 = ((at + 1_199_999)//200_000)*200_000
        for t in range(t0, min(at+8_000_000, 26_799_800_000)+1, 200_000):
            if bisect_right(stops, t) != idx+1:
                continue
            risk += 1
            frame = t*3//25
            where = [i for i, members in enumerate(parts) if any(a <= frame < b for _, a, b in members)]
            if not where:
                continue
            assert len(where) == 1
            part, = where
            full = [(a, b) for _, a, b in parts[part]]
            past = [(a, b) for onset, a, b in parts[part] if onset <= t]
            target = idx+1 < len(wearer) and stops[idx+1] <= t+200_000
            bands = []
            for younger, older in ((200_000, 800_000), (1_200_000, 1_800_000)):
                cues = [(u, row) for u, row in others if younger <= t-u < older]
                modes = [(full, False), (full, True), (past, False), (past, True)]
                support = [{row for u, row in cues if witness((u*3+12)//25-240-pad, frame+pad, p, join)}
                           for p, join in modes]
                context = [witness((t-older)*3//25-pad, frame+24000+pad, p, join) for p, join in modes]
                bands.append(({row for _, row in cues}, support, context))
            opportunities.append((part, wearer[idx+1][1] if target else None, bands))
    return risk, opportunities


def measure(rows, band):
    positive = [r for r in rows if r[2][band][0]]
    gain = [r for r in positive if r[2][band][1][1] and not r[2][band][1][0]]
    screens = [r[2][band][1] for r in positive]
    return {
        "positive": len(positive),
        "cue_rows": len({item for _, _, b in positive for item in b[band][0]}),
        "support": [sum(bool(panel[k]) for panel in screens) for k in range(4)],
        "supported_rows": [len({line for panel in screens for line in panel[k]}) for k in range(4)],
        "join_gains": len(gain),
        "gain_rows": len({line for _, _, b in gain for line in b[band][1][1]}),
        "gain_components": len({p for p, _, _ in gain}),
        "later_crop_only": sum(bool(panel[1]) and not panel[3] for panel in screens),
        "context": [sum(r[2][band][2][k] for r in rows) for k in range(4)],
    }


def difference(pair):
    if 0 in [b["positive"] for b in pair]:
        return None
    increments = [Fraction(b["join_gains"], b["positive"]) for b in pair]
    return increments[1] - increments[0]


def main():
    table, folder = map(Path, sys.argv[1:])
    observed = json.loads(subprocess.check_output([sys.executable, "-I", "-X", "utf8",
                                                    str(Path(__file__).with_name("run.py")), str(table), str(folder)]))
    crops, marks = load(table, folder)
    parts = reconstruction(crops)
    risk, rows = recount(parts, marks)
    _, expanded = recount(parts, marks, 10)
    targets = [row for row in rows if row[1] is not None]
    both = [row for row in rows if all(b[0] for b in row[2])]
    counts = Counter(row[0] for row in rows)
    largest = max(range(len(parts)), key=lambda part: (counts[part], -part))
    after_omit = []
    for part in range(len(parts)):
        kept = [row for row in rows if row[0] != part]
        after_omit.append(difference([measure(kept, i) for i in (0, 1)]))
    contrasts = [c for c in after_omit if c is not None]
    expected = dict(full_risk=risk, clocks=len(rows), targets=len(targets),
                    target_rows=len({row[1] for row in targets}), both_clocks=len(both),
                    contrast=str(difference([measure(rows, i) for i in (0, 1)])),
                    omission_range=[str(min(contrasts)), str(max(contrasts))] if contrasts else [],
                    largest_omitted=[largest+1, counts[largest], str(after_omit[largest])])
    for key, group in (("bands", rows), ("targets_bands", targets), ("both_bands", both), ("expanded_bands", expanded)):
        expected[key] = [measure(group, band) for band in (0, 1)]
    for key, value in expected.items():
        if observed[key] != value:
            raise ValueError(f"Independent check disagrees on {key}: {observed[key]!r} vs {value!r}")
    print(f"Independent PCM graph and clock agree on {len(parts)} components, {len(rows)} clocks, "
          f"all four coverage screens and the earlier-minus-recent contrast {expected['contrast']}.")


if __name__ == "__main__":
    main()
