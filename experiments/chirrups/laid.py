"""Does the reader of T-3250 itself make rows even? Long hunting rows, laid without any change into the practice sound of the Gulf and read by its unchanged program. Only counts are printed, because we found no licence for S429C.

python3 laid.py CLALL.txt SHEET2,SHEET3 KEEP ROWS PROCESSES > laid.txt

CLALL.txt is clall.txt of S429C, SHEET2 and SHEET3 are the two data sheets of S243C. KEEP holds donors.pkl, made by ../own-clicks/donors.py. ROWS: so many rows are laid, we took 200.
Needs NumPy, SciPy, Numba and soundfile. The sound comes from the public archive in pieces."""
import importlib.util
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
UNREAD, LONG, EVEN = 8, 36, 1.15                                     # as in compare.py
LEAST = 43                                                           # gaps of a row that we lay

spec = importlib.util.spec_from_file_location("lay", HERE.parent / "hunts-in-sound" / "lay.py")
lay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lay)


def begin(clall, sheets, keep):
    global ROWS
    lay.start([], lay.curves(sheets), keep, HERE.parent / "own-clicks" / "practice.csv")
    ROWS = [r for r in lay.hunts(clall) if len(r[1]) >= LEAST]


def one(number):
    """the gaps as the program reads them, and those that we laid between the same two clicks"""
    g = np.random.default_rng([77, number])
    gaps = ROWS[number % len(ROWS)][1]
    deployment, stem, at = lay.HOSTS[g.integers(len(lay.HOSTS))]
    near, w = g.uniform(-1.5, 1.5), lay.listen.sea(deployment)
    name, size = lay.listen.files(deployment)[stem]
    piece = min(60., float(np.sum(gaps)) + 8)
    start = float(np.clip(at - 3.5 + near, 0, max(0, w.length(name) - piece - 1)))
    x, t0 = w.sound(name, size, start, start + piece)
    x = np.array(x[int((start - t0) * w.FS):][:int(piece * w.FS)], "f4")
    donor = lay.DONORS[g.integers(len(lay.DONORS))]
    g.integers(len(lay.CONTOURS))
    x, T, _, _ = lay.LAY(x, w, g, donor["clicks"], gaps, lay.stretched(lay.CURVES[g.integers(len(lay.CURVES))], len(gaps) + 1))
    ours = lambda c: sum(np.abs(T - q).min() < lay.made_up.SAME for q in c["t"])
    mine = [c for c in lay.listen.read(x, 0., w)[0] if ours(c) >= max(lay.OURS, len(c["t"]) / 2) and lay.words.opening(np.diff(c["t"])) is not None and np.median(c["db"][:9]) >= lay.LOUD]
    if not mine:
        return None
    t = min(mine, key=lambda c: c["t"][0])["t"]
    return np.diff(t), np.diff(T[(T > t[0] - .002) & (T < t[-1] + .002)])


def tell(name, rows):
    rows = [g[:len(g) - UNREAD] for g in rows if len(g) + 1 >= LONG]
    turn = np.array([np.median(g[-6:]) / np.median(g[2:8]) for g in rows])
    print(f"   {name}: {len(rows)} rows of {LONG} clicks and more, even {np.mean((turn >= 1 / EVEN) & (turn <= EVEN)):.0%}, quicker {np.mean(turn < 1 / EVEN):.0%}, slower {np.mean(turn > EVEN):.0%}")


if __name__ == "__main__":
    clall, sheets, keep, rows, processes = sys.argv[1:]
    with ProcessPoolExecutor(int(processes), initializer=begin, initargs=(clall, sheets.split(","), keep)) as pool:
        got = [r for r in pool.map(one, range(int(rows))) if r]
    print(f"{rows} hunting rows of {LEAST + 1} clicks and more laid into practice sound, {len(got)} read as rows that count")
    tell("as laid", [b for _, b in got])
    tell("as the program reads them", [a for a, _ in got])
