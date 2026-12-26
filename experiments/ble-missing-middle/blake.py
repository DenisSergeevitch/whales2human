"""Apply the two four-channel tests to the original Blake examples. No known truth here."""

import csv
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import cancel
from predict import TABLES, Test, clicks, delays
from recount import checked


def sensitivity(rows):
    """Post hoc. The shifted matches need not come from the original strata."""

    def stratum(r):
        return r["file384"], r["minute"], r["file705"], r["target"], r["ids"]

    keys = {stratum(r) for r in rows if r["shift"] == "0"}
    for s in ["120", "-120"]:
        part = [r for r in rows if r["shift"] == s and stratum(r) in keys]
        print("common strata", s, len(part), "pairs, gaps", *(sum(r[c] != "0" for r in part) for c in "gu"))


def run(folder, raw):
    cases = checked(folder)
    files = {f: h for h, f in (s.split() for s in (HERE / "audio.sha256").read_text().splitlines())}
    for name, sha in files.items():
        audio.check(raw / name, sha)
    audio.check(TABLES / "recorders.csv", re.findall(r"[a-f0-9]{64}", (HERE / "audio-plan.md").read_text())[1])
    with (TABLES / "recorders.csv").open() as f:
        devices = {r["recorder"]: r for r in csv.DictReader(f)}
    names = {"384": "BLE2018-384", "705": "BLE2019-705"}
    marks = {}
    for unit, dev in names.items():
        stamps = [s.split(".")[1] for s in files if s.startswith("AMAR" + unit + ".")]
        marks[unit] = clicks(folder, dev, stamps)

    placements, seen = [], set()
    spatial = []
    clipping = []
    print("Pair both reversed +120 -120 flanks    post hoc: 32 and 48 sample lag margins, local gap masks")
    for i, (r, (origin, pair, control)) in enumerate(cases, 1):
        unit = r[4]
        stamp = r[1 if unit == "384" else 3]
        path = raw / f"AMAR{unit}.{stamp}.flac"
        rec = devices[names[unit]]
        table = marks[unit][stamp]
        a, b = [delays(rec, *(table[origin + t] for t in mark.flanks)) for mark in pair]
        centre = origin + round(sum(mark.centre for mark in pair) / 2)

        def clip(at, half=128, source=path):
            data = sf.read(source, start=at - half, frames=2 * half, dtype="float64")[0]
            clipping.append(np.count_nonzero(abs(data) >= 0.999))
            return data

        test = Test(a, b)
        direct = test.decide(clip(centre))
        reversed_b = Test(a, -b).decide(clip(centre))
        early, late = [test.decide(clip(centre + d)) for d in (-1920, 1920)]
        ca, cb = [
            cancel.response(lag, [clip(origin + t, 64) for t in mark.flanks])
            for lag, mark in zip((a, b), pair, strict=True)
        ]
        y = cancel.spectra(clip(centre, 64))
        flags = [cancel.decide(y, ca, cb), cancel.decide(y, ca, cb.conj())]
        flags.extend(cancel.decide(cancel.spectra(clip(centre + d, 64)), ca, cb) for d in (1920, -1920))
        flank = []
        for point in pair:
            for t in point.flanks:
                seen.add((path, t + origin))
                # Translate both predictions before rounding their midpoint.
                mid = origin + round(sum(p.centre for p in pair) / 2 + t - point.centre)
                flank.append(test.decide(clip(mid)))
                flags.append(cancel.decide(cancel.spectra(clip(mid, 64)), ca, cb))
        spatial.append((i, abs(pair[0].centre - pair[1].centre), *flags))
        placements.extend(flank)
        margins = [audio.margins(path, origin, pair, w) for w in (32, 48)]
        gaps = []
        for event in (pair, control):
            mask = 0
            for k, mark in enumerate(event):
                target = int(r[5].split("/")[2 * k + 1])
                if not any(
                    abs(t - origin - mark.centre) <= 192 and z["whale"] == target and not z["echo"]
                    for t, z in table.items()
                ):
                    mask |= 1 << k
            gaps.append(mask)
        print(f"{i:4}", direct, reversed_b, late, early, flank, *margins, *gaps)
    print("Both at flank placements", placements.count(1), "of", len(placements), "unique flank peaks", len(seen))
    with (HERE / "cases.csv").open() as f:
        sensitivity(list(csv.DictReader(f)))
    print("Cancellation: pair separation(samples) both conjugate +120 -120 four flanks")
    for row in spatial:
        print(*row)
    print("Clipping, sample-channel exceedances across", len(clipping), "reads", sum(clipping))
    for short in (True, False):
        part = [r for r in spatial if (r[1] < 64) == short]
        print(
            "Under 4ms" if short else "Rest",
            len(part),
            "pairs, positives by column",
            *[c.count(1) for c in list(zip(*part))[2:]],
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
