"""After the score, no vote: the reading of codas-plan.md between the clicks, at the same directions. Does the noise have a spacing of its own?

python3 -I codas_between.py TABLES FOLDER ENCOUNTER ... [--procs N]

TABLES as for codas.py, FOLDER is empty, `test` stands for the seven test encounters. The same files pass through as for `codas.py fetch`.
Every click time is moved by .05 or .09 s, later and earlier. A cut into which a listed click falls is left out, clicks of flagged runs included.
"""
import csv
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import codas  # noqa: E402

MOVES, STEP = (.05, .09, -.05, -.09), 10000       # s; a moved run gets its row plus STEP times the number of the move


def arrivals(tables):
    """Every listed click of an encounter at the six hydrophones, s from 00:00 UTC."""
    enc = {r["encounter"]: r for r in csv.DictReader((tables / "hawaii-codas-encounters.csv").open())}
    out = {}
    for r in csv.DictReader((tables / "hawaii-codas.csv").open()):
        e, d = enc[r["encounter"]], float(r["delay_ms"])
        a, far, step = int(e["pair"].split()[0]), int(e["far"]), d / float(e["ratio"])
        lag = [(k - a) * step if k // 3 == a // 3 else d + (k - far) * step for k in range(6)]
        at = float(r["start"]) + np.r_[0, np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])]
        out.setdefault(r["encounter"], []).append(at[:, None] + np.array(lag) / 1000)
    return {k: np.concatenate(v) for k, v in out.items()}


def main():
    procs = int(sys.argv[sys.argv.index("--procs") + 1]) if "--procs" in sys.argv else 1
    tables, folder, *wanted = [a for a in sys.argv[1:] if not a.startswith("--") and not a.isdigit()]
    tables, folder = Path(tables), Path(folder)
    use = codas.needed(codas.runs(tables, codas.TEST if wanted == ["test"] else wanted))
    heard, moved = arrivals(tables), []
    for k, move in enumerate(MOVES):
        for c in use:
            first = c["t"] - c["at"][0] + np.array(c["lag"]) / 1000
            away = [heard[c["enc"]] - (first + t + move) for t in c["at"]]
            moved.append(c | {"row": c["row"] + STEP * k, "at": [t + move for t, x in zip(c["at"], away) if not ((x > -.006) & (x < .016)).any()]})
    lists = [line.split(maxsplit=2) for f in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5") for line in (tables / f).read_text().splitlines()]
    names = {Path(x[1]).stem: x[:2] for x in lists}
    files = sorted({c["file"] for c in use})
    (folder / "cuts").mkdir(parents=True, exist_ok=True)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        sum(pool.imap_unordered(codas.fetch, [(folder, f, *names[f], [c for c in moved if c["file"] == f]) for f in files]))
        read = {r[0]: np.array(r[2:], float) for x in pool.imap_unordered(codas.measure, [folder / "cuts" / f"{f}.npz" for f in files]) for r in x}
    for k, move in enumerate(MOVES):
        print(f"moved by {move:+.2f} s:", end=" ")
        codas.score(use, {row - STEP * k: v for row, v in read.items() if row // STEP == k})
    double = np.array([v[5] for v in read.values() if v[1] >= codas.CLEAR and round(abs(v[2] - v[3]), 3) <= codas.AGREE])
    double = double[~np.isnan(double)]
    print(f"rule 12, third pulse: above .5 in {(double > .5).sum()} of {len(double)} clear readings")


if __name__ == "__main__":
    main()
