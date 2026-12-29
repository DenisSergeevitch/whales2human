"""How often is a second tagged whale going down beside the wearer's codas on the way down? The usual share beside the 8 of 11 of T-2821.
The rule stands in README.md, "The usual share".

    python3 -I experiments/hour-early/beside.py D count      the count
    python3 -I experiments/hour-early/beside.py D try        the same with the clock of every second tag moved by 10 minutes to 2 hours

D holds S19A/dswp-2014-2016-retagged-maor-2025.csv, S01/DominicaCodas.csv and S01/sperm-whale-dialogues.csv. Standard library. Codas, stretches, near
starts and stages of the dive are those of T-2821 (experiments/joint-starts-by-stage), the starting times of seven tags are put right as in hour.py."""
import collections, importlib.util, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


S = module("score", HERE.parent / "joint-starts-by-stage" / "score.py")
LATE = module("hour", HERE / "hour.py").LATE
P, NEAR, FAR = S.P, S.P.L0, 1.0


def descents(bouts):
    """The ways down of one whale, (start, end), rows of the stage table that follow each other taken as one."""
    out = []
    for a, b, stage, _ in bouts:
        if stage == "descent":
            if out and out[-1][1] == a:
                out[-1][1] = b
            else:
                out.append([a, b])
    return out


def main(root, what):
    bouts, (tags, _, _) = S.stages(), S.load(root)
    on = {r["Tag"]: sum(int(x) * y for x, y in zip(r["TagOnTime"].split(":"), (3600, 60, 1))) + 3600 * (r["Tag"] in LATE)
          for r in P.table(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv") if r["TagOnTime"].count(":") == 2}
    rng = random.Random(4543)
    move = {u: rng.choice((-1, 1)) * rng.uniform(600, 7200) if what == "try" else 0 for u in sorted(bouts)}
    total = collections.Counter()
    print("wearer and second tag, second at which the way down begins | near starts, second whale going down | other codas, second whale going down | seconds, second whale going down")
    for t, cs in sorted(tags.items()):
        for u in sorted(bouts):
            if u == t or u[:-1] != t[:-1] or u not in on or t not in on:
                continue
            down = lambda s: (x := S.stage(bouts[u], s + on[t] - on[u] - move[u])) and int(x == "descent")      # "" where the second tag has no record
            rows = []
            for a, b in descents(bouts[t]):
                near, other = [], []
                for c, _, _ in P.clusters(P.screen(cs)[0]):
                    for w in c:
                        if w.voice == "w" and a <= w.start < b and (x := down(w.start)) != "":
                            gaps = [o.start - w.start for o in c if o.voice != "w"]
                            near += [x] * sum(-NEAR <= g < NEAR for g in gaps)
                            other += [x] * all(abs(g) >= FAR for g in gaps)
                rows.append((a, near, other, [x for s in range(int(a), int(b)) if (x := down(s + .5)) != ""]))
            k = sum(len(r[1]) for r in rows)
            if not k:
                continue
            for a, near, other, sec in rows:
                if near or other:
                    print(f"{t} {u} {a:.0f} | {len(near)}, {sum(near)} | {len(other)}, {sum(other)} | {len(sec)}, {sum(sec)}")
            total["near"] += k
            total["down"] += sum(sum(r[1]) for r in rows)
            for i, name in ((2, "codas"), (3, "seconds")):
                v = [x for r in rows for x in r[i]]
                total[name] += k * sum(v) / len(v) if v else float("nan")
    print(f"near starts on the way down: the second whale was going down at {total['down']} of {total['near']}")
    print(f"by its share beside the wearer's other codas on the way down it would be {total['codas']:.1f}, by its share of all seconds of these ways down {total['seconds']:.1f}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("count", "try"):
        print(__doc__)
        sys.exit(0 if sys.argv[1:] == ["--help"] else 2)
    main(*sys.argv[1:])
