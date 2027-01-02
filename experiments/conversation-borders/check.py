"""Checks the copies that make.py wrote, without using make.py.

  python3 -I experiments/conversation-borders/check.py S19A.csv dialogues.csv COPY [COPY …]

S19A.csv is the table that the copies were made from, dialogues.csv the published one of S01, COPY a folder with S19A.csv and dialogues.csv.
For each copy it counts

  borders    in the four recordings with several conversations, and how many stand where a conversation begins in the published table
  matched    codas that both tables have, the same whale of the same tag within 0.1 s, and how many of them have another caller number in the other table
  split      recordings of one table whose matched codas stand in more than one recording of the other
  one name   matched codas of the four recordings that have the same recording in both tables: none, unless the copy was made with --s01-names

Ends with 1 if a copy with new borders does not have 36 in S19A and 2, 30, 2 and 2 in S01, with one name more than borders in each recording,
(`title` with --s01-names lays sw061b00 in the three recordings of S01 and nothing else), or if a matched coda has two numbers, or if a recording is split. Standard library only."""
import bisect, csv, sys
from collections import defaultdict
from pathlib import Path

HOLD = {"sw061b00": 36, "sw061b002": 2, "sw061b003": 30, "sw061b004": 2, "sw100b003": 2}      # borders as published: the first in S19A, the others in S01
LATE = {"sw133a": 7446.3}                                                                     # S01 counts the seconds of this tag from another moment


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nearest(coda, talk, whale):
    """For each row of S01 the row of S19A on the same tag that starts nearest, if asked of the same whale: {row of S01: (seconds between, row of S19A)}"""
    starts, near = defaultdict(list), {}
    key = lambda tag, r: (tag.lower(), whale and int(float(r["Whale"])))
    for n, r in enumerate(coda):
        starts[key(r["Tag"], r)].append((float(r["TsTo"]), n))
    for v in starts.values():
        v.sort()
    for i, r in enumerate(talk):
        t, v = float(r["TsTo"]) - LATE.get(r["REC"][:6], 0), starts[key(r["REC"][:6], r)]
        k = bisect.bisect(v, (t,))
        if v:
            near[i] = min((abs(t - u), n) for u, n in v[max(k - 1, 0):k + 1])
    return near


def split(one, other):
    """How many recordings of the first list go with more than one of the second"""
    seen = defaultdict(set)
    for a, b in zip(one, other):
        seen[a].add(b)
    return sum(len(v) > 1 for v in seen.values())


def main():
    if len(sys.argv) < 4 or "--help" in sys.argv:
        sys.exit(print(__doc__))
    old = read(sys.argv[1]), read(sys.argv[2])
    pairs, rows = [(i, n) for i, (gap, n) in nearest(*old, True).items() if gap <= .1], {}
    for name in HOLD:                                              # the codas of each of the four recordings in time order
        n = name != "sw061b00"
        rows[name] = n, sorted((i for i, r in enumerate(old[n]) if r["REC"] == name), key=lambda i: float(old[n][i]["TsTo"]))
    talk = {n: r["Bout"] for n, r in enumerate(old[0])}, {i: old[0][n]["Bout"] for i, (gap, n) in nearest(*old, False).items()}      # conversations
    wrong = False
    for folder in map(Path, sys.argv[3:]):
        new, said = (read(folder / "S19A.csv"), read(folder / "dialogues.csv")), []
        for name, (n, own) in rows.items():
            cut = [(a, b) for a, b in zip(own, own[1:]) if new[n][a]["REC"] != new[n][b]["REC"]]
            names = len({new[n][i]["REC"] for i in own})
            begins = sum(talk[n][a] != talk[n][b] for a, b in cut)
            three = not n and {new[n][i]["REC"] for i in own} == {f"{part}_00000" for part in HOLD if part[:-1] == name}
            fits = not cut or (len(cut), names) == (HOLD[name], HOLD[name] + 1) or three
            wrong |= not fits
            said.append(f"{name} {len(cut)}" + (f" ({begins} where a conversation begins)" if cut else "") + ("" if fits else f" and {names} names: WRONG"))
        others = sum(float(new[1][i]["Whale"]) != float(new[0][n]["Whale"]) for i, n in pairs)
        there, here = [new[1][i]["REC"] for i, _ in pairs], [new[0][n]["REC"] for _, n in pairs]
        parted = split(there, here), split(here, there)
        moved = any(r["REC"] != q["REC"] and r["REC"][-5:] != "00000" for r, q in zip(new[0], old[0]))
        one = sum(new[1][i]["REC"] == new[0][n]["REC"] for i, n in pairs if old[1][i]["REC"] in HOLD)
        wrong |= bool(others) or moved and any(parted)
        print(f"{folder.name}: borders " + ", ".join(said) + f". Matched {len(pairs)} codas, {others} with another number. "
              f"Split: {parted[0]} recordings of S01, {parted[1]} of S19A" + (f". One name in both tables: {one}" if one else ""))
    sys.exit(wrong)


if __name__ == "__main__":
    main()
