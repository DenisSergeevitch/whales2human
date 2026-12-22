"""Post-result diagnostics, run alongside partner_shape.py."""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_shape as p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    marks = p.read(parser.parse_args().source)
    byid = {c.row: c for c in marks}
    bad = p.disputed(marks)
    rows, _ = p.select(marks, bad)
    loose, _ = p.select(marks, set())
    print("Before / after checking disputed credits", len(loose), len(rows))
    old = {r["a"]: r for r in loose}
    print("Omitted A", sorted(set(old)-{r["a"] for r in rows}))
    print("Common rows with changed features", sum(old[r["a"]]["f"] != r["f"] for r in rows))
    for k in ("b0", "b1"):
        relevant = [r for r in loose if r[k] is not None]
        print(k, "eligible before credit check", len(relevant), "disputed",
              sum(r[k] in bad for r in relevant), "extending beyond A5",
              sum(byid[r[k]].end > byid[r["a"]].five for r in relevant))
    # Extra exploratory guard after finding a B0 extending past A5.
    earlier = [r for r in rows if all(byid[r[key]].end < byid[r["a"]].start
                                      for key in ("a0", "b0", "b1") if r[key])]
    strict = [r for r in earlier if r["ended"]]
    for k in ("a0", "b0", "b1"):
        print(k, "used beyond A5", [r["a"] for r in rows if r[k] and
                                     byid[r[k]].end > byid[r["a"]].five])
    for name, group in [("prior finished", earlier), ("both sides finished", strict),
                        ("without credit exclusion", loose)]:
        print(name, len(group), p.summarize(p.forecast(group))["dates_mean"])
    for day in sorted({r["day"] for r in rows}):
        reduced = p.forecast([r for r in rows if r["day"] != day])
        print("Delete and refit", day, p.summarize(reduced)["dates_mean"]["gain"])
    reparam = [{**r, "f": r["f"][:-1]+[byid[r["a0"]].shape]} for r in rows]
    print("Replace x with r(A0)", p.summarize(p.forecast(reparam))["dates_mean"])
    short = [{**r, "f": r["f"][:5]+[0.]+r["f"][6:]} for r in rows]
    print("H without A0 lag", p.summarize(p.forecast(short))["dates_mean"]["H"])
    groups = defaultdict(list)
    for r in rows:
        groups[r["rec"], r["role"]].append(r)
    linked = [a["a"] == b["a0"] for seq in groups.values() if len(seq) > 1
              for a, b in zip(seq, seq[1:] + seq[:1])]
    print("Shifted x includes current A as history", sum(linked), "/", len(linked))
    # Separate the effect of changing rows from that of retraining.
    sizes = {r["a"]: len(g) for g in groups.values() for r in g}
    frozen = p.forecast(rows)
    for multi in (True, False):
        group = [r for r in frozen if (sizes[r["a"]] > 1) == multi]
        stats = p.summarize(group)
        print("Fixed predictions, repeated REC/role", multi, stats["n"], stats["days"],
              stats["dates_mean"])
        print("C minus F by day", {d: a["gain"] for d, a in stats["daily"].items()})


if __name__ == "__main__":
    main()
