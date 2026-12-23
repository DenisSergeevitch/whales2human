"""Clock and suspected release checks on the original edge set."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import graph, sources, MS, SEC
from matching import summarize, table

# W02 dive.py. Restrict only tagged dates with an actual flag.
FLAGS = {"106a": 30655, "061b": 26830, "085a": 34260}


def check(root, out):
    records, trusted, _ = sources(root)
    edges, greedy = graph(root)
    clean, audit = [], []
    for e in edges:
        flags, ongoing = [], []
        switches, common = [], []
        for i in e.key:
            x = trusted[i]
            anchor = x.start+sum(x.gaps[:e.click-1])
            shared = x.start+sum(x.gaps[:e.click-2])+100*MS
            horizon = shared+2*SEC
            block = records[x.rec]
            assert max(y.end for y in block) >= horizon
            ongoing.append(any(y.wearer != x.wearer and y.start <= shared <= y.end for y in block))
            future = sorted((y.start-shared, y.row, y.wearer)
                            for y in block if y.row != i and shared <= y.start <= horizon)
            if future:
                assert future[0][0] > 0 and future[0][1] in trusted
                assert len(future) == 1 or future[0][0] != future[1][0]
            switches.append(int(bool(future and future[0][2] != x.wearer)))
            common.append(next((t for t, _, side in future if side != x.wearer), 2*SEC))
            flags.append(x.tag in FLAGS and max(anchor+2*SEC, x.end) >= (FLAGS[x.tag]-30)*SEC)
        if not any(flags):
            clean.append(e)
        audit.append(dict(alarm=e.alarm, peer=e.peer, flag=any(flags), shared_ongoing=any(ongoing),
                          switch=e.switch, shared_switch=switches[0]-switches[1],
                          wait=e.wait, shared_wait=common[1]-common[0]))
    print("shared clock ongoing", sum(a["shared_ongoing"] for a in audit),
          "greedy", sum(a["shared_ongoing"] for a,e in zip(audit, edges) if e in greedy))
    print("switch discrepancies", sum(a["switch"] != a["shared_switch"] for a in audit))
    print("retained", len(clean), "removed tags", sorted({e.tag for e in edges if e not in clean}))
    print("greedy retained", len(set(clean) & set(greedy)))
    print("shared clock for original pairs")
    for a, e in zip(audit, edges):
        if e in greedy and (a["shared_wait"] or e.wait):
            print(e.key, a["wait"]/MS, a["shared_wait"]/MS)
    full = [e for e in greedy if e in clean]
    rows, bounds, examples = [], [], []
    for label in ("all", "priority", "local"):
        sets = [e for e in clean if label != "local" or e.same_rec]
        cnt, b, ex = summarize(sets, full, label)
        rows.extend(cnt)
        bounds.extend(b)
        examples.extend(ex)
    table(out/"guard-clocks.csv", audit)
    table(out/"guard-dates.csv", rows)
    table(out/"guard-ranges.csv", bounds)
    table(out/"guard-examples.csv", examples)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
