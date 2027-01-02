"""The counts of trial.md from the marks of every block. Needs no sound and nothing but Python: python3 blocks.py

results/trial-blocks.csv: is the nearer and is the farther ship heard in the block (1 or 0), at both limits? Empty: the recording is too short.
    third_ship: another ship was nearer than 1.3 times the farther one, which the choice of the stretches did not see (slow, or a gap in its positions)
results/limit-blocks.csv: the same for the 14 recordings with one ship, for the ship and for a made-up way beside it"""
import csv
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"
TRIAL, LIMIT = RESULTS / "trial-blocks.csv", RESULTS / "limit-blocks.csv"
LIMITS, NEED = (0.50, 0.52), 8                              # what a direction must add to be heard: by the rule, and the first one tried that lets fewer than 5% of the ways of no ship pass


def read(path, keys):
    """Stretch: its twelve blocks"""
    out = defaultdict(list)
    with open(path, newline="") as file:
        for r in csv.DictReader(file):
            out[tuple(r[k] for k in keys)].append(r)
    if any([int(r["block"]) for r in s] != list(range(1, 13)) for s in out.values()):
        raise ValueError(f"{path.name}: a stretch without its twelve blocks")
    return out


def count(stretch, *names):
    """Blocks in which all of these are heard"""
    return sum(all(r[n] == "1" for n in names) for r in stretch)


def share(part, whole):
    return f"{part} of {whole} ({part / whole:.1%})"


def trial():
    every = read(TRIAL, ("recording", "from_s"))
    whole = {k: s for k, s in every.items() if s[0]["near_0.50"]}
    recordings = {k[0] for k in whole}
    print(f"two ships: {len(every)} stretches in {len({k[0] for k in every})} recordings on {len({k[0][:8] for k in every})} days. Long enough: {len(whole)} stretches in {len(recordings)} recordings")
    for q in LIMITS:
        near, far = f"near_{q:.2f}", f"far_{q:.2f}"
        same = [k for k, s in whole.items() if count(s, near, far) >= NEED]
        apart = [k for k, s in whole.items() if min(count(s, near), count(s, far)) >= NEED]
        print(f"adds more than {q:.2f}, in {NEED} of 12 blocks or more")
        print(f"   both ships in the same blocks: {share(len(same), len(whole))} stretches, {share(len({k[0] for k in same}), len(recordings))} recordings")
        print(f"   in {sum(max(count(whole[k], near), count(whole[k], far)) == 12 for k in same)} of these stretches one of the two is heard in all 12 blocks")
        print(f"   each ship by itself, an upper bound: {share(len(apart), len(whole))} stretches, {share(len({k[0] for k in apart}), len(recordings))} recordings")
        print(f"   the nearer ship {share(sum(count(s, near) >= NEED for s in whole.values()), len(whole))} stretches, the farther {share(sum(count(s, far) >= NEED for s in whole.values()), len(whole))}")
    clear = {k: s for k, s in whole.items() if s[0]["third_ship"] == "0"}
    print(f"without the stretches with a third ship: {len(clear)} stretches in {len({k[0] for k in clear})} recordings, " + ", ".join(
        f"both ships in the same blocks at {q:.2f} in {len(same)} stretches, {share(len({k[0] for k in same}), len({k[0] for k in clear}))} recordings" for q in LIMITS
        for same in [[k for k, s in clear.items() if count(s, f"near_{q:.2f}", f"far_{q:.2f}") >= NEED]]))
    three = [k for k, s in whole.items() if s[0]["both_over_three_minutes"] == "1"]
    print(f"beside it, fitted over three minutes: {len(three)} stretches, {len({k[0] for k in three})} recordings")


def limit():
    tries = read(LIMIT, ("recording", "from_s", "made_up_way"))
    ours = {k[0] for k in read(TRIAL, ("recording", "from_s"))}
    print(f"one ship: {len({k[:2] for k in tries})} stretches in {len({k[0] for k in tries})} recordings, {len(tries)} tries with a made-up way. Recordings that are in the trial too: {len(ours & {k[0] for k in tries})}")
    for q in LIMITS:
        ship, none = f"ship_{q:.2f}", f"made_up_{q:.2f}"
        print(f"adds more than {q:.2f}, in {NEED} of 12 blocks or more: a way of no ship {share(sum(count(s, none) >= NEED for s in tries.values()), len(tries))}, the ship {share(sum(count(s, ship) >= NEED for s in tries.values()), len(tries))}, "
              f"both in the same blocks {share(sum(count(s, ship, none) >= NEED for s in tries.values()), len(tries))}")
        print(f"   {len({k[0] for k in tries})} recordings times three made-up ways, with one such stretch or more: {share(len({(k[0], k[2]) for k, s in tries.items() if count(s, none) >= NEED}), len({(k[0], k[2]) for k in tries}))}")


if __name__ == "__main__":
    trial()
    limit()
