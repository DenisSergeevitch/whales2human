"""Run from the repository root with Python 3.10 or later."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

from bounds import solve
from panel import read, blocks, census, DATES, TAGS


def run(name, groups, linked=()):
    all_parts = sum(groups.values(), [])
    n, count, e, s, expected, pooled = census(all_parts)
    print(name, "marks blocks edges switches within pooled",
          n, count, e, s, f"{expected:.6f}", f"{pooled:.6f}")
    if name == "main":
        assert (n, count, s) == (2888, 221, 1278)
        assert (round(expected, 2), round(pooled, 2)) == (1015.85, 1268.04)
    panels = {"all": list(groups)}
    if name == "main":
        for d in DATES:
            panels[d] = [d]
            panels["omit-"+d] = [i for i in DATES if i != d]
        for component in linked:
            if len(component) > 1:
                panels["omit-"+"+".join(component)] = [i for i in DATES if i not in component]
    for mode in (["missing", "flip", "mixed", "remove"] if name == "main"
                 else ["missing", "flip"]):
        cap = min(n, max(8, int(s-expected)+1))
        while True:
            rows = solve(groups, mode, panels, cap)
            if rows is not None:
                break
            cap *= 2
        print("mode panel N cost start previous minimum inserted edited_blocks")
        for panel, (k, v, before, end, missing, touched) in rows.items():
            total = sum(len(w) for d in panels[panel] for w, _ in groups[d])
            prev = f"{before:.8f}" if k else "-"
            print(mode, panel, total, k, f"{v:.8f}", prev,
                  f"{end:.8f}", missing, touched, flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("s19a")
    args = p.parse_args()
    rows, linked = read(args.s19a)
    print("linked dates", linked)
    for tag in TAGS:
        parts, drops = blocks(rows[tag])
        print(tag, len(rows[tag]), dict(drops), census(parts)[:4])
    for name, gap, swaps in [("main", 10, False), ("swaps", 10, True),
                             ("two", 2, False), ("thirty", 30, False)]:
        groups = {tag[2:5]: blocks(rows[tag], gap, swaps)[0] for tag in TAGS}
        if swaps:
            print("eligible pairs", sum(m.count("1") for g in groups.values() for w,m in g))
        run(name, groups, linked)
    run("clocks", {"artificial": [("01"*10, "0"*19)]})


if __name__ == "__main__":
    main()
