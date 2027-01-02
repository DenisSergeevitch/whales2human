"""Post hoc audit of #4592. Read the two locally reconstructed tables only."""
import csv
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import load, chains, episodes
from solve import Panel, fmt


def check(path, digest, normalize=True):
    raw = Path(path).read_bytes()
    if normalize:
        raw = raw.replace(b"\r\n", b"\n")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("check the file version or the repair invocation")


def rows(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def pattern(data):
    # Hard breaks, block order, roles and both insertion eligibility rules.
    return [[[(bit, None if not i else (t - run[i-1][0] >= 2,
                                          t - run[i-1][0] > 10,
                                          t - run[i-1][0] > 20))
              for i, (t, bit) in enumerate(run)] for run in runs]
            for runs in data.values()]


def result(data):
    panels = [Panel(data, mode) for mode in ("fixed", "rejoin")]
    sizes = panels[0].N
    print("starts per date", *sizes.values())
    largest = max(sizes, key=sizes.get)
    for omit in (set(), {largest}):
        eligible = [run for d in data if d not in omit for run in data[d]]
        n = sum(map(len, eligible))
        blocks = sum(len(episodes(run)) for run in eligible)
        bridges = blocks - len(list(chains(eligible)))
        print("starts, blocks, possible joins", n, blocks, bridges)
        cuts = []
        for panel in panels:
            k, v, scores = panel.run(omit)
            cuts.append(k)
            print(panel.kind, "H at zero", fmt(v[0]), "threshold", k)
            if k:
                for cost in (k-1, k):
                    q, j, b, x, u, h, _ = panel.certificate(omit, cost, scores)
                    print("  used, joins, blocks, changes, reference, H",
                          q, j, b, x, fmt(u), fmt(h))
        if None not in cuts and cuts[0]:
            print("reduction percent", fmt(100*(cuts[0]-cuts[1])/cuts[0]),
                  "passes", 10*cuts[1] <= 9*cuts[0])


def main(raw, register, dialogue, directory, gap_file, s01_file):
    load(raw, register)  # check original inputs and screening counts
    check(dialogue, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2", False)
    source = Path(directory)
    check(source/"mend.py", "ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17")
    check(source/"rows.csv", "cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494")
    check(gap_file, "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4")
    check(s01_file, "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f")
    original = rows(raw)
    tags = {next(s.split(":")[1] for s in r["views"].split() if s.startswith("S19A:"))
            for r in rows(register) if "S19A:" in r["views"]}
    cuts = [(original[int(r["line"])-2], len(r["clicks"].split())-1)
            for r in rows(source/"rows.csv")]
    assert len(original) == 3933 and len(cuts) == 76
    assert sum(n > 0 for _, n in cuts) == 24 and sum(n for _, n in cuts) == 27
    kept = [(r, n) for r, n in cuts if r["Tag"][-4:] in tags]
    print("chosen tags: flagged, split, new parts", len(kept),
          sum(n > 0 for _, n in kept), sum(n for _, n in kept))
    signatures = []
    for clock, path in (("gap sums", gap_file), ("S01", s01_file)):
        revised = rows(path)
        assert len(revised) == 3960
        assert all(a[k] == b[k] for a,b in zip(original,revised)
                   for k in ("Tag", "TsTo", "REC", "Focal"))
        extra = revised[len(original):]
        parents = [r for r,n in cuts for _ in range(n)]
        assert all(a[k] == b[k] for a,b in zip(parents,extra) for k in ("Tag","REC","Focal"))
        data, _, stats = load(raw, register, extra)
        print(clock, dict(stats))
        signatures.append(pattern(data))
        result(data)
    print("same ordered roles and gap categories", signatures[0] == signatures[1])


if __name__ == "__main__":
    main(*sys.argv[1:])
