"""First lock cross-buoy predictions on A/B/C. Then seek independent D marks by flanks alone."""
import csv
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
from pulse import CONE, START, STOP, Probe, classify, detect, link, predictions, trains

CLOCKS = ("q", "half", "linear", "mirror", "early", "late")
METHODS = CLOCKS + ("reverse",)
GAP_FIELDS = ("date target witness keep wP wA wM wB wN p a b n".split() +
              ["at_" + k for k in CLOCKS] + list(METHODS) +
              "offset power min_corr top veto below clear shifted short".split())


def save(path, rows, fields=None):
    with path.open("w", encoding="ascii", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def within(marks, t, u=None):
    i, j = marks.t.searchsorted([t-64, t+65])
    if u is None:
        return j > i
    return int(np.any(marks.u[i:j] @ u >= CONE))


def paired(date, waves):
    marks = {d: detect(x) for d, x in waves.items()}
    sequences = {d: list(trains(m)) for d, m in marks.items()}
    for dest, target in marks.items():
        probe = None
        used = {shift: set() for shift in (0, -5, 5)}
        counts, gaps = [], []
        for src in sorted(set(marks) - {dest}):
            seq = sequences[src]
            anchors = np.count_nonzero((marks[src].t >= START) & (marks[src].t < STOP))
            trials, links, _ = link(seq, target)
            c = dict(date=date, target=dest, witness=src, target_marks=len(target.t),
                     anchors=anchors, trains=len(seq), trials=trials, unique=len(links))
            for shift, name in [(-5, "minus5"), (5, "plus5")]:
                _, decoys, _ = link(seq, target, shift)
                keys = {t[1:3] for _, t, _, _ in decoys}
                c[name] = len(decoys)
                c["kept_" + name] = len(keys - used[shift])
                used[shift].update(keys)
            c.update(duplicate=0, crowded=0, visible=0, gaps=0)
            c.update({"seen_" + k: 0 for k in METHODS})
            c.update({"time_" + k: 0 for k in CLOCKS})
            for w, t, a, b in links:
                keep = int(t[1:3] not in used[0])
                used[0].add(t[1:3])
                inside = classify(target, a, b)
                kind = ("gaps", "visible", "crowded")[min(2, len(inside))]
                c[kind if keep else "duplicate"] += 1
                if len(inside) > 1 or (not keep and len(inside)):
                    continue
                if probe is None:
                    probe = Probe(waves[dest])
                v = (target.v[a] + target.v[b]) / 2
                times = predictions(w, t)
                scores = {k: probe.score(z, v) for k, z in times.items()}
                scores["reverse"] = probe.score(times["q"], -v)
                hits = {k: s[0] for k, s in scores.items()}
                if len(inside):
                    for k in METHODS:
                        c["seen_" + k] += hits[k]
                    for k, z in times.items():
                        c["time_" + k] += int(abs(z-inside[0]) <= 64)
                    continue
                clear = int(not any(within(target, times[k]) for k in CLOCKS[:4]))
                row = dict(zip(GAP_FIELDS[:-2], (date, dest, src, keep, *w, *t,
                                            *times.values(), *hits.values(), *scores["q"][1:],
                                            probe.below(times["q"]), clear), strict=True))
                gaps.append(row)
            assert c["unique"] == c["duplicate"] + c["crowded"] + c["visible"] + c["gaps"]
            counts.append(c)
        del probe
        if gaps:
            for key, options in [("shifted", {"pad": 8000}), ("short", {"spacing": 32})]:
                other = detect(waves[dest], **options)
                for r in gaps:
                    u = target.u[target.t.searchsorted(r["a"])]
                    r[key] = within(other, r["at_q"], u)
        yield counts, gaps

THIRD_FIELDS = "date target a b offers state dp da db dn inside m r".split()


def third(date, d, gaps):
    # Only p,a,b,n are visible. Index i replaces the unused middle in each source.
    for target in "ABC":
        flanks = [tuple(int(r[k]) for k in ("p", "a", "b", "n"))
                  for r in gaps if r["date"] == date and r["target"] == target]
        seqs = [np.array([p, a, i, b, n]) for i, (p, a, b, n) in enumerate(flanks)]
        trials, links, offers = link(seqs, d)
        matched = {w[2]: (t, j, k) for w, t, j, k in links}
        counts = dict(date=date, target=target, d_marks=len(d.t), gaps=len(seqs),
                      trials=trials, unique=len(links), minus5=len(link(seqs, d, -5)[1]),
                      plus5=len(link(seqs, d, 5)[1]), missing=0, ambiguous=0,
                      zero=0, single=0, crowded=0)
        rows = []
        for i, (_, a, b, _) in enumerate(flanks):
            row = dict(date=date, target=target, a=a, b=b, offers=offers[i])
            state = "ambiguous" if offers[i] else "missing"
            if i in matched:
                t, j, k = matched[i]
                inside = classify(d, j, k)
                state = ("zero", "single", "crowded")[min(2, len(inside))]
                row.update(zip(("dp", "da", "db", "dn"), t))
                row["inside"] = len(inside)
                if state == "single":
                    m = int(inside[0])
                    row["m"] = m
                    row["r"] = round(a + (b-a)*(m-t[1])/(t[2]-t[1]))
            counts[state] += 1
            row["state"] = state
            rows.append(row)
        yield counts, rows


def main(cache, mode, folder):
    assert not cache.is_relative_to(HERE.parents[1])
    counts, detail = [], []
    if mode == "third":
        gaps = [r for r in audio.rows(cache / "gaps.csv") if r["keep"] == "1"]
    elif mode != "pairs":
        raise ValueError("choose pairs or third")
    manifest = audio.manifest(folder)
    for date, group in groupby(manifest, lambda row: row["date"]):
        devices = {r["device"]: r for r in group}
        assert sorted(devices) == list("ABCD")
        if mode == "pairs":
            waves = {d: audio.read(cache, devices[d]) for d in "ABC"}
            for summaries, rows in paired(date, waves):
                counts.extend(summaries)
                detail.extend(rows)
        else:
            d = detect(audio.read(cache, devices["D"]))
            for summary, rows in third(date, d, gaps):
                counts.append(summary)
                detail.extend(rows)
        print(mode, date, "complete", flush=True)
    save(cache / (mode+".csv"), counts)
    if mode == "pairs":
        save(cache / "gaps.csv", detail, GAP_FIELDS)
    else:
        save(cache / "matches.csv", detail, THIRD_FIELDS)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2],
         Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE)
