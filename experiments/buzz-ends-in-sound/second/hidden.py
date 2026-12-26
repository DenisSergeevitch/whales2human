"""Counted after the reading: could one hidden click have made an unsteady end steady? The idea is from an agent who tried to refute the result, the yardstick from another one.

In an end that is not steady we look for the places where one more click of the whale would make it steady, every 2 ms among the last clicks and up to 0.2785 s after the last one. At each of them we add a copy to the sound, one at a time, and let the program go on from the click before it. A copy is found if the program takes it for the next click, to 1.2 ms.
Three kinds of copy: usual (the mean of the last six clicks, as loud as they are at the median), weaker (the same, 6 dB weaker), changed (another voice from the side of this whale, up to 8 dB louder or weaker, as in the planted ends).

python3 hidden.py FIRST NEW                                                    the 30 finished ends that are not steady, two minutes on seven cores. Writes hidden.csv
python3 hidden.py yardstick FIRST NEW sperm-whale-dialogues.csv BUZZES         the same with the usual copy in planted ends of two kinds, up to four of each in the places of the 44 finished ends, five minutes. Writes hidden-yardstick.csv
    broken   calls that are steady in truth, and in the reading exactly one of the last clicks is lost and nothing foreign is taken
    uneven   buzzes that are not steady in truth and are read without any error"""
import csv
import sys
import zlib
from multiprocessing import Pool

import numpy as np

import net
import reader
from ends import both, follow
from four import A, B, HERE
from plants import CUT, from_side, plant, turned, voice
from score import CHANGED, FINISHED, SAME, WAYS, last_gap, sing
from steps import pattern

LONG, STEP = 384, 192                   # samples of 96 kHz: a copy ends 4 ms after its place, places are 2 ms apart
EACH, TRIES = 4, 80                     # yardstick: ends of each kind wanted in a place, and planted at most


def search(s, clicks, own, nets, rng, kinds):
    """For each kind of copy: how many places there are, and at how many of them the copy is found."""
    at = [t for t in range(clicks[-7] + s.deaf, min(clicks[-1] + int(.2785 * s.rate), s.n - LONG - 900), STEP) if np.abs(clicks - t).min() >= s.deaf and pattern(np.sort(np.r_[clicks, t])) == "1111"]
    edge = np.ones(A + LONG)
    edge[:30], edge[-30:] = np.linspace(0, 1, 30), np.linspace(1, 0, 30)
    size = lambda w: np.sqrt((w[:, :A + B] ** 2).sum())
    usual, loud, v = np.mean([s.y[:, k - A:k + LONG] / s.loud(k) for k in clicks[-6:]], 0), np.median([s.loud(k) for k in clicks[-6:]]), voice(s, clicks)
    out = []
    for kind in kinds:
        found = 0
        for t in at:
            before = clicks[clicks < t]
            w = from_side(s, list(before), turned(v, rng), LONG) if kind == "changed" else usual
            level = {"usual": 1., "weaker": .5, "changed": 10 ** (rng.uniform(-8, 8) / 20)}[kind]
            y = s.y.copy()
            y[:, t - A:t + LONG] += (w / size(w) * loud * level * edge).astype(np.float32)
            z = type(s)(y, s.deaf)
            z.behind = s.behind
            k = reader.Reader(z, own, nets).next(list(before))
            found += k is not None and abs(k - t) <= SAME
        out.append((kind, len(at), found))
    return out


def real(job):
    folder, r, nets = job
    s, middle, own, n, c = follow(folder, r, nets)
    return [(r["id"], *x) for x in search(s, np.array(c), own, nets, np.random.default_rng(zlib.crc32(f"{r['id']} hidden".encode())), ("usual", "weaker", "changed"))]


def planted(job):
    import rulers
    folder, r, nets, C, Z, V, heap = job
    s, middle, own, n, c = follow(folder, r, nets)
    day, mine, out = reader.day(r), voice(s, c[:-CUT]), []
    voices = [v for i, d, v in V if i != r["id"] and (day not in heap or heap.get(d) == heap[day])]
    for want in ("broken", "uneven"):
        rng, got = np.random.default_rng(zlib.crc32(f"{r['id']} {want} yardstick".encode())), 0
        call, buzz = rulers.rhythms(C, Z, float(np.median(np.diff(middle))) / s.rate, s.deaf / s.rate, rng)
        L = call if want == "broken" else buzz
        for _ in range(TRIES):
            if got == EACH:
                break
            way, gaps = WAYS[rng.integers(len(WAYS))], L[rng.integers(len(L))][1]
            odd, v, levels = 1 + int(rng.integers(3)), None, None
            if way in CHANGED:
                v, levels = turned(mine, rng) if way == "turned" else voices[rng.integers(len(voices))], np.zeros(CUT)
                levels[-odd:] = rng.uniform(-8, 8, odd)
            z, new = plant(s, c, gaps, rng, "strange" if way in ("other", "turned") else way, v, odd, levels)
            q = reader.Reader(z, own, nets)
            g, true = np.array(q.follow(c[:-CUT], len(c) + 25)), np.r_[c[:-CUT], new]
            if not (q.silent(list(g)) and last_gap(g, middle) >= FINISHED) or pattern(g) == "1111":
                continue
            lost = sum(np.abs(g - k).min() > SAME for k in true[-7:])
            foreign = sum(np.abs(true - k).min() > SAME for k in g[g >= true[-7] - SAME])
            if foreign or (pattern(true), lost) != ("1111", 1) and want == "broken" or want == "uneven" and lost:
                continue
            got += 1
            out.append((r["id"], want, way, *search(z, g, own, nets, rng, ("usual",))[0][1:]))
    return out


if __name__ == "__main__":
    yard = sys.argv[1] == "yardstick"
    folders, N = sys.argv[1 + yard:3 + yard], net.Networks()
    ends = {r["id"]: r["steady"] == "1" for name in ("again.csv", "read.csv") for r in reader.rows(HERE / name) if r["finished"] == "1"}
    series = both(*folders)
    with Pool(7) as p:
        if yard:
            import rulers
            C, Z = rulers.calls(sys.argv[4]), rulers.buzzes(sys.argv[5])
            V = [v for v in p.map(sing, [(f, r) for f, r, _ in series[:143:4]], chunksize=1) if v]
            out = p.map(planted, [(f, r, N.of(reader.day(r)), C, Z, V, N.heap) for f, r, _ in series if r["id"] in ends], chunksize=1)
        else:
            out = p.map(real, [(f, r, N.of(reader.day(r))) for f, r, _ in series if ends.get(r["id"]) is False], chunksize=1)
    with open(HERE / ("hidden-yardstick.csv" if yard else "hidden.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("id kind way places found" if yard else "id copy places found").split())
        w.writerows(line for end in out for line in end)
    print(sum(map(len, out)), "lines")
