"""How the networks have learned. Not needed to read an end: nets.json holds the result.

Ends of known rhythm are planted into every series of the first list (plants.py), in the place of its last twelve clicks. At every step the clicks so far are taken as heard, every candidate moment is described by the 23 numbers of scene.py, and the label says whether it is a click of this whale. Real clicks from the middle to twelve before the end are added, and with them the sounds of the 0.28 s after each. Of the twelve last clicks themselves nothing is planted or copied.
Five networks, each without one fifth of the days. The voices that are lent to other whales stay within a heap, too.

python3 learn.py examples PIECES sperm-whale-dialogues.csv BUZZES examples.npz      about five minutes on eight cores, 1.2 million examples
python3 learn.py train examples.npz                                                 half a minute, writes nets.json and says how often a step is right on days that a network has not heard"""
import sys
import zlib
from multiprocessing import Pool

import numpy as np

import net
import reader
import teacher
from four import HERE
from plants import CUT, plant, turned, voice
from scene import Scene

FIRST = HERE.parent / "series.csv"
WAYS = ("mean", "neighbours", "other", "turned", "drift")       # other: the voice of another whale; turned: the own voice through a short random filter; both from the side of this whale
ROUNDS, REAL, HIT, STALE = 4, 40, 115, 900                      # planted ends of each way; real steps; a candidate within 1.2 ms of a click is that click; nearer than 9 ms to a click already heard: left out


def sing(job):
    folder, r = job
    z = reader.ready(folder, r)
    return (r["id"], reader.day(r), voice(z[0], z[1])) if z else None


def settle(s, places):
    """Every click to the place where its shape is most like the five before it, as the reader does."""
    q, out = reader.Reader(s, None, None), list(places[:5])
    for k in places[5:]:
        out.append(q.place(out, k))
    return out


def examples(job):
    import rulers
    folder, r, C, B, V, heap = job
    z = reader.ready(folder, r)
    if z is None:
        return None
    s, m, own = z
    x = float(r["start_s"]) - int(r["first_sample"]) / 16000
    c = settle(s, teacher.places(f"{folder}/{r['id']}.wav", x, x + float(r["end_s"]) - float(r["start_s"]), float(r["middle_gap_ms"]) / 1000))
    if len(c) < len(m) + CUT or c[-1] + int(1.12 * s.rate) > s.n:
        return None
    rng, f = np.random.default_rng(zlib.crc32((r["id"] + "examples").encode())), heap[reader.day(r)]
    call, buzz = rulers.rhythms(C, B, float(np.median(np.diff(m))) / s.rate, s.deaf / s.rate, rng)
    L = [g for _, g in call] + [g for _, g in buzz]
    if len(L) < 6:
        return None
    voices, own_voice, X, Y, W, n = [v for i, d, v in V if heap[d] == f and i != r["id"]], voice(s, c[:-CUT]), [], [], [], 0

    def note(sound, places, true, kind, left):
        nonlocal n
        q = Scene(sound, places, own)
        if not q.ok:
            return
        true = np.asarray(true)
        ahead, past = true[true > places[-1] + HIT], true[true <= places[-1] + HIT]
        for i in q.candidates():
            at = q.a + i
            mine = len(ahead) > 0 and np.abs(ahead - at).min() <= HIT
            if mine or not len(past) or np.abs(past - at).min() >= STALE:
                X.append(q.numbers(i))
                Y.append(mine)
                W.append((n, kind, left))
        n += 1
    for way, name in enumerate(WAYS):
        for turn in range(ROUNDS):
            odd = 1 + turn % 3
            v = None if way < 2 else turned(own_voice, rng) if name == "turned" else voices[rng.integers(len(voices))]
            levels = rng.normal(0, 2, CUT)
            if way > 1:
                levels[-odd:] = rng.uniform(-8, 8, odd)
            z, new = plant(s, c, L[rng.integers(len(L))], rng, "strange" if name in ("other", "turned") else name, v, odd, levels)
            true, places = np.r_[c[:-CUT], new], list(c[:-CUT])
            for j in range(CUT + 1):
                note(z, places, true, way, CUT - j)
                if j < CUT:
                    places.append(int(new[j]))
    # real clicks; steps where the gap jumps are left out, a click may be missing there
    gaps = np.diff(c)
    good = [i for i in range(8, len(c) - CUT - 1) if .6 < gaps[i - 1] / np.median(gaps[max(0, i - 6):i + 5]) < 1.6]
    for i in rng.choice(good, min(REAL, len(good)), replace=False) if good else []:
        note(s, c[:i], c, len(WAYS), 1)
    return r["id"], reader.day(r), np.array(X, np.float32), np.array(Y, bool), np.array(W, np.int32)


def right(first_ok, Y, end, start, group):
    """A step is right if the first moment that the network accepts is a click of the whale, and after the last click if it accepts nothing."""
    first = np.full(len(start), len(Y))
    idx = np.flatnonzero(first_ok)
    np.minimum.at(first, group[idx], idx)
    found, hit = first < len(Y), np.zeros(len(start), bool)
    hit[found] = Y[first[found]]
    return np.where(end[start], ~found, hit)


if __name__ == "__main__":
    R = reader.rows(FIRST)
    heap = net.heaps([reader.day(r) for r in R])
    if sys.argv[1] == "examples":
        import rulers
        folder, C, B = sys.argv[2], rulers.calls(sys.argv[3]), rulers.buzzes(sys.argv[4])
        with Pool(8) as p:
            V = [v for v in p.map(sing, [(folder, r) for r in R[::2]], chunksize=1) if v]
            o = [x for x in p.map(examples, [(folder, r, C, B, V, heap) for r in R], chunksize=1) if x]
        size = [len(x[3]) for x in o]
        np.savez_compressed(sys.argv[5], X=np.concatenate([x[2] for x in o]), Y=np.concatenate([x[3] for x in o]), W=np.concatenate([x[4] for x in o]), who=np.repeat(np.arange(len(o)), size), days=np.array([x[1] for x in o]))
        print(f"{len(o)} series, {sum(size)} examples, {sum(int(x[3].sum()) for x in o)} of them clicks of the whale")
    else:
        z = np.load(sys.argv[2])
        X, Y, who, (n, kind, left) = z["X"], z["Y"], z["who"], z["W"].T
        f_of = np.array([heap[d] for d in z["days"]])[who]
        start = np.flatnonzero(np.r_[True, (np.diff(n) != 0) | (np.diff(who) != 0)])
        group, end, changed = np.cumsum(np.isin(np.arange(len(Y)), start)) - 1, left == 0, np.isin(kind, (2, 3, 4)) & (left <= 3)
        weight = np.where(end, 2., np.where(changed, 3., 1.)).astype(np.float32)
        nets, score = [], np.zeros(len(Y), np.float32)
        for f in range(5):
            k = f_of != f
            nets.append(net.train(X[k], Y[k], weight[k], f))
            score[~k] = net.run(nets[-1], X[~k])
        net.save(nets, heap)
        a = start
        for limit in (0., 1., 2.):
            r = right(score >= limit, Y, end, start, group)
            print(f"limit {limit:g}: right on unheard days: real clicks {r[kind[a] == 5].mean():.1%}, planted {r[(kind[a] < 5) & ~end[a] & ~changed[a]].mean():.1%}, planted with another voice {r[changed[a] & ~end[a]].mean():.1%}, silence after the end {r[end[a]].mean():.1%}")
