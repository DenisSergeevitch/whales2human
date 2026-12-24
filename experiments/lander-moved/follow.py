"""Follow the whales of AMAR384 again, every recording with the vertical of its own period. See README.md.

    python3 follow.py TRACKS.pkl CLICKS_DIR verticals.json OUT.pkl [--jobs N] [--season]      --season: one vertical, that of the first program, as a test of this one

Writes OUT.pkl, and OUT-checked.pkl without echoes that come from a wrong height (echo_check.py)."""
import argparse
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import echo_check                                                                                # noqa: E402
import lander                                                                                    # noqa: E402
from moved import PERIODS                                                                        # noqa: E402


def one(job):
    name, path, cal, depth = job
    with np.load(path) as q:
        new = lander.whales(q["d"], cal, depth)[0]
    checked = echo_check.one((name, path, cal, depth, new)) if new else (name, [], [])
    return name, new, checked[1], checked[2]


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("tracks"), a.add_argument("clicks"), a.add_argument("verticals"), a.add_argument("out"), a.add_argument("--jobs", type=int, default=4), a.add_argument("--season", action="store_true")
    a = a.parse_args()
    x = pickle.loads(Path(a.tracks).read_bytes())
    ups = {k: np.array(v) for k, v in json.loads(Path(a.verticals).read_text()).items()}
    jobs, part = [], {}
    for name, v in x["files"].items():
        stem = name.split("/")[-1].replace(".flac", "")
        day = stem.split(".")[1][:8]
        part[name] = next(label for label, lo, hi in PERIODS if lo <= day <= hi)
        p = Path(a.clicks) / f"{stem}.npz"
        if p.exists() and x["files"][name][0]:
            jobs.append((name, p, dict(x["cal"], up=x["cal"]["up"] if a.season else ups[part[name]]), x["depth"]))
    raw, checked, notes = dict(x["files"]), dict(x["files"]), {}
    with Pool(a.jobs) as pool:
        for name, new, good, q in pool.imap_unordered(one, jobs, chunksize=4):
            raw[name], checked[name] = (new, *x["files"][name][1:]), (good, *x["files"][name][1:])
            notes.setdefault(part[name], []).extend(q)
    out = Path(a.out)
    out.write_bytes(pickle.dumps(dict(x, files=raw)))
    out.with_name(out.stem + "-checked.pkl").write_bytes(pickle.dumps(dict(x, files=checked)))
    for label, *_ in PERIODS:
        q = np.array(notes[label])
        print(f"{label:22s} {len(q):5d} whales, middle misfit of the echo {np.median(q[:, 0]):+.1f} degrees, beyond {echo_check.LIMIT:.0f} degrees {np.mean(abs(q[:, 0]) > echo_check.LIMIT):.1%}, taken out {np.mean(q[:, 2] < echo_check.LEAST):.1%}")
    print(f"{sum(len(v[0]) for v in x['files'].values())} whales before, {sum(len(v[0]) for v in raw.values())} now, {sum(len(v[0]) for v in checked.values())} with an echo that fits")
