#!/usr/bin/env python3
"""The calls of the second count of plan.md, and what that count could see. No sound after a call is read here.

    python3 second_calls.py list GROUP_TURNS   writes second-calls.csv from the tables of T-4386 (its folder experiments/group-turns at commit b434a9d6a8): names, places and clock times only
    python3 second_calls.py power FOLDER       1,000 made-up second counts of each size, from the sound that pace.py keeps in FOLDER for the places without a call (needs numba)
"""
import csv, hashlib, pathlib, sys
from collections import defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PINS = {"calls.csv": "b8ba955eeb68fd1244d65129e46c29a69c041f49db7d5038a52917c264c16b4b", "new/encounters.csv": "2c92bcd37b551d386c976f36fb46df596b8368571be2ae843967b9be2df07b58", "looks.csv": "522f94f291286da561c97d5e5b2b05f2cdf749732308e0ccedd5c7ad7d837c5f"}
APART, ALONE, MOST, SEED = 6 * 3600, 120, 5, 3198      # s between encounters; s without a call before one that begins a bout; calls of an encounter at most; the lot
READS = {0: 0., 1: .0058, 1.5: .0094, 3: .0172}        # what the count reads when all listeners slow down by so many % (rehearse.txt)


def table(folder, name):
    data = (pathlib.Path(folder) / name).read_bytes(); assert hashlib.sha256(data).hexdigest() == PINS[name], f"{name} is another version than that of the plan"
    return list(csv.DictReader(data.decode("utf-8-sig").splitlines()))


def make(folder):
    named = {r["call"] for r in table(folder, "new/encounters.csv")}; no = {r["call"] for r in table(folder, "looks.csv") if r["eye"] == "not"}; by, groups = defaultdict(list), []
    for r in table(folder, "calls.csv"):
        first = float(r["start"]); by[r["deployment"]].append(dict(deployment=r["deployment"], call=f"{r['file']}@{first:.4f}", first=first, last=first + sum(map(float, r["gaps"].split())) / 1e3, clicks=int(r["clicks"]), kind=r["kind"], clock=float(r["clock"])))
    for d in sorted(by):
        before = -np.inf
        for c in sorted(by[d], key=lambda c: c["clock"]):
            if c["clock"] - before >= APART: groups.append([])
            c["alone"] = c["clock"] - before >= ALONE; before = c["clock"]; groups[-1].append(c)
    groups = [g for g in groups if any(c["call"] in named for c in g)]; assert len(groups) == len(named); rng = np.random.default_rng(SEED); o, whole = [], 0
    for e, g in enumerate(groups):
        L = sorted((c for c in g if c["alone"] and c["call"] not in no and c["first"] >= 40 and c["last"] <= 3575), key=lambda c: (c["deployment"], c["call"])); whole += len(L)
        for k in sorted(rng.permutation(len(L))[:MOST]): c = L[k]; o.append(dict(encounter=e, deployment=c["deployment"], call=c["call"], first=f"{c['first']:.4f}", last=f"{c['last']:.4f}", clicks=c["clicks"], kind=c["kind"]))
    with open(HERE / "second-calls.csv", "w", newline="") as f: w = csv.DictWriter(f, list(o[0]), lineterminator="\n"); w.writeheader(); w.writerows(o)
    print(f"{whole} calls begin a bout in {len(groups)} encounters. Drawn: {len(o)} calls in {len({r['encounter'] for r in o})} encounters of {len({r['deployment'] for r in o})} deployments, {sum(r['kind'] == 'fast' for r in o)} fast and {sum(r['kind'] != 'fast' for r in o)} slower")


def study(a):
    """One made-up count as in pace.py: chance of A, the highest of the three chances, upper limit of A."""
    x, seed, V, M, e, lost, share = a; rng = np.random.default_rng([4480, seed]); o, _ = pace.made_up(rng, V, M, e, rng.random(len(e)) < share, lost, READS[x]); return o["a"][3], max(o[k][3] for k in ("a", "a-b", "a-c")), o["a"][2]


def power(folder):
    from multiprocessing import Pool
    C = pace.calls(); V, M, was = pace.states(folder, C); H = pace.heard(); share = np.mean([(r["deployment"], r["call"]) in H for r in C]); lost = 1 - np.isfinite(V[0]).sum() / was.sum()
    with open(HERE / "second-calls.csv", newline="") as f: e = np.array([int(r["encounter"]) for r in csv.DictReader(f)])
    print(f"Made-up second counts, {pace.STUDIES:,} each: {len(e)} calls in {len(set(e))} encounters, {lost:.0%} of the listeners without a change; changes drawn as in rehearse.txt, all three tests, the clicks struck as rule 8a says")
    with Pool(8) as pool:
        for part, x in [(p, x) for p in (share, .5) for x in READS]:
            if not x: print(f"{part:.0%} of the calls have a listener" + (", as in the first count" if part == share else ""))
            a, d, up = np.array(pool.map(study, [(x, 1000 * int(10 * x) + k, V, M, e, lost, part) for k in range(pace.STUDIES)], chunksize=25)).T
            print(f"  {f'{x}% slower' if x else 'no effect'}: chance of A .05 or less in {np.mean(a <= .05):.1%}, held in {np.mean(d <= .05):.1%}; ruled out: 1.5% in {np.mean(up < pace.READS[1.5]):.0%}, 3% in {np.mean(up < pace.READS[3]):.0%}", flush=True)


if "--help" in sys.argv or __name__ == "__main__" and (len(sys.argv) != 3 or sys.argv[1] not in ("list", "power")): sys.exit(print(__doc__))
if __name__ != "__main__" or sys.argv[1] == "power": sys.path.insert(0, str(HERE)); import pace
if __name__ == "__main__": {"list": make, "power": power}[sys.argv[1]](sys.argv[2])
