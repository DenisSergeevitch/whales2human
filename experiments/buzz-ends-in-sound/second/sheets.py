"""Sheets for independent eyes. Every sound of the last clicks of a buzz is a small picture of its own, numbered at random and without its time. Real ends and planted ones, whose clicks are known, are mixed.

Upper half of a picture: the four hydrophones in four colours, shifted so that a sound from the whale's side coincides. Lower half: their sum (black) over the mean sum of this whale (orange). Top row: six clicks of this whale from a little earlier.
All sounds are shown from a click of the network, drawn at random from the seventh to the twelfth before the end, to 0.2785 s after its last one, if they are not much weaker than the clicks of the whale: up to 10 dB weaker from its side, 12 dB by its shape, 8 dB from anywhere.
Usage: python3 sheets.py FIRST NEW sperm-whale-dialogues.csv BUZZES OUT KEY sheets.txt [public]     (needs Pillow; a line of sheets.txt is an id, or an id, a way of planting and a kind: A012 other calls). The times go to KEY, and nobody opens them before all labels are there. For real ends the key does not say what the program took.
An empty line in sheets.txt ends a lot. The sheets of a lot are shuffled and lie in a folder of their own, and every agent gets one lot, so nobody sees the same place twice.
For ends that nobody has read: only after the plan is public."""
import json
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import net
import reader
from ends import both, follow
from four import HERE
from plants import CUT, plant, turned, voice
from scene import db, shape, sums, tops
from score import sing

W, H, COLS, PRE, POST, FINE, BACK, MOST = 250, 150, 6, 115, 340, 2, (7, 12), 60      # size of a picture, pictures in a row, samples before and after (1.2 and 3.5 ms), finer drawing, clicks looked back, pictures on a sheet
INK = [(31, 119, 180), (214, 39, 40), (44, 160, 44), (148, 103, 189)]


def moments(s, c, back):
    ref = c[-back - 12:-back]
    d, pad = s.aim(ref), 480
    a, b = c[-back] - 480, min(s.n - 900, c[-1] + int(.2785 * s.rate))
    n, w = b - a, np.array([s.y[k, a - pad + d[k]:b + pad + d[k]] for k in range(4)], float)
    tot, tog = (w * w).sum(0), w.sum(0) ** 2 / 4
    T, G, Q = (sums(v, 48)[pad - 48:pad - 48 + n] for v in (tot, tog, np.maximum(tot - tog, 0) / 3))
    beam = np.median([s.beam_at(d, k)[0] for k in ref])
    all_ = np.median([(s.y[:, k + s.behind - 48:k + s.behind + 48].astype(float) ** 2).sum() for k in ref])
    _, h, like = s.compare(shape(s, ref[-5:]), a, b)
    high = np.median([s.loud(k) for k in ref[-5:]])
    side, alike, loud, got = np.where(db(G) - db(Q) > 2, db(G / beam), -99), np.where(like > .35, 2 * db(np.maximum(h, 1e-9) / high), -99), db(T / all_), []
    # first everything that could come from the whale's side or has its shape, then whatever else is loud; nearer than 5 ms to a picture already taken: left out
    for group in (((side, -10, s.behind), (alike, -12, 0)), ((loud, -8, s.behind),)):
        for v, i in sorted(((float(v[i]), i - o) for v, least, o in group for i in tops(v, least, s.deaf // 2)), reverse=True):
            if all(abs(i - j) >= 480 for j in got):
                got.append(i)
    return d, ref, [a + i for i in got if 0 <= i < n][:MOST]


def panel(s, k, d, mean, top, text):
    im = Image.new("RGB", (W * FINE, H * FINE), "white")
    g, x = ImageDraw.Draw(im), lambda i: 4 * FINE + i * (W - 8) * FINE / (PRE + POST)
    w = np.array([s.y[c, k - PRE + d[c]:k + POST + d[c]] for c in range(4)], float)
    for c in range(4):
        y = np.clip(w[c] / top[0], -1, 1)
        g.line([(x(i), (46 - 40 * y[i]) * FINE) for i in range(0, PRE + POST, 3)], fill=INK[c], width=FINE)
    for v, ink, wide in ((mean, (255, 150, 30), 3 * FINE), (w.sum(0), "black", FINE)):
        y = np.clip(v / top[1], -1, 1)
        g.line([(x(i), (118 - 29 * y[i]) * FINE) for i in range(0, PRE + POST, 3)], fill=ink, width=wide)
    g.rectangle([0, 0, W * FINE - 1, H * FINE - 1], outline=(190, 190, 190))
    g.text((6 * FINE, 2 * FINE), text, fill="black", font_size=13 * FINE)
    return im.resize((W, H), Image.LANCZOS)


def sheet(job):
    import rulers
    name, out, folder, r, how, nets, C, B, V = job
    s, middle, own, n, c = follow(folder, r, nets)
    rng, true = np.random.default_rng(zlib.crc32((name + r["id"]).encode())), None
    if how:
        way, kind = how
        call, buzz = rulers.rhythms(C, B, float(np.median(np.diff(middle))) / s.rate, s.deaf / s.rate, rng)
        L = call if kind == "calls" else buzz
        gaps, odd, levels = L[rng.integers(len(L))][1], 1 + int(rng.integers(3)), np.zeros(CUT)
        others = [v for i, _, v in V if i != r["id"]]
        v = turned(voice(s, c[:-CUT]), rng) if way == "turned" else others[rng.integers(len(others))] if way in ("other", "drift") else None
        if way in ("other", "turned"):
            levels[-odd:] = rng.uniform(-6, 6, odd)
        s, new = plant(s, c, gaps, rng, "strange" if way in ("other", "turned") else way, v, odd, levels)
        true = [int(k) for k in new]
        c = reader.Reader(s, own, nets).follow(c[:-CUT], len(c) + 25)
    back = int(rng.integers(BACK[0], BACK[1] + 1))
    d, ref, at = moments(s, c, back)
    add = lambda k, a, b: sum(s.y[e, k + a + d[e]:k + b + d[e]] for e in range(4))
    mean = np.mean([add(k, -PRE, POST) for k in ref], 0)
    top = 1.35 * np.median([max(np.abs(s.y[e, k - 40 + d[e]:k + 120 + d[e]]).max() for e in range(4)) for k in ref]), 1.35 * np.median([np.abs(add(k, -40, 120)).max() for k in ref])
    usual, order = np.median([s.beam_at(d, k)[0] for k in ref]), rng.permutation(len(at))
    im = Image.new("RGB", (W * COLS, H * (1 + int(np.ceil(len(at) / COLS))) + 24), "white")
    ImageDraw.Draw(im).text((6, 4), f"{name}   top row: six clicks of this whale from a little earlier   ·   numbered: sounds to judge, in random order", fill="black", font_size=15)
    for j, k in enumerate(ref[-6:]):
        im.paste(panel(s, k, d, mean, top, "this whale"), (j * W, 24))
    for j, i in enumerate(order):
        im.paste(panel(s, at[i], d, mean, top, f"{j + 1}   {db(s.beam_at(d, at[i])[0] / usual):+.0f} dB"), (j % COLS * W, 24 + H * (1 + j // COLS)))
    im.save(out / f"{name}.png", optimize=True)
    return dict(name=name, id=r["id"], planted=how, sounds=[round(at[i] / s.rate, 5) for i in order], truth=[round(k / s.rate, 5) for k in true] if true else None)


if __name__ == "__main__":
    import rulers
    first, new, calls, buzzes, out, key, ids = sys.argv[1:8]
    unread = {r["id"] for r in reader.rows(HERE / "ends.csv") if r["read_before"] == "0"}
    if sys.argv[8:] != ["public"] and any(line.split()[:1] and line.split()[0] in unread for line in open(ids)):
        sys.exit("This would draw ends that nobody has read. Only after the plan is public: add the word public at the end")
    out, key, N = Path(out), Path(key), net.Networks()
    out.mkdir(parents=True, exist_ok=True), key.mkdir(parents=True, exist_ok=True)
    series = {r["id"]: (f, r) for f, r, _ in both(first, new)}
    rng, want = np.random.default_rng(31), []
    for n, lot in enumerate(open(ids).read().strip().split("\n\n"), 1):
        lot = [(q[0], tuple(q[1:]) or None) for q in map(str.split, lot.splitlines())]
        want += [(out / f"lot_{n}", *lot[i]) for i in rng.permutation(len(lot))]
        (out / f"lot_{n}").mkdir(exist_ok=True)
    C, B = rulers.calls(calls), rulers.buzzes(buzzes)
    with Pool(8) as p:
        V = [v for v in p.map(sing, [series[i] for i in sorted(series)[:143:6]], chunksize=1) if v]
        o = p.map(sheet, [(f"sheet_{n + 1:02d}", folder, *series[i], how, N.of(reader.day(series[i][1])), C, B, V) for n, (folder, i, how) in enumerate(want)], chunksize=1)
    json.dump(o, open(key / "key.json", "w"))
    print(f"{len(o)} sheets, {sum(len(x['sounds']) for x in o)} sounds")
