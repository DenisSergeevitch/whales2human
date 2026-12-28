"""Known-rank W01 controls. Input files are never modified."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
from statistics import median

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
BLOCKS = ("sw140", "sw143", "CETI22", "CETI23")
ARMS = ("base", "drop4", "shift", "tail", "perfect")
PANELS = ("mixed", "straight")


def sources(folder, manifest):
    for name, suffix, expected in [("may-audio", ".flac", 27), ("paired-opening", ".WAV", 33)]:
        lines = (manifest / (name + ".sha256")).read_text().splitlines()
        pairs = [line.split() for line in lines if line.endswith(suffix)]
        if len(pairs) != expected:
            raise ValueError(name)
        for digest, source in pairs:
            path = folder / Path(source).name
            with path.open("rb") as stream:
                if file_digest(stream, "sha256").hexdigest() != digest:
                    raise ValueError(path)
            block, = [b for b in BLOCKS if path.name.startswith(b)]
            yield block, path


def background(path):
    import soundfile as sf
    with sf.SoundFile(path) as f:
        x = f.read(20 * f.samplerate, always_2d=True)[:, 0]
        y = signal.resample_poly(x, 16000, f.samplerate)
    sos = signal.butter(4, (2000, 7000), fs=16000, btype="bandpass", output="sos")
    return signal.sosfiltfilt(sos, y)


def bins(x):
    return np.sqrt(np.mean(x.reshape(-1, 16)**2, axis=1))


def passes(x):
    energies = bins(x).reshape(-1, 30)
    ref = np.median(energies[:, np.r_[:10, 20:30]], axis=1)
    return (ref > 0) & (energies[:, 13:17].max(axis=1) > 4 * ref)


def scenes(y, mixed, short_gap=102):
    scale = np.median(bins(y))
    assert len(y) == 320000 and scale > 0
    j = np.arange(-24, 25)
    pulse = 16 * scale * np.cos(np.pi * j / 2) * np.exp(-j**2 / 32)
    for k in range(9, 13):
        for n in range(4):
            start = 1000 * (1 + 4*(k-9) + n)
            for extra in (0, 2):
                gaps = [36 + 4*(k-9)] * (k+n+extra-1)
                if mixed and not extra:
                    gaps[k-2] = 114 if (k+n) % 2 else short_gap
                times = start + np.cumsum([0] + gaps)
                # Nonoverlapping 30 ms neighborhoods, one copy per pulse.
                windows = y[16 * times[:, None] + np.arange(-240, 240)]
                bare = int(passes(windows).sum())
                windows[:, 240+j] += pulse
                slots = dict(enumerate(times.tolist(), 1))
                passes_slot = passes(windows)
                seen = {r: t for r, t in slots.items() if passes_slot[r-1]}
                yield slots, seen, bare


def marks(arm, slots, seen):
    if arm == "perfect":
        return slots
    if arm == "drop4":
        return {r: t for r, t in seen.items() if r != 4}
    if arm == "tail":
        return {r: t for r, t in seen.items() if r <= len(slots)-2}
    if arm == "shift":
        out = {r: t + (2 if r % 2 else -2) for r, t in seen.items()}
        assert len(out) == len(seen) and list(out.values()) == sorted(set(out.values()))
        return out
    assert arm == "base"
    return seen


def opening(row):
    times = list(row.values())
    d = [v-u for u, v in zip(times, times[1:])]
    if len(d) < 8 or min(d[:8]) < 15 or max(d[:2]) > 230:
        return None
    i = d.index(max(d[:2])) + 1 if max(d[:2]) >= 100 else 0
    pace = median(d[i:i+6])
    if 30 <= pace <= 60:
        # Zero-based index of click at first crossing.
        stop = next((j for j in range(8, len(times)) if d[j-1] >= 100), None)
        return pace, stop, [v-times[0] for v in times]


def match(rows, lengths):
    calls = {i: p for i, row in enumerate(rows) if (p := opening(row))}
    counts = Counter(eligible=len(calls))
    edges = {}
    for a, (pace, j, elapsed) in calls.items():
        if j is None:
            continue
        counts["issue"] += 1
        ranked = []
        for b, (other, cross, when) in calls.items():
            if len(when) <= j or (cross is not None and cross <= j):
                continue
            dt, dp = abs(elapsed[j]-when[j]), abs(pace-other)
            if dt <= 100 and dp <= 10:
                ranked.append((dt + 4*dp, b))
        peers = sorted(ranked)[:3]
        if not peers:
            continue
        counts["match"] += 1
        weight = Fraction(1, len(peers))
        hits = {i: int(lengths[i] - list(rows[i])[j] <= 2) for _, i in peers + [(0, a)]}
        apparent = {i: int(len(rows[i])-j-1 <= 2) for i in hits}
        counts["hit"] += hits[a]
        counts["app"] += apparent[a]
        for _, b in peers:
            edges[a, b] = (j, weight, hits[a] - hits[b])
            counts["peer"] += weight * hits[b]
            counts["app_peer"] += weight * apparent[b]
    counts["edges"] = len(edges)
    counts["reuse"] = max(Counter(b for a, b in edges).values(), default=0)
    return counts, edges


def compare(base, edited):
    common = base.keys() & edited.keys()
    kept = sum(base[e][0] == edited[e][0] for e in common)
    before = sum(base[e][1] * base[e][2] for e in common)
    after = sum(base[e][1] * edited[e][2] for e in common)
    lost = sum(base[e][1] * base[e][2] for e in base.keys() - common)
    return dict(lost=len(base)-len(common), gained=len(edited)-len(common),
                shared=len(common), same=kept, before=before, after=after,
                attrition=lost, loss=lost + before - after)


def replay(path, totals):
    y = background(path)
    for panel in PANELS:
        trains = list(scenes(y, panel == "mixed"))
        lengths = [len(full) for full, _, _ in trains]
        for arm in ARMS:
            rows = [marks(arm, full, seen) for full, seen, _ in trains]
            res, edges = match(rows, lengths)
            if panel == "straight" and arm == "perfect":
                assert res["issue"] == 0
            if arm == "base":
                base = edges
            res.update(compare(base, edges))
            res.update(files=1, slots=sum(lengths), marks=sum(map(len, rows)),
                       bare=sum(b for _, _, b in trains))
            acc = totals[panel, arm]
            acc["reuse"] = max(acc["reuse"], res.pop("reuse"))
            acc.update(res)


def fmt(x):
    if x is None:
        return "-"
    return str(int(x)) if x == int(x) else f"{float(x):.6f}"


def print_table(blocks, panel):
    print("\n", panel, sep="")
    for block in BLOCKS:
        c = blocks[block][panel, "base"]
        print(block, "files", c["files"], "trains", c["files"]*32, "detected",
              c["marks"], "/", c["slots"], "background_only", c["bare"])
    for keys in ["marks eligible issue match edges reuse hit peer excess app app_peer app_excess",
                 "lost gained shared same before after attrition loss per_original"]:
        print("block arm", keys)
        for block in BLOCKS:
            base = blocks[block][panel, "base"]
            for arm in ARMS:
                c = blocks[block][panel, arm]
                c["excess"] = c["hit"] - c["peer"]
                c["app_excess"] = c["app"] - c["app_peer"]
                c["per_original"] = Fraction(c["loss"], base["match"]) if base["match"] else None
                assert c["loss"] == base["excess"] - c["after"]
                print(block, arm, *(fmt(c[k]) for k in keys.split()))


def template_sensitivity():
    """Post hoc control. Apply identical synthetic missingness to either gap."""
    rng = np.random.default_rng(3909)
    masks = rng.random((600, 416)) < 22451/24960
    print("gap_ms targets drop4 shift (loss per original target)")
    for gap in (102, 104):
        full = [row for row, _, _ in scenes(np.ones(320000), True, gap)]
        lengths = list(map(len, full))
        assert sum(lengths) == masks.shape[1]
        totals = Counter()
        for mask in masks:
            available = iter(mask)
            seen = [{i: t for i, t in x.items() if next(available)} for x in full]
            original, edges = match(seen, lengths)
            totals["targets"] += original["match"]
            for arm in ("drop4", "shift"):
                rows = [marks(arm, x, y) for x, y in zip(full, seen)]
                _, new = match(rows, lengths)
                totals[arm] += compare(edges, new)["loss"]
        print(gap, totals["targets"],
              *(fmt(totals[a]/totals["targets"]) for a in ("drop4", "shift")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", action="store_true")
    parser.add_argument("folder", type=Path, nargs="?", help="Flat directory of 60 audio files")
    parser.add_argument("manifest", type=Path, nargs="?", default=HERE.parent)
    opt = parser.parse_args()
    if opt.templates:
        return template_sensitivity()
    if opt.folder is None:
        parser.error("provide folder or --templates")
    blocks = {b: defaultdict(Counter) for b in BLOCKS}
    for block, path in sources(opt.folder, opt.manifest):
        replay(path, blocks[block])
    for panel in PANELS:
        print_table(blocks, panel)
    supported, larger = [], []
    for b in BLOCKS:
        a, j = [blocks[b]["mixed", arm] for arm in ("drop4", "shift")]
        supported.append(a["shared"] > 0 and j["shared"] > 0)
        larger.append(a["loss"] > j["loss"])
    print("\ndrop4 costs more than shift", sum(larger), "of 4 blocks")
    print("ABSTAIN" if not all(supported) else "PASS" if all(larger) else "FAIL")


if __name__ == "__main__":
    main()
