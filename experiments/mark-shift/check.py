"""WhAM cue sensitivity. Read local pinned originals and emit aggregates only."""
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments"))
import audio_ipi as ipi

FS = 120000
TOL = 0.08  # ms
PINS = {
    "experiments/audio_ipi.py": "f49ee216b1519078270d7951a2b6d0c46f548d864d245d3b92ff627558bc843c",
    "experiments/stereo-caller-label.sha256": "1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383",
    "experiments/s19a-rows/rows.csv": "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494",
    "experiments/coda-two-listeners/letters.csv": "464cd1aaf71bbca89decb75cae13be75549932328a21e3f80c5200ac848b4f2e",
    "tools/shared-clicks.csv": "6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(name):
    data = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    if digest(data) != PINS[name]:
        raise ValueError("Version mismatch for " + name)
    return data.decode("utf8")


def records(name):
    return csv.DictReader(io.StringIO(pinned(name)))


def verify(folder, table):
    pinned("experiments/audio_ipi.py")
    lines = pinned("experiments/stereo-caller-label.sha256").splitlines()
    for line in lines:
        sha, name = line.split()
        path = table if name.startswith("S19A/") else folder / Path(name).name
        if digest(path.read_bytes()) != sha:
            raise ValueError("Unexpected input " + name)
        if path != table:
            h = sf.info(path)
            if (h.samplerate, h.channels, h.subtype) != (FS, 2, "PCM_16"):
                raise ValueError("Unexpected WAV format")
    with table.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    pairs = ipi.sequence_map(folder, rows)
    rec = list(dict.fromkeys(r["REC"] for r in rows[:218]))
    order = sorted(range(2, 220), key=lambda i: (rec.index(rows[i-2]["REC"]), int(rows[i-2]["Whale"]), i))
    crops = [k for k in range(1204, 1423) if k != 1390]
    if [(k, i) for k, i in pairs if i is not None] != list(zip(crops, order)):
        raise ValueError("Clip order mismatch")
    views = ipi.map_s07(folder, rows, "sequence")
    if len(views) != 218 or any(v["tag"] != "sw061b" for v in views):
        raise ValueError("Wrong deployment")
    return views


def screen(views):
    faults = {int(r["line"]) for r in records("experiments/s19a-rows/rows.csv")}
    shared = {int(r[k]) for r in records("tools/shared-clicks.csv") if r["table"] == "S19A"
              for k in ("line", "other_line")}
    overload = {int(r["clip"]) for r in records("experiments/coda-two-listeners/letters.csv")
                if r["overloaded"] == "1"}
    rejected, copies, keep = Counter(), defaultdict(list), []
    for v in views:
        line = int(v["key"].split(":")[1])
        clip = int(v["file"].stem)
        marks = v["clicks"]
        reason = next((label for label, bad in [
            ("lost", line in (52, 129)), ("fault", line in faults),
            ("shared", line in shared), ("overloaded", clip in overload),
            ("incomplete", not 3 <= v["size"] == len(marks) <= 40 or not np.isfinite(marks).all()),
            ("short_gap", np.any(np.diff(marks) <= 0.020 + 1e-12))
        ] if bad), None)
        if reason:
            rejected[reason] += 1
            continue
        pcm, _ = sf.read(v["file"], dtype="int16", always_2d=True)
        centers = [round(t*FS) for t in marks]
        if min(centers) < 3720 or max(centers)+3720 > len(pcm):
            rejected["edge"] += 1
            continue
        if any(np.abs(pcm[i-2160:i+2161].astype(int)).max() >= 32735 for i in centers):
            rejected["near_rail"] += 1
            continue
        for i in centers[1:-1]:
            copies[digest(pcm[i-3600:i+3600, 0].tobytes())].append(clip)
        keep.append(v)
    repeated = {c for hits in copies.values() if len(hits) > 1 for c in hits}
    rejected["duplicate"] = len(repeated)
    return [v for v in keep if int(v["file"].stem) not in repeated], dict(rejected)


def peak_frame(cue, t):
    # click() filters around round(t*FS), but reports t plus a whole-frame offset.
    return round(t*FS) + round((cue["time"] - t) * FS)


def click_at_peak(x, t, anchor):
    # The pinned click() calls np.argmax once on a 481-sample search slice.
    # Replace that pick only, leaving the shifted filtering context untouched.
    pos = anchor - round(t*FS) + 240
    if not -120 <= pos <= 600:
        raise ValueError("Anchor out of bounds")
    class Picker:
        calls = 0

        def __getattr__(self, attr):
            return getattr(np, attr)

        def argmax(self, search):
            if search.shape != (481,):
                raise ValueError("Unexpected search")
            self.calls += 1
            return pos

    with patch.object(ipi, "np", Picker()) as picker:
        cue = ipi.click(x, FS, t)
        if picker.calls != 1:
            raise ValueError("Unexpected peak picker")
    if peak_frame(cue, t) != anchor:
        raise ValueError("Control peak moved")
    return cue


def reading(cues, res, j):
    value = cues[j].get("ipi")
    return None if value is None or not np.isfinite(value) or res["ipi"] is None else float(value * 1000)


def recalc(original, j, replacement):
    # coda() writes refined values into the dictionaries.
    cues = [dict(c) for c in original]
    cues[j] = replacement
    res = ipi.coda(cues, FS, len(cues))
    return reading(cues, res, j), res["ipi"], res["conf"]


def perturb(view):
    x, fs = sf.read(view["file"], always_2d=True)
    x = x[:, 0].astype(np.float64)
    x.flags.writeable = False
    before = digest(x.tobytes())
    marks = view["clicks"]
    original = [ipi.click(x, fs, t) for t in marks]
    zero, base = ipi.measure(x, fs, marks, len(marks))
    for j, t in enumerate(marks[1:-1], 1):
        baseline = (reading(zero, base, j), base["ipi"], base["conf"])
        anchor = peak_frame(original[j], t)
        if recalc(original, j, click_at_peak(x, t, anchor)) != baseline:
            raise ValueError("Zero shift does not reproduce the reference")
        for direction in (-1, 1):
            moved = (round(t*fs) + direction * 120) / fs
            if round(moved*fs) - round(t*fs) != direction*120:
                raise ValueError("Unexpected mark rounding")
            free = ipi.click(x, fs, moved)
            fixed = click_at_peak(x, moved, anchor)
            changed = peak_frame(free, moved) != anchor
            normal = recalc(original, j, free)
            held = recalc(original, j, fixed)
            if not changed and normal != held:
                raise ValueError("Identical peak selections disagree")
            yield dict(rec=view["rec"], coda=view["key"], direction=direction,
                       base=baseline, normal=normal, held=held, changed=changed,
                       snr=original[j]["snr_db"], clipped=original[j]["clipped"])
    if digest(x.tobytes()) != before:
        raise ValueError("Waveform changed")


def transition(row, arm):
    a, b = row["base"][0], row[arm][0]
    if a is None:
        return "absent" if b is None else "gained"
    return "lost" if b is None else "retained"


def changes(rows, arm):
    return dict(
        target=Counter(transition(r, arm) for r in rows),
        coda=Counter(r["base"][2] + " to " + r[arm][2] for r in rows),
        material=sum(transition(r, arm) == "retained" and abs(r[arm][0] - r["base"][0]) >= TOL
                     for r in rows),
    )


def summary(rows, field=0):
    grouped = defaultdict(list)
    sides = Counter()
    for row in rows:
        flags = tuple(int(abs(row[arm][field] - row["base"][field]) >= TOL) for arm in ("normal", "held"))
        grouped[row["coda"]].append(flags)
        sides[("neither", "fixed_only", "free_only", "both")[2*flags[0]+flags[1]]] += 1
    if not grouped:
        return None
    free, fixed = np.mean([np.mean(g, axis=0) for g in grouped.values()], axis=0)
    return dict(trials=len(rows), codas=len(grouped), counts=sides,
                rates=[round(float(v), 9) for v in (free, fixed, free-fixed)])


def magnitude(rows):
    # Post hoc description only. Both signs share the same original mark.
    def largest(part, arm, field):
        return round(max(abs(r[arm][field] - r["base"][field]) for r in part), 10) if part else None

    return {label: dict(target_ms=largest(part, arm, 0), median_ms=largest(part, arm, 1))
            for label, arm, part in (
                ("all_free", "normal", rows), ("all_fixed", "held", rows),
                ("peak_changed", "normal", [r for r in rows if r["changed"]]),
                ("peak_same", "normal", [r for r in rows if not r["changed"]]))}


def analyze(folder, table):
    views = verify(folder, table)
    kept, reasons = screen(views)
    out = dict(mapped=len(views), excluded=reasons, codas=len(kept), chunks=len({v["rec"] for v in kept}))
    if len(kept) < 60 or out["chunks"] < 3:
        return dict(out, verdict="insufficient input")
    trials = [r for v in kept for r in perturb(v)]
    good = [r for r in trials if all(r[k][0] is not None for k in ("base", "normal", "held"))]
    chunks = sorted({r["rec"] for r in good})
    out.update(trials=len(trials), shifted=changes(trials, "normal"), fixed=changes(trials, "held"),
               comparable=len(good), comparable_codas=len({r["coda"] for r in good}),
               comparable_chunks=len(chunks), peaks_changed=sum(r["changed"] for r in trials),
               baseline_clipped=sum(r["clipped"] for r in trials))
    if out["comparable_codas"] < 40 or len(chunks) < 3:
        return dict(out, verdict="insufficient common support")
    subsets = {
        "earlier": lambda r: r["direction"] < 0, "later": lambda r: r["direction"] > 0,
        "peak_changed": lambda r: r["changed"], "peak_same": lambda r: not r["changed"],
        "weaker": lambda r: r["snr"] < 20, "stronger": lambda r: r["snr"] >= 20,
        "confident": lambda r: r["base"][2] == "confident", "low": lambda r: r["base"][2] == "low",
    }
    primary = summary(good)
    deleted = [summary([r for r in good if r["rec"] != k])["rates"][2] for k in chunks]
    passed = primary["rates"][0] >= .05 and primary["rates"][2] >= .05 and min(deleted) > 0
    return dict(out, primary=primary, coda_median=summary(good, 1),
                posthoc_maximum=magnitude(good),
                subgroups={name: summary([r for r in good if test(r)]) for name, test in subsets.items()},
                omit_chunk=[min(deleted), max(deleted)],
                verdict="descriptive support" if passed else "failed")


if __name__ == "__main__":
    print(json.dumps(analyze(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, sort_keys=True))
