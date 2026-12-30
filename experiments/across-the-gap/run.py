"""Score both transfer directions, including all abstentions and decoy clocks."""
import csv
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
from links import CONE, FS, START, STOP, calibration, classify, detect, link, predictions, trains
from probe import Probe

METHODS = ("q", "half", "linear", "mirror", "early", "late", "reverse")


def score(probe, timing, v):
    results = {k: probe.score(t, v) for k, t in timing.items()}
    results["reverse"] = probe.score(timing["q"], -v)
    return {k: r[0] for k, r in results.items()}, results["q"][1:]


def near(mark, t, u):
    i, j = mark.t.searchsorted([t-64, t+65])
    return int(np.any(mark.u[i:j] @ u >= CONE))


def transfer(key, witness, target, x, cal, origin):
    seqs = list(trains(witness))
    trials, links = link(seqs, target)
    anchors = np.count_nonzero((witness.t >= START) & (witness.t < STOP))
    counts = dict(key, anchors=anchors, trains=len(seqs), trials=trials, unique=len(links),
                  minus5=len(link(seqs, target, -5)[1]), plus5=len(link(seqs, target, 5)[1]),
                  crowded=0, visible=0, gaps=0)
    counts.update({"seen_" + k: 0 for k in METHODS})
    counts.update({"time_" + k: 0 for k in METHODS[:-1]})
    gaps = []
    if links:
        probe = Probe(x, origin)
    for w, t, a, b in links:
        inside = classify(target, a, b)
        if len(inside) > 1:
            counts["crowded"] += 1
            continue
        timing = predictions(w, t)
        v = (target.v[a] + target.v[b]) / 2
        hits, detail = score(probe, timing, v)
        if len(inside):
            counts["visible"] += 1
            for k, success in hits.items():
                counts["seen_" + k] += success
            for k, when in timing.items():
                counts["time_" + k] += int(abs(when - inside[0]) <= 64)
            continue
        counts["gaps"] += 1
        row = dict(pair=key["pair"], target=key["target"])
        row.update(zip(("wP", "wA", "wM", "wB", "wN"), w))
        row.update(zip(("p", "a", "b", "n"), t))
        row.update({"at_" + k: when for k, when in timing.items()})
        row.update(hits)
        row.update(zip(("offset", "power", "min_corr", "fourth", "clip"), detail))
        row["below"] = probe.below(timing["q"])
        gaps.append(row)
    assert counts["crowded"] + counts["visible"] + counts["gaps"] == len(links)
    if gaps:
        del probe
        for k, opts in [("shift", {"pad": 8000}), ("short", {"spacing": 32})]:
            other = detect(x, cal, origin, **opts)
            for row in gaps:
                direction = target.u[target.t.searchsorted(row["a"])]
                row[k] = near(other, row["at_q"], direction)
    return counts, gaps


def pair(number, record, cache, calibrations):
    left, right, delta, old = record
    origins = (0, (325-delta)*FS)
    waves = [audio.read(name, cache).T.astype("f4") / 2**31 for name in (left, right)]
    data = list(zip(waves, calibrations, origins))
    marks = [detect(*args) for args in data]
    for i in range(2):
        key = dict(pair=number, file384=left[8:], file705=right[8:], delta=delta, old=old,
                   target=audio.UNITS[i][-3:])
        yield transfer(key, marks[1-i], marks[i], *data[i])


def save(path, rows):
    with path.open("w", newline="", encoding="ascii") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main(cache):
    assert not cache.is_relative_to(audio.E.parent)
    devices = {r["recorder"]: r for r in audio.rows(audio.INDEX / "recorders.csv")}
    cals = [calibration(devices[k]) for k in audio.UNITS]
    totals, rows = [], []
    for i, record in enumerate(audio.panel(), 1):
        for summary, gaps in pair(i, record, cache, cals):
            totals.append(summary)
            rows.extend(gaps)
        if i % 8 == 0:
            print("scored", i, "file pairs", flush=True)
    save(cache / "counts.csv", totals)
    if not rows:
        raise SystemExit("No linked gaps. Inconclusive.")
    save(cache / "gaps.csv", rows)
    print(len(rows), "gaps across", len(totals)//2, "pairs")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
