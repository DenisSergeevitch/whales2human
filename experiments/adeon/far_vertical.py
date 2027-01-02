"""Does the rough vertical of far.py make the shared course? The far whales again with the vertical that the echoes give.

    python3 far_vertical.py WORK=NAME [...]        WORK holds clicks/ and far.pkl, NAME is an entry of calibration-depth.json

far.py takes the normal of the plane near which far whales lie. calibration-depth.json has the vertical from planes of sound and echo. A tilt turns a common dive into a common drift, so a likeness made by tilt has to fall with the better vertical."""
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import far

HERE = Path(__file__).resolve().parent


def ways(cal, near):
    """The verticals: as published, from echoes, then wrong by 20 degrees from the echo one in six ways"""
    # lander.directions gives a row of delays s the direction s @ T.T. So near["T"].T @ R has to come as near as it can to cal["T"].T (corrected on 28 December 2026 after Codex)
    u, _, v = np.linalg.svd(np.array(near["T"]) @ np.array(cal["T"]).T)
    up = np.array(near["up"]) @ (u @ v)
    out = [cal["up"], up * np.sign(up @ cal["up"])]
    for k in range(6):
        e = np.cross(out[1], np.random.default_rng(k).normal(size=3))
        out.append(np.cos(np.radians(20)) * out[1] + np.sin(np.radians(20)) * e / np.linalg.norm(e))
    return out


def say(name, found):
    def score(f):
        day, x = far.pairs(f)
        if len(day) < 3:
            return f"{len(day)} pairs"
        s, q, N, _ = far.agree(day, *x[:, :3].T)
        return f"{s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {len(day)} pairs, {len(N)} days"
    six = " ".join(f"{far.agree(d, *x[:, :3].T, 10)[0]:+.2f}" for d, x in map(far.pairs, found[2:]) if len(d) > 2)
    print(f"{name:26s} rough vertical {score(found[0])} | echo vertical {score(found[1])} | 20 degrees wrong {six}", flush=True)


def main(args):
    near, everything = json.loads((HERE / "calibration-depth.json").read_text()), {}
    for a in args:
        work, name = a.split("=")
        work, r = Path(work), pickle.load(open(Path(work) / "far.pkl", "rb"))
        site, found = name[:3], []
        paths = sorted((work / "clicks").glob("*.npz"))
        with Pool(3) as pool:
            for up in ways(r["cal"], near[name]):
                w = {(k, site + k.split(".")[1][:8]): v for k, v in pool.imap_unordered(far.one, [(q, dict(r["cal"], up=up)) for q in paths], chunksize=8) if v}
                found.append(dict(sorted(w.items())))
        off = np.degrees(np.arccos(np.clip(np.dot(*(np.array(x) / np.linalg.norm(x) for x in ways(r["cal"], near[name])[:2])), -1, 1)))
        old = r["found"][0]
        same = len(old) == len(found[0]) and all(len(old[k]) == len(found[0].get(k, [])) for k in old)
        say(f"{name}, {off:.0f} degrees" + ("" if same else " (not as stored)"), found)
        everything[name] = found
    for title, out in (("all", ()), ("without bleAMAR384", ("bleAMAR384",)), ("without chbAMAR706", ("chbAMAR706",)), ("without both", ("bleAMAR384", "chbAMAR706"))):
        say(title, [{k: v for n, f in everything.items() if n not in out for k, v in f[i].items()} for i in range(8)])


if __name__ == "__main__":
    main(sys.argv[1:])
