#!/usr/bin/env python3
"""Checks of rows.py that were not planned and were made after its result was seen: could clicks that a list has missed make the difference? Prints after.txt

  python3 -I after.py clall.txt sperm-whale-dialogues.csv pacific_coda_data.csv GULF

GULF: a folder with calls-1.csv and calls-2.csv of T-3250. NumPy
"""
import csv, importlib.util, pathlib, runpy, sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent


def main():
    if "--help" in sys.argv or len(sys.argv) != 5: print(__doc__); return
    spec = importlib.util.spec_from_file_location("rows", str(HERE / "rows.py")); R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R); lists, s01, s02, gulf = map(pathlib.Path, sys.argv[1:])
    sure = lambda V: [r for r in V if r and r.word in ("right", "wrong")]; closing = runpy.run_path(str(HERE.parent / "closing.py"))
    F = sure(R.read(t, g, z) for t, g, z in R.tagged(lists) if t not in R.SHORT and z >= 100)
    C = sure(R.read(f"{s} {d}", [1000 * x for x in g]) for s, p in (("dominica", s01), ("pacific", s02)) for d, g, _ in closing["calls"](s, p))
    G = sure(R.read(q["encounter"], q["gaps_ms"].split()) for n in (1, 2) for q in csv.DictReader(open(gulf / f"calls-{n}.csv")) if q["sea"] == "gulf" and q["place"] != "open")
    both = lambda V, name: [R.compare(V, K, f"  {name}, beside {where}") for K, where in ((C, "S01 and S02"), (G, "the raw sound"))]

    whole = {r["recording"] for r in csv.DictReader(open(HERE.parent / "buzz-marks" / "recordings.csv")) if r["whole"] == "yes"}; W = [r for r in F if r.unit in whole]
    print(f"LISTS THAT HOLD FOUR IN FIVE OF THE BUZZES MARKED BY A PERSON (T-2964)\n{sum(r.word == 'right' for r in W)} of {len(W)} forecasts right, {len(set(r.unit for r in W))} tags"); both(W, "These lists")

    after = lambda r: float(np.median(r.gaps[r.click:r.click + 4])); quick = [r for r in F if r.word == "wrong" and after(r) < R.WIDE]
    print(f"\nWRONG FORECASTS AFTER WHICH THE ROW IS QUICK AGAIN: {len(quick)}. A missed click would look like that. Without them"); both([r for r in F if r not in quick], "The rest")

    print("\nWHERE THE FORECAST COMES, click at 10, 50 and 90%")
    for name, V in (("hunting rows", F), ("S01 and S02", C), ("raw sound", G)): print(f"  {name}: " + ", ".join(f"{x + 1:.0f}" for x in np.percentile([r.click for r in V], [10, 50, 90])))
    B = R.beside(F, G); X = [r for r, b in zip(F, B) if b and r.word == "wrong"]; q = np.percentile([after(r) for r in X], [25, 50, 75])
    print(f"\nHUNTING ROWS WITH A CALL IN RAW SOUND BESIDE THEM, forecast wrong: {len(X)}. Clicks that follow, middle {np.median([len(r.gaps) - r.click for r in X]):.0f}. Middle of the next four gaps {q[1]:.0f} ms (quarter to quarter {q[0]:.0f} to {q[2]:.0f})")


if __name__ == "__main__": main()
