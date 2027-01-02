"""The claims that hold. For every command with a published yes that depends on who answered whom: on how many moved tables is that value as strong as the published one?

  python3 -I experiments/no-answer/claims.py DECIDED.csv [CLAIMS.csv]

DECIDED.csv comes from `sort.py decide`. As strong is a p as small, or a range on the same side of zero. Values that the moved tables cannot judge are left
out as in read.py, and so is a value whose line stands on fewer than three quarters of the fresh tables. A command stands in CLAIMS.csv with the one of its
published yes that the fewest tables match, counted in the world where more of them do. What this value needs, by the tables that match it:

  the moment             at most 1 of 20 (none of 10) in `turned` and in `family`
  the exchange           5 of 20 (4 of 10) or more in `turned`, fewer in `family`
  the family or less     5 of 20 (4 of 10) or more in `family`
  not clear              anything between

This says on which tables a value goes away. It does not say that no answer is in it: see windows.py for what the moves leave in place.
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import read  # noqa: E402

WORLDS = "turned", "family"
NEEDS = "the moment", "the exchange", "the family or less", "not clear"


def share(v, world):
    return int(v[f"{world}_as_strong"]) / int(v[f"{world}_asked"])


def needs(v):
    many = {w: share(v, w) >= (.25 if int(v[f"{w}_asked"]) == 20 else .4) for w in WORLDS}
    few = all(share(v, w) <= .05 for w in WORLDS)
    return NEEDS[2] if many["family"] else NEEDS[1] if many["turned"] else NEEDS[0] if few else NEEDS[3]


def judged(v):
    return v["moves"] and v["about"] != read.ASIDE and all(int(v[f"{w}_asked"]) and int(v[f"{w}_tables"]) >= .75 * int(v[f"{w}_asked"]) for w in WORLDS)


def main(decided, out=None):
    known, found = read.load(decided)
    rows, lost = [], []
    for k, vs in found.items():
        yes = [v for v in vs if v["published_yes"] == "1"]
        good = [v for v in yes if judged(v)]
        if yes and not good:
            lost.append(k)
        if good:
            v, row = min(good, key=lambda v: max(share(v, w) for w in WORLDS)), known[k]
            rows.append(dict(id=k, program=row["program"], page=row["page"], about=v["about"], concludes=row["concludes"], needs=needs(v), values=len(good), published=v["published"],
                             **{w: f"{v[f'{w}_as_strong']} of {v[f'{w}_asked']}" for w in WORLDS}, line=v["line"]))
    if out and rows:
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    print(f"{len(rows)} commands have a published yes that these tables can judge, {len(lost)} more have one that they cannot: {' '.join(lost)}")
    for name in (*read.CLASSES, None):
        some = [r for r in rows if name in (None, r["about"])]
        if some:
            tell(name or "all", some)
    for said in ("yes", "open", "no"):
        tell(f"two whales, their pages conclude {said}", [r for r in rows if r["about"] == read.TWO and r["concludes"] == said])
    print("\nThe values that the first lines of a page quote for a yes about two whales (yes.csv):")
    for row, v in read.quoted(found):
        told = ", ".join(f"{w}: yes on {v[f'{w}_yes']}, as strong on {v[f'{w}_as_strong']} of {v[f'{w}_asked']}" for w in (*WORLDS, "all") if int(v[f"{w}_asked"]))
        kind = "" if v["about"] == read.TWO else f"about {v['about']}, not counted here. "
        print(f"  {row['page']}, command {row['id']}: {kind}{needs(v) if judged(v) else 'not judged'}. {told}. {row['line'][:110]}")


def tell(name, rows):
    by = Counter(r["needs"] for r in rows)
    print(f"{name}: {len(rows)} commands on {len({r['page'] for r in rows})} pages.", ", ".join(f"{by[x]} {x}" for x in NEEDS))


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print(__doc__)
    elif len(sys.argv) in (2, 3):
        main(*sys.argv[1:])
    else:
        sys.exit(__doc__)
