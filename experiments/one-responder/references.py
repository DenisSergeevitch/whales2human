"""Rebuild all references for the prespecified follow-up, reusing seeds 0 to 7."""
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import sys
import time
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import scores as s
import numpy as np


def moved(key, pair, parameters):
    data = [s.sequence(*v) for v in pair[:2]]
    center = pair[2] + parameters[0, 0]
    rows = np.array([[s.score(data[0][0], data[1][1], off),
                      s.score(data[1][0], data[0][1], -off)] for off in center + s.WRONG]).T
    return key, rows


def compute(source, private, jobs):
    if private.resolve().is_relative_to(s.ROOT):
        raise ValueError("Choose a scratch directory outside the repository")
    start = time.perf_counter()
    pairs, groups, _ = s.input_groups(source)
    draws = s.random_inputs()
    ids = s.order(groups)
    controls = np.empty((7, 40, 2, 216))
    rebuilt = np.empty((7, 40, 2, 2, 216))
    targets = {"moved": controls, "planted": rebuilt}
    rebuilt[:, :8] = np.load(private / "rebuilt.npz")["rebuilt"]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        tasks = {}
        for seed in range(40):
            for d, j in enumerate(ids):
                for name, run in (("moved", moved), ("planted", s.recenter)):
                    if name == "planted" and seed < 8:
                        continue
                    key = (d, seed)
                    cache = private / f"{name}-{d}-{seed}.npy"
                    if cache.exists():
                        targets[name][key] = np.load(cache)
                        continue
                    job = pool.submit(run, key, pairs[j], draws[seed, [j, j + 11]])
                    tasks[job] = (name, cache)
        print(len(tasks), "reference blocks to score", flush=True)
        for i, job in enumerate(as_completed(tasks), 1):
            name, cache = tasks[job]
            key, result = job.result()
            targets[name][key] = result
            np.save(cache, result)
            if i % 25 == 0:
                print(i, "of", len(tasks), "elapsed", round(time.perf_counter() - start),
                      "s", flush=True)
    np.savez(private / "controls.npz", **targets)
    print("reference blocks saved", round(time.perf_counter() - start), "s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--jobs", type=int, default=2)
    a = parser.parse_args()
    compute(a.clicks, a.private, a.jobs)
