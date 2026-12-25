"""Independent FFmpeg check of the #988 injection grid. Pass DIR [--picks FILE] [--rows]."""
import argparse
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from may_arrival_check import S, intervals, load, picks, sample

CUT = 172672249 / 216604069
DELAYS = (180, 300, 420)
GRID = [(0, 0)] + [(d, g) for d in DELAYS for g in (-10, -9, -8, -5, 5, 8, 9, 10)]
BOX = np.ones(31, dtype=np.int64)


def windows(folder, sheet):
    if not sheet or sheet[0].role < 0:
        return
    path = folder / "S04" / (sheet[0].file + ".flac")
    pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path),
                                   "-f", "s16le", "-"])
    x = np.frombuffer(pcm, dtype="<i2")
    marks = [sample(t) for c in sheet for t in c.times]
    for c in sheet:
        a, b, h = map(sample, c.times[:3])
        if any(sum(abs(m-i) <= 1200 for m in marks) != 1 for i in (a, b, h)):
            continue
        centers = (a, b, h, a-1800, a+1800)
        assert min(centers) >= 1020 and max(centers)+600 < len(x)
        yield c, np.array([x[i-1020:i+601] for i in centers], dtype=np.int64)


def mix(w, delay, gain):
    # The extra 420 preceding samples are real history. No circular shift.
    return 10*w[:, 420:] + gain*w[:, 420-delay:1621-delay]


def score(w, delay, gain):
    mixed = mix(w, delay, gain)
    p = np.array([np.convolve(row*row, BOX, "valid") for row in mixed])
    maxima = p.max(axis=1)
    assert min(maxima[:3]) > 0
    traces = p / maxima[[0, 1, 2, 0, 0], None]
    later = np.minimum(traces[1], traces[2])
    return (picks(np.minimum(traces[0], later)),
            np.minimum(traces[3:], later).max(axis=1).tolist())


def accepted(result):
    return [k for k, s in result if s > CUT]


def outcome(choices, d):
    if not all(choices) or max(map(len, choices)) < 2:
        return "none"
    error = min(abs(max(p)-min(p)-d) for p in choices if len(p) == 2)
    return "exact" if not error else "near" if error <= 15 else "other"


def test():
    w = np.zeros((5, 1621), dtype=np.int64)
    w[:3, 1020] = 32767
    w[4, -1] = 32767
    assert not mix(w, 300, 10)[4, :-1].any()
    w[4, -1] = 0
    for d, g in GRID:
        if not d:
            continue
        z, ctrl = score(w, d, g)
        assert z == [(-15, 1.), (d-15, g*g/100)] and ctrl == [0., 0.]
        assert (outcome([accepted(z), [0]], d) == "exact") == (abs(g) >= 9)
    y = np.zeros(1171)
    y[[0, 120, 121]] = 1
    assert accepted(picks(y)) == [-585, -464] and accepted([(0, CUT)]) == []
    assert outcome([[0, 315], [0]], 300) == "near"
    assert outcome([[316, 0], [0]], 300) == "other"
    assert outcome([[0, 300], []], 300) == "none"


def run(folder, output, details):
    test()
    sheets, files = load(folder)
    pauses = list(intervals(sheets, files))
    pairs = []
    for w, _, b in pauses:
        if b:
            cues = [c for c in sheets[w.file] if c.role == 0 and 0 <= b.first-c.first < S]
            if cues:
                pairs.append((cues[-1], b))
    assert (len(pauses), sum(bool(p[2]) for p in pauses), len(pairs)) == (258, 248, 53)
    data = dict(p for f in files for p in windows(folder, sheets[f]))
    unmixed = {c: score(w, 0, 0) for c, w in data.items()}
    held = {c for c in data if c.file.startswith("sw143")}
    cal = sorted(x for c, (_, controls) in unmixed.items() if c not in held for x in controls)
    assert len(held) == 169 and len(cal) == 604 and cal[(95*604-1)//100] == CUT
    old = {c: accepted(p) for c, (p, _) in unmixed.items()}

    def group(pair):
        if not all(c in old for c in pair):
            return "collision"
        n = len(old[pair[0]]) * len(old[pair[1]])
        return "missing" if not n else "single" if n == 1 else "challenge"

    assert Counter(map(group, pairs)) == dict(collision=15, missing=26, single=11, challenge=1)
    removed = next((a,b) for a,b in pairs if group((a,b)) == "challenge")
    assert (removed[0].file, removed[0].line, removed[1].line) == ("sw140b_Coda_11", 15, 16)
    pairs.remove(removed)
    assert sum(a.file.startswith("sw143") for a,b in pairs) == 16
    requested = {c for p in pairs for c in p if c in data}
    tsv = []
    print("D gain10 | ordered counts: excluded none other near-only exact | exact by delay",
          "| role hits (other wearer) | anchored available | May23 best/169 decoy/338 | incomplete_exact")
    for d, g in GRID:
        select, guard = {}, Counter()
        for c in sorted(requested | held, key=lambda c: (c.file, c.line)):
            pk, ctrl = score(data[c], d, g)
            select[c] = accepted(pk)
            if c in held:
                guard["best"] += bool(select[c])
                guard["decoy"] += sum(x > CUT for x in ctrl)
            if c in requested:
                (i, u), (j, v) = pk
                tsv.append(f"{c.file}\t{c.line}\t{d}\t{g}\t{i}\t{u:.12f}\t{j}\t{v:.12f}\n")
        count, exact, hits, split = Counter(), Counter(), Counter(), Counter()
        for p in pairs:
            a, b = p
            label = "excluded"
            if group(p) != "collision":
                choices = [select[c] for c in p]
                label = outcome(choices, d or 300)
                # Post-score diagnostic kept separate from accepted pairs.
                if not all(choices):
                    hits["incomplete_exact"] += any(
                        len(v) == 2 and abs(v[0]-v[-1]) == d for v in choices)
                for target in DELAYS:
                    exact[target] += outcome(choices, target) == "exact"
                if label == "exact":
                    for c, ks in zip(p, choices):
                        if max(ks)-min(ks) == (d or 300):
                            hits[c.role] += 1
                            if old[c]:
                                hits["available"] += 1
                                hits["anchored"] += abs(min(ks)-old[c][0]) <= 15
            count[label] += 1
            split[(a.file[:5], group(p), label)] += 1
            if details:
                print(a.file, a.line, b.line, d, g, group(p), label, select.get(a), select.get(b))
        assert sum(count.values()) == 52 and count["excluded"] == 15
        print(d, g, "|", *(count[k] for k in ["excluded", "none", "other", "near", "exact"]),
              "|", *(exact[k] for k in DELAYS), "|", hits[0], hits[1], "|", hits["anchored"],
              hits["available"], "|", guard["best"], guard["decoy"], "|", hits["incomplete_exact"])
        if details or (d == 300 and g in (8, 10)):
            print(dict(split))
    if output:
        output.write_text("".join(tsv))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("folder", type=Path)
    cli.add_argument("--picks", type=Path)
    cli.add_argument("--rows", action="store_true")
    args = cli.parse_args()
    run(args.folder, args.picks, args.rows)
