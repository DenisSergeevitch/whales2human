"""After the score, so without a vote: why do some ships leave so much over, and what follows if those moments are left out?

  python3 after.py look [--ships FOLDER] [--whales FOLDER] [--tries TIMES]      folders as in turns.py
  python3 after.py planted [--ships FOLDER] [--tries TIMES]                     would the new rule hide a recorder that really turns?
  python3 after.py recorder [--ships FOLDER] [--whales FOLDER] [--tries TIMES]  strangers from the whale's own recorder only

A recorder that turns moves the ship's direction smoothly. If the direction jumps, or lies far from the ship, the recorder heard something else."""
import argparse
import multiprocessing
from collections import defaultdict
from pathlib import Path

import numpy as np

import turns as T

JUMP = 3.0          # degrees: a stretch is left out if heard minus true jumps by more from one window to the next, half a minute later
NEAR = 5.0          # degrees: a first try, a stretch is left out if the ship is heard farther from its place in any window
RIGHT = "recount-tracks.csv.gz"
RULES = {"no jump": lambda r: r[9] < JUMP, "near the ship": lambda r: r[8] < NEAR}


def looked(name, passes):
    """The stretches of turns.py, each with its largest distance from the ship and its largest step from one window to the next."""
    v, _, left = T.fit(passes)
    good = [p for p, r in zip(passes, left) if np.median(abs(r)) < T.MISS]
    if 0 < len(good) < len(passes):
        left = T.fit(good)[2]
    path = {p["recording"]: T.windows(p["t"], np.degrees(np.unwrap(np.radians(r)))) for p, r in zip(good, left)}
    out = []
    for r in T.stretches(name, passes)[3]:
        w = path[r[1]]
        y = w[(w[:, 0] >= r[3]) & (w[:, 0] < r[3] + T.LONG), 1]
        if r[5] < T.SOFT:
            out.append((*r, float(abs(T.turn(y)).max()), float(abs(np.diff(y)).max())))
    return out


def stand(name, passes):
    """How far from one direction do the passages of a whole season lie?"""
    left = T.fit(passes)[2]
    good = [k for k, r in enumerate(left) if np.median(abs(r)) < T.MISS]
    out = [f"{np.median(r):.0f}" for k, r in enumerate(left) if k not in good]
    if len(good) < len(passes):
        passes = [passes[k] for k in good]
        left = T.fit(passes)[2]
    m, day = np.abs([np.median(r) for r in left]), sorted(p["recording"][:8] for p in passes)
    print(f"  {name:12s} {len(m):3d} passages from {day[0]} to {day[-1]}: 68% within {np.percentile(m, 68):.1f} degrees of one direction, largest {m.max():.1f}. Left out, off by {', '.join(out) or '-'}")


def one(job):
    """Turns of one size added to the heard directions of a recorder, one rate for each recording. Left over by the plan's rule and by the two later ones, and the share of stretches these keep."""
    name, sd, seed, passes = job
    rng = np.random.default_rng((1976, seed))
    rows = looked(name, [dict(p, heard=p["heard"] + rng.normal(0, sd) * (p["t"] - p["t"].mean()) / 60) for p in passes])
    keep = [[r[4] for r in rows if rule(r)] for rule in RULES.values()]
    return T.rms([r[4] for r in rows]), *(T.rms(k) if k else np.nan for k in keep), *(len(k) / len(rows) for k in keep)


def planted(args):
    data = T.load(args.ships)
    with multiprocessing.Pool(4) as pool:
        for name in ("HAT2018-381", "BLE2019-705"):
            for sd in (0.5, 1.0, 1.4, 2.0):
                got = np.array(pool.map(one, [(name, sd, k, data[name]) for k in range(args.tries)]))
                say = [f"{rule} {np.nanmedian(got[:, k]):.2f} (95% {np.nanpercentile(got[:, k], 2.5):.2f} to {np.nanpercentile(got[:, k], 97.5):.2f}, keeps {np.mean(got[:, k + 2]):.0%})" for k, rule in enumerate(RULES, 1)]
                print(f"{name}: turns of {sd:.1f} degrees a minute (standard deviation, {args.tries} times): left over {np.median(got[:, 0]):.2f} by the plan's rule, " + ", ".join(say), flush=True)


def same_recorder(real, recordings):
    """Strangers as in turns.py, but from the recorder that heard the pair. Each recorder counts its bearings from another zero, so between two of them 20 degrees mean nothing."""
    own = defaultdict(list)
    for (recording, day), v in recordings.items():
        own[recording.split(".")[0]] += [(day, w[:, 1].mean(), w) for w in v]
    return [T.strangers([pair], own[pair[0].split(".")[0]])[0] for pair in real]


def recorder(args):
    """The seasons that join two recorders, with strangers by the plan and from the own recorder."""
    kept = [r for name, passes in T.load(args.ships).items() if any(name in v for v in T.SITES.values()) for r in looked(name, passes)]
    for table, site in T.SEASONS:
        recordings = {k: v for k, v in T.read(args.whales / f"{table}.csv.gz").items() if k[1].startswith(site)}
        real, all_whales = T.pairs(recordings), [(d, w[:, 1].mean(), w) for (_, d), v in recordings.items() for w in v]
        heard = defaultdict(int)
        for (recording, _), v in recordings.items():
            heard[recording.split(".")[0]] += len(v)
        print(f"{table} {site}: {len(real)} pairs, whales by recorder {dict(sorted(heard.items()))}")
        if len(heard) == 1:
            continue
        both = {"by the plan": T.strangers(real, all_whales), "of the own recorder": same_recorder(real, recordings)}
        seen, mine = T.score(real), [r for r in kept if r[0] in T.SITES[site]]
        for what, near in both.items():
            print(f"  strangers {what}: {sum(all(n) for n in near)} pairs have one for both whales, {sum(any(n) for n in near)} for at least one")
        pools = {"no turn": [0.0], "ships by the plan": [r[4] for r in mine], "ships without jumps": [r[4] for r in mine if RULES["no jump"](r)],
                 "ships without jumps, HAT2018-381 alone": [r[4] for r in mine if RULES["no jump"](r) and r[0] == "HAT2018-381"]}
        rates = {k: (lambda r, v=v: r.choice(v), args.tries) for k, v in pools.items()}
        rates.update({f"turns of {sd} degrees a minute": (lambda r, sd=sd: r.normal(0, sd), args.tries // 10) for sd in (0.5, 1.0, 1.4, 2.0)})
        for what, (rate, times) in rates.items():
            got = [(T.tries(real, near, rate, times, np.random.default_rng((3294, k))) >= seen).mean() for k, near in enumerate(both.values())]
            print(f"  {what:40s} as high as the whales in {got[0]:.1%} of {times} with strangers by the plan, in {got[1]:.1%} with those of the own recorder", flush=True)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("what", choices=("look", "planted", "recorder"))
    ask.add_argument("--ships", type=Path, default=T.HERE.parent / "whale-minutes")
    ask.add_argument("--whales", type=Path, default=T.HERE.parent / "adeon")
    ask.add_argument("--tries", type=int, default=0)
    args = ask.parse_args()
    args.tries = args.tries or {"look": 2000, "planted": 40, "recorder": 10000}[args.what]
    if args.what != "look":
        {"planted": planted, "recorder": recorder}[args.what](args)
        return
    rows = [r for name, passes in T.load(args.ships).items() for r in looked(name, passes)]
    big = sorted((r for r in rows if abs(r[4]) >= 3), key=lambda r: -abs(r[4]))
    print(f"{len(rows)} usable stretches. {len(big)} leave 3 degrees a minute or more over:")
    for r in big:
        print(f"  {r[0]:12s} {r[1]} {r[4]:+7.2f} degrees a minute, up to {r[8]:5.1f} degrees from the ship, largest step in half a minute {r[9]:5.1f}")
    print(f"\nOnly stretches in which heard minus true never jumps by {JUMP:.0f} degrees or more in half a minute")
    keep = [r for r in rows if RULES["no jump"](r)]
    for name in sorted({r[0] for r in rows}):
        a, b = ([r[4] for r in some if r[0] == name] for some in (rows, keep))
        if len(b) >= 4:
            print(f"  {name:12s} {len(b):3d} of {len(a):3d} stretches, root mean square {T.rms(b):.2f}, before {T.rms(a):.2f}, 68% within {np.percentile(np.abs(b), 68):.2f}, largest {np.abs(b).max():.2f}")
    print("\nThe middle of heard minus true in each passage")
    for name, passes in T.load(args.ships).items():
        if any(name in v for v in T.SITES.values()):
            stand(name, passes)
    print("\nThe tries again with these alone, and with those of one recorder of the season alone. recount-tracks: the season of far-test with the corrected directions of T-2986")
    rng = np.random.default_rng(31580)
    for table, site in (*T.SEASONS, ("recount-tracks", "hat"), ("recount-tracks", "vac")):
        path = T.HERE.parent / "whale-minutes" / RIGHT if table in RIGHT else args.whales / f"{table}.csv.gz"
        recordings = {k: v for k, v in T.read(path).items() if k[1].startswith(site)}
        real = T.pairs(recordings)
        near = T.strangers(real, [(d, w[:, 1].mean(), w) for (_, d), v in recordings.items() for w in v])
        seen = T.score(real)
        own = {"far-first-test hat": "HAT2018-381", "far-test hat": "HAT2018-501", "far-test vac": "VAC2018-510", "far-development vac": "VAC2019-510"}.get(f"{table.replace('recount-tracks', 'far-test')} {site}")
        print(f"  {table} {site}: {len(real)} pairs, {sum(r[2] < 0 for r in real)} of them more than 90 degrees apart, score {seen:+.2f}")
        for what, pool in (("no turn", [0.0] * 5), (f"all at {site.upper()}", [r[4] for r in keep if r[0] in T.SITES[site]]), (own, [r[4] for r in keep if r[0] == own])):
            if len(pool) < 5:
                continue
            v = T.tries(real, near, lambda r: r.choice(pool), args.tries, rng)
            say = what if what == "no turn" else f"drift of {what} ({len(pool)} stretches, {T.rms(pool):.2f})"
            print(f"    {say:44s} {v.mean():+.2f} (95% {np.percentile(v, 2.5):+.2f} to {np.percentile(v, 97.5):+.2f}), as high as the whales in {(v >= seen).sum()} of {args.tries}", flush=True)


if __name__ == "__main__":
    main()
