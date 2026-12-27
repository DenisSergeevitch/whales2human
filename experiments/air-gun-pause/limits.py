"""Which smaller reactions do these whales rule out? Thought of after the verdict, decides nothing.

  python3 limits.py plant TABLES OUT K N   plants them in the whales that heard shots, part K of N. An hour with 80 processes for all of them
  python3 limits.py write LINES            makes the tables in scores/planted/ from the lines of that step
  python3 limits.py tell                   judges them from the tables in scores/, a minute

The same whales, random moments and limits as in the test. A size is ruled out if what it adds exceeds what the real shots did by more than 2.24
errors, over zero and over the deaf whales, and if it adds something by more than 2.24 errors.

scores/planted/ has one file for each station and one row for each whale that heard shots. For each size it holds the two scores of the whale with
that reaction on top, in four numbers as in the other tables (see replay.py). As it was, its station and its week are in scores/heard-*.csv.gz.
"""

import collections
import gzip
import sys

import air_gun_pause as g
import replay

SIZES = [(v, 0.0) for v in (0.003, 0.004, 0.005, 0.006)] + [(0.0, 1 / v) for v in (40, 30, 25)]  # s later, share of shots with a pause
HERE = replay.HERE / "planted"


def name(delay, share):
    return f"{1000 * delay:.0f} ms later after every shot" if delay else f"a pause after 1 shot in {1 / share:.0f}"


def planted(r):
    out = [[g.score(r)]]
    for delay, share in SIZES:
        out.append([g.score(g.plant(r, delay, share, 1 if delay else 2, m)) for m in range(g.TIMES)])
    return {"station": r["station"], "weeks": [g.week(r)], "leak": r["leak"], "scores": out}


def write(rows):
    HERE.mkdir(exist_ok=True)
    files = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["job"]):
        cells = [" | ".join(" ".join(f"{v:.6g}" for v in s) if s else "" for s in size) for size in r["scores"][1:]]
        files[r["station"]].append(",".join([r["job"].split("/")[-1], *cells]))
    for station, lines in files.items():
        text = "\n".join([",".join(["file", *(name(*s) for s in SIZES)]), *lines, ""])
        (HERE / f"{station}.csv.gz").write_bytes(gzip.compress(text.encode(), mtime=0))


def whales():
    """The whales that heard shots, the deaf ones, and the first once more with the smaller reactions on top."""
    test = [r for r in replay.read() if r["leak"] <= g.LEAK]
    ears, none = [r for r in test if len(r["weeks"]) == 1 and r["scores"][0][0]], [r for r in test if len(r["weeks"]) == 2]
    table = {}
    for f in sorted(HERE.glob("*.csv.gz")):
        for line in gzip.decompress(f.read_bytes()).decode().splitlines()[1:]:
            file, *cells = line.split(",")
            table[file] = [[[float(v) for v in s.split()] or None for s in c.split("|")] for c in cells]
    if sorted(table) != sorted(r["file"] for r in ears):
        sys.exit("not complete")
    return ears, none, [r | {"scores": [r["scores"][0], *table[r["file"]]]} for r in ears]


def judge(*groups):
    """What the reaction adds over what the shots did, the same over the deaf whales, and what it adds: value and error."""
    heard, deaf, adds = groups
    return [g.a.contrast(*c) for c in (((1, adds), (-1, heard)), ((1, adds), (-1, heard), (1, deaf)), ((1, adds),))]


def tell(ears, none, sizes, say=print):
    for kind, (delay, share) in sizes:
        col = 0 if delay else 2
        groups = g.items(ears, col), g.items(none, col), g.added(ears, col, kind)
        got = judge(*groups)
        over = [v / e for v, e in got]
        less = min(v / e for w in {i[2][0] for i in groups[2]} for v, e in judge(*([i for i in k if w not in i[2]] for k in groups)))
        say(
            f"{name(delay, share)}: more than the shots did by {over[0]:.1f} errors over zero, {over[1]:.1f} over deaf whales, "
            f"adds {got[2][0]:+.4f} by {over[2]:.1f} errors: "
            + ("ruled out" if min(over) > g.Z else "NOT ruled out")
            + f". Without any one week at least {less:.2f} errors"
        )


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "plant" and len(rest) == 4:
        k, n = int(rest[2]), int(rest[3])
        mine = lambda r: g.takes_part(r) and r["leak"] <= g.LEAK and g.number(r["file"]) % n == k
        g.each(planted, [(r["file"], r) for r in g.lines(rest[0]) if mine(r) and g.score(r)], rest[1])
    elif step == "write" and len(rest) == 1:
        write(g.lines(rest[0]))
    elif step == "tell" and not rest:
        ears, none, more = whales()
        for few in (0, 1):  # delays, then pauses
            tell(ears, none, [(1 + few, g.REACTIONS[1 + few])])
            tell(more, none, [(k, s) for k, s in enumerate(SIZES, 1) if bool(s[few])])
    else:
        sys.exit(__doc__)
