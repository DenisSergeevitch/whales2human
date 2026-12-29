"""The check of far.py with a vertical that is wrong by more. far.py bends it by 10 degrees in six ways, but its own vertical can be 20 degrees off (far_vertical.py).

    python3 far_wrong.py DEGREES OUT WORK [...]     WORK as for `far.py track`, with clicks/ and far.pkl. Writes OUT/<name of WORK>/far.pkl

Then `far.py write` and `far_tilts.py` as before, on the new folders."""
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import far


def main(degrees, out, works):
    bend = np.radians(float(degrees))
    for work in map(Path, works):
        r = pickle.load(open(work / "far.pkl", "rb"))
        cal, found = r["cal"], r["found"][:1]
        site = json.loads((work / "index.json").read_text())["deployment"].split("/")[0]
        todo = [work / "clicks" / f"{k[0]}.npz" for k, v in found[0].items() if len(v) > 1]
        with Pool(3) as pool:
            for k in range(6):
                e = np.cross(cal["up"], np.random.default_rng(k).normal(size=3))
                up = np.cos(bend) * cal["up"] + np.sin(bend) * e / np.linalg.norm(e)
                w = {(n, site + n.split(".")[1][:8]): v for n, v in pool.imap_unordered(far.one, [(q, dict(cal, up=up)) for q in todo], chunksize=4) if v}
                found.append(dict(sorted(w.items())))
        there = Path(out) / work.name
        there.mkdir(parents=True, exist_ok=True)
        with open(there / "far.pkl", "wb") as f:
            pickle.dump(dict(cal=cal, found=found), f)
        print(work.name, len(todo), "recordings with two or more whales", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
