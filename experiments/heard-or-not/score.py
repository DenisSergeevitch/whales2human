"""Pooled score of the coded comparisons. Written before any page of the frame was coded.

python3 -I experiments/heard-or-not/score.py --self-test
python3 -I experiments/heard-or-not/score.py --check      quotes stand on the pages, numbers stand in the quotes
python3 -I experiments/heard-or-not/score.py              the two votes and the named checks
python3 -I experiments/heard-or-not/score.py --corrected  the same with added.csv, written after the first score
python3 -I experiments/heard-or-not/score.py --third      the same with third.csv too, written after review, and more checks
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]
TARGET = .64          # share expected if a typical page had 10% power (one-sided .05)
DRAWS, TAIL = 10000, .0125


def number(s):
    return float(s.replace("\u2212", "-").replace(",", "").replace("+", "").rstrip("%"))


def ahead(r):
    """1 if the real cue did better in the predicted direction, 0 if worse, .5 if equal as printed."""
    a, b = number(r["real"]), number(r["control"])
    if r["better"] == "lower":
        a, b = -a, -b
    return .5 if a == b else float(a > b)


def share(rows):
    return sum(r["x"] for r in rows) / len(rows)


def interval(rows, seed=1):
    groups = defaultdict(lambda: [0, 0])
    for r in rows:
        groups[r["owner"]][0] += r["x"]
        groups[r["owner"]][1] += 1
    groups, rng, out = list(groups.values()), random.Random(seed), []
    for _ in range(DRAWS):
        pick = rng.choices(groups, k=len(groups))
        out.append(sum(g[0] for g in pick) / sum(g[1] for g in pick))
    out.sort()
    return out[int(TAIL * DRAWS)], out[int((1 - TAIL) * DRAWS) - 1]


def word(rows, lo, hi):
    kinds = {r["recordings"] for r in rows}
    left = [share([r for r in rows if r["recordings"] != k]) for k in kinds] if len(kinds) > 1 else [share(rows)]
    if lo > .5 and min(left) > .5:
        return "ahead" + (", smaller than target" if hi < TARGET else "")
    if hi < .5 and max(left) < .5:
        return "behind"
    return "no lean, target excluded" if hi < TARGET else "undecided"


def line(name, rows):
    if not rows:
        return f"{name}: none"
    lo, hi = interval(rows)
    c = Counter(r["x"] for r in rows)
    return (f"{name}: {c[1.0]} ahead, {c[0.0]} behind, {c[.5]} equal of {len(rows)} on {len({r['owner'] for r in rows})} owners: "
            f"{100 * share(rows):.1f}% ({100 * lo:.1f} to {100 * hi:.1f}) {word(rows, lo, hi)}")


def flat(s):
    return re.sub(r"\s+", " ", re.sub(r"\]\([^)]*\)", "]", s)).strip()


def table(name):
    return list(csv.DictReader((HERE / name).open()))


def corrected(*names):
    """codes.csv with the rows of each file, which replace a row of the same page and type, and a page's `nothing`."""
    old = table("codes.csv")
    for name in names:
        new = table(name)
        gone = {(r["page"], r["type"]) for r in new} | {(r["page"], "nothing") for r in new}
        old = [r for r in old if (r["page"], r["type"]) not in gone] + new
    return old


def files():
    """added.csv for --corrected, added.csv and third.csv for --third."""
    return ["added.csv", "third.csv"] if "--third" in sys.argv else ["added.csv"] if "--corrected" in sys.argv else []


def load(coded):
    pages = {r["page"]: r for r in table("frame.csv")}
    rows = []
    for r in coded:
        r.update({k: pages[r["page"]][k] for k in ("owner", "recordings", "cue")})
        if r["better"] in ("higher", "lower"):
            r["x"] = ahead(r)
        rows.append(r)
    return pages, rows


DISPLACED = re.compile(r"shift|rotat|shuffl|permut|decoy|sham|wrong|other dates?|random|matched|placebo|displac|control", re.I)


def planned(page, kind):
    """yes if a file of this repository linked from the page, with 'plan' in its name, has a word for such a control."""
    from frame import UNHEARD
    words = UNHEARD if kind == "unheard" else DISPLACED
    here = ROOT / page
    for link in set(re.findall(r"\]\(([^)#\s]+)", here.read_text())):
        target = (here.parent / link).resolve() if "://" not in link else None
        if target and "plan" in target.name.lower() and target.is_file() and words.search(target.read_text(errors="ignore")):
            return "yes"
    return "no"


def check(rows):
    bad = 0
    for r in rows:
        if r["type"] not in ("displaced", "unheard"):
            continue
        text = flat((ROOT / r["page"]).read_text())
        for q in r["quote"].split(" ... "):
            if flat(q) not in text:
                bad += 1
                print("not on the page:", r["page"], "|", q)
        for k in ("real", "control"):
            if r[k] and not re.search(r"(?<![\d.])" + re.escape(r[k].lstrip("+-\u2212")) + r"(?!\d)", r["quote"]) and "derived" not in r["note"]:
                bad += 1
                print("number not in the quote:", r["page"], k, r[k])
    seen = Counter((r["page"], r["type"]) for r in rows)
    bad += sum(n > 1 for n in seen.values())
    print("faults:", bad)
    return bad


def apart(r):
    """Distance of the two numbers as a part of the larger one."""
    a, b = number(r["real"]), number(r["control"])
    return abs(a - b) / max(abs(a), abs(b)) if a != b else 0


def pairs(H, U):
    """Pages with both comparisons: how often the answer changes with the stand-in, and the difference of the two shares."""
    u = {r["page"]: r["x"] for r in U}
    both = [(r["owner"], r["x"], u[r["page"]]) for r in H if r["page"] in u]
    n = Counter((d, e) for _, d, e in both)
    print(f"{len(both)} pages with both. Ahead of displaced {sum(d == 1 for _, d, _ in both)}, of these behind unheard {n[1.0, 0.0]}. "
          f"Behind displaced {sum(d == 0 for _, d, _ in both)}, of these ahead of unheard {n[0.0, 1.0]}")
    groups = defaultdict(list)
    for o, d, e in both:
        groups[o].append(d - e)
    groups, rng = list(groups.values()), random.Random(1)
    a, b = [], []
    for _ in range(DRAWS):
        pick = rng.choices(groups, k=len(groups))
        a.append(sum(map(sum, pick)) / sum(map(len, pick)))
        b.append(sum(sum(g) / len(g) for g in pick) / len(pick))
    for name, mid, draws in (("equal pages", sum(map(sum, groups)) / len(both), a),
                             ("equal owners", sum(sum(g) / len(g) for g in groups) / len(groups), b)):
        draws.sort()
        print(f"  displaced share less unheard share, {name}, {len(groups)} owners: {100 * mid:+.1f} points "
              f"({100 * draws[int(TAIL * DRAWS)]:+.1f} to {100 * draws[int((1 - TAIL) * DRAWS) - 1]:+.1f})")


def to_ahead(rows):
    """How many more pages, all ahead and each from a new owner, would lift the whole range above 50%."""
    for k in range(1, 100):
        if interval(rows + [{"x": 1., "owner": f"new {i}"} for i in range(k)])[0] > .5:
            return k


def after_review(H, U):
    """Asked for in the review of 27 December 2026. No vote."""
    print("\nAfter review, no vote")
    pairs(H, U)
    doubt = load(table("doubtful.csv"))[1]
    for name, S in (("displaced", H), ("unheard", U)):
        for folder in ("current", "failed"):
            print(" ", line(f"{name}, folder {folder}", [r for r in S if f"/{folder}/" in r["page"]]))
        for k in ("Norway", "Dominica 2014-2016"):
            print(" ", line(f"{name} without {k}", [r for r in S if r["recordings"] != k]))
        for least in (.01, .05):
            print(" ", line(f"{name}, numbers at least {least:.0%} apart", [r for r in S if apart(r) >= least]))
        extra = [r for r in doubt if r["type"] == name]
        print(" ", line(f"{name} with the {len(extra)} doubtful rulings counted", S + extra))
        order = [{(r["page"], r["type"]) for r in table(f)} for f in ("codes.csv", "added.csv")]
        for k, title in enumerate(("page and type coded in the first pass", "new in the second pass", "new in the third pass")):
            part = [r for r in S if (0 if (r["page"], name) in order[0] else 1 if (r["page"], name) in order[1] else 2) == k]
            c = Counter(r["x"] for r in part)
            print(f"  {name}, {title}: {c[1.0]} ahead, {c[0.0]} behind, {c[.5]} equal")
        print(f"  {name}: {to_ahead(S)} more pages, all ahead, would lift the range above 50%")
        top = {o for o, _ in Counter(r["owner"] for r in S).most_common(4)}
        print(f"  {name}, four owners with most pages: {sum(r['owner'] in top for r in S)} of {len(S)}")


def self_test():
    mk = lambda real, control, better: {"real": real, "control": control, "better": better}
    assert ahead(mk("4", "6.5", "lower")) == 1 and ahead(mk("4", "6.5", "higher")) == 0
    assert ahead(mk("\u22120.710", "\u22120.712", "higher")) == 1 and ahead(mk("5%", "5%", "higher")) == .5
    rng = random.Random(3)
    made = [{"x": float(rng.random() < .8), "owner": i % 40, "recordings": "abc"[i % 3]} for i in range(150)]
    assert word(made, *interval(made)).startswith("ahead")
    made = [{"x": float(i % 2), "owner": i % 41, "recordings": "abc"[i % 3]} for i in range(160)]
    assert word(made, *interval(made)) == "no lean, target excluded"
    print("self-test passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
        sys.exit()
    pages, rows = load(corrected(*files()))
    if "--check" in sys.argv:
        sys.exit(sum(check(part) for part in ([rows, load(table("doubtful.csv"))[1]] if "--third" in sys.argv else [rows])) > 0)
    scored = [r for r in rows if "x" in r]
    every = [r for r in scored if r["sub"] == "all"]   # plan.md, note of 27 December, rule 1: no vote
    H, U = ([r for r in scored if r["type"] == t and r["sub"] != "all"] for t in ("displaced", "unheard"))
    read = {r["page"] for r in rows}
    print(f"pages in the frame {len(pages)}, coded {len(read)}, with a scored comparison {len({r['page'] for r in scored})}")
    print("types", dict(Counter(r["type"] for r in rows)), "no direction", sum(r["better"] == "none" for r in rows))
    print(line("VOTE 1, real against displaced cue", H))
    print(line("VOTE 2, real against unheard cue", U))
    both = {r["page"] for r in H} & {r["page"] for r in U}
    print("\nNo vote")
    print(line("Vote 1 with the unmatched contrasts added", H + every))
    print(line("Vote 1 on pages with both", [r for r in H if r["page"] in both]))
    print(line("Vote 2 on pages with both", [r for r in U if r["page"] in both]))
    t = Counter(((next(r["x"] for r in H if r["page"] == p)), next(r["x"] for r in U if r["page"] == p)) for p in both)
    print("pages with both, (displaced, unheard):", dict(sorted(t.items())))
    for name, S in (("displaced", H), ("unheard", U)):
        for key in ("sub", "recordings", "cue"):
            for k in sorted({r[key] for r in S}):
                part = [r for r in S if r[key] == k]
                print(f"  {name} {key}={k}: {100 * share(part):.0f}% of {len(part)}")
        big = Counter(r["owner"] for r in S).most_common(1)[0][0]
        print(" ", line(f"{name} without the owner with most pages", [r for r in S if r["owner"] != big]))
        print(" ", line(f"{name} without equal pairs", [r for r in S if r["x"] != .5]))
        plan = [r for r in S if planned(r["page"], name) == "yes"]
        print(" ", line(f"{name}, control named in the plan", plan))
    if "--third" in sys.argv:
        after_review(H, U)
