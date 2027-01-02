"""Audit the T-3326 pause clock on reused Blake comparisons. See plan.md."""

import hashlib
import sys
import tempfile
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
import soundfile as sf

PARENT = Path(__file__).resolve().parents[1] / "ble-missing-middle"
sys.path.insert(0, str(PARENT))
import recount

MINUTE = 960000


def verified(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"changed input: {path.name}")


def panel(folder):
    verified(PARENT / "recount.py", "5051b50ae8fad111872d4206458a8e38496f83c4ec7221c7bfd4e8686517c596")
    verified(PARENT / "plan.md", "6d31066f8fc6e2daf98c32e504933c3b2bc6d93acf959b2e0a7d540b4f2571ae")
    verified(PARENT / "cases.csv", "dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e")
    verified(PARENT / "echo-cases.txt", "f36bc12fc8026e1b6f608c8e4328ec5863c25ef2a34f0e3b1e527c09ed6d1ecf")
    verified(PARENT / "audio-result.txt", "a79f08e6b2dfe5f7789ece756492a76f461117bd7730f6191ffa385105561587")
    # Keep the older ledger local to this replay. checked() verifies all seven inputs.
    original = recount.T
    with tempfile.TemporaryDirectory() as tmp:
        tables = Path(tmp) / "experiments/whale-minutes"
        tables.mkdir(parents=True)
        for sub in ("whales", "recordings"):
            (tables / sub).symlink_to(original / sub)
        (tables / "days.csv").symlink_to(folder / "days.csv")
        recount.T = tables
        try:
            cases = recount.checked(folder)
            inventory = {d: recount.inventory(folder, d) for d in (384, 705)}
        finally:
            recount.T = original
    return cases, inventory


def clock(times, cue):
    past = [t for t in times if t < cue]
    if len(past) < 4:
        return "history", 0, 0
    p = median(b - a for a, b in zip(past[-4:-1], past[-3:]))
    last = past[-1]
    if not 5600 <= p <= 32000:
        return "pace", last, p
    if not 3 * p <= 4 * (cue - last) < 6 * p:
        return "age", last, p
    if 2 * last + 3 * p >= 2 * MINUTE:
        return "coverage", last, p
    return "issue", last, p


def decision(a, b, projected):
    hits = [t for t in a if abs(t - projected) <= 32]
    if len(hits) != 1:
        return "cue", 0, 0, 0
    cue = hits[0]
    state, last, p = clock(b, cue)
    past = [t for t in b if t < cue]
    for altered in (past, past + [cue]):
        if clock(altered, cue) != (state, last, p):
            raise ValueError("history changed")
    if state == "issue":
        state = "continue" if any(0 < 2 * (t - last) <= 3 * p for t in b) else "skip"
    return state, cue, last, p


def check_skip(peaks, a, b, zero, cue, last, p):
    if not b.gap:
        return "no-gap"
    if not peaks or not all(t.isdecimal() for t in peaks):
        return "nonunique"
    x, y, u, v = map(int, peaks)
    if a.witness > b.witness:
        x, y, u, v = y, x, v, u
    u, v = u - zero, v - zero
    if max(abs(u - a.centre), abs(v - b.centre), abs(u - cue)) > 32:
        return "off"
    if (y - x) * (v - u) >= 0:
        return "same-order"
    for err in (32, 16):
        if min(abs(y - x), abs(v - u)) > 2 * err and last < v - err and 2 * (v + err - last) <= 3 * p:
            return f"{err // 16}ms@{v - cue:+d}"
    return "margin"


def waveform(audio, t):
    delta = np.diff(audio[t - 24 : t + 24], axis=0).ravel()
    length = np.linalg.norm(delta)
    return delta / length if length else delta


def challenge(folder, name, zero, times, centres, sides):
    pins = {f: h for h, f in map(str.split, (PARENT / "audio.sha256").read_text().splitlines())}
    path = folder / name
    verified(path, pins[name])
    audio, rate = sf.read(path, start=zero, frames=MINUTE)
    if rate != 16000 or audio.shape != (MINUTE, 4):
        raise ValueError("audio format")
    a, b = centres
    left, right = sides
    maximum = max(abs(audio[t - 24 : t + 24]).max() for t in (a, b, *left, *right))
    short, long = sorted(q - p for p, q in sides)
    rejects = [(long - 64) * (1400 - v) > (short + 64) * (1400 + v) for v in (15, 30)]
    print(name, "A,B centres and flanks (file samples)", [t + zero for t in (a, b, *left, *right)])
    print("spans", short, long, "reject", rejects, "peak", round(float(maximum), 6))
    false = [t + b - a for t in times if abs(t - a) > 1600]
    false = [s for s in false if 40 <= s <= MINUTE - 40 and min(abs(s - t) for t in (b, *right)) > 1600]
    templates = np.stack([waveform(audio, t) for t in (*left, *right)])
    offsets = np.arange(-16, 17)
    cuts = np.stack([[waveform(audio, t + k) for k in offsets] for t in [b, *false]])
    scores = np.abs(cuts @ templates.T)
    print("grid A B shift ties-or-higher/decoys highest-decoy")
    for label, mask in (
        ("even", offsets % 2 == 0),
        ("odd", offsets % 2 == 1),
        ("both", np.ones_like(offsets, dtype=bool)),
    ):
        rival = scores[0, mask, :2].max()
        own = scores[:, mask, 2:].max(axis=2)
        best = own.max(axis=1)
        n = int((best[1:] >= best[0]).sum())
        print(
            label,
            f"{rival:.6f} {best[0]:.6f}",
            offsets[mask][own[0].argmax()],
            f"{n}/{len(false)}",
            f"{best[1:].max(initial=0):.6f}",
        )
        if label == "even":
            threshold = best[0]
    print("pooled at even threshold", int((best[1:] >= threshold).sum()))
    return bool(maximum < 0.999 and rejects[0] and len(false) >= 19 and n == 0 and best[0] > rival)


def run(folder):
    cases, data = panel(folder)
    lines = (PARENT / "echo-cases.txt").read_text().splitlines()[26:]
    peaks = {int(i): rest for i, *rest in map(str.split, lines)}
    disjoint = {
        int(r[0])
        for r in map(str.split, (PARENT / "audio-result.txt").read_text().splitlines()[1:25])
        if r[3] == "1"
    }
    rows = []
    print("case date arm A-index state issue last period correction (minute samples)")
    for i, (row, (zero, close, control)) in enumerate(cases, 1):
        day, f, minute, g, target, ids = row[:6]
        dev = int(target)
        files = {384: f, 705: g}
        tracks = recount.block(data[dev][1][files[dev]], zero)[0]
        w1, r1, w2, r2 = map(int, ids.split("/"))
        for arm, pair in (("near", close), ("far", control)):
            for j, (aid, bid) in enumerate(((r1, r2), (r2, r1))):
                a, b = pair[j], pair[1 - j]
                state, cue, last, p = decision(tracks[aid], tracks[bid], a.centre)
                flag = "-"
                if arm == "near" and state == "skip":
                    flag = check_skip(peaks.get(i), a, b, zero, cue, last, p)
                print(i, day, arm, j + 1, state, cue, last, p, flag)
                rows.append((i, day, arm, state, flag))
                if (i, arm, j) == (7, "near", 0):
                    corrected = flag.startswith("2ms")
                    wzero = int(minute) * MINUTE
                    witness = recount.block(data[384][1][f], wzero)[0]
                    sides = [
                        (list(witness[k])[m.i - 1], list(witness[k])[m.i + 1]) for k, m in ((w1, a), (w2, b))
                    ]
                    x, y, u, v = map(int, peaks[i])
                    if (x, y) != (a.witness + wzero, b.witness + wzero):
                        raise ValueError("case 7 orientation")
                    tests = [
                        (f"AMAR384.{f}.flac", wzero, witness[w1], (x - wzero, y - wzero), sides),
                        (f"AMAR705.{g}.flac", zero, tracks[aid], (u - zero, v - zero), [a.flanks, b.flanks]),
                    ]
    for arm in ("near", "far"):
        print(arm, sorted(Counter(s for _, _, a, s, _ in rows if a == arm).items()))
    print("date near-continue near-skip far-continue far-skip corrected2ms corrected1ms")
    dates = sorted({r[1] for r in rows})
    for label in dates + ["all", "disjoint"]:
        group = [r for r in rows if label in ("all", r[1]) or label == "disjoint" and r[0] in disjoint]
        print(
            label,
            *(sum(r[2:4] == (a, s) for r in group) for a in ("near", "far") for s in ("continue", "skip")),
            sum(r[4].startswith("2ms") for r in group),
            sum("ms@" in r[4] for r in group),
        )
    raw = [challenge(folder, *test) for test in tests]
    print("case 7 timing, waveform gates", corrected, raw)


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
