"""The checks named in plan.md, then those added after the score. python3 checks.py"""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import luck  # noqa: E402
import rows  # noqa: E402

R = dict(enumerate(rows.frame()))
OURS = "Danikanik"                                          # named in the row


def page(n):
    return (re.findall(r"\]\(((?:theories|discoveries|experiments)/[\w/.-]+?\.md)", R[int(n)]) or [""])[0]


def show(name, keep, base=None):
    print(f"\n{name}")
    luck.line("listener", [t for t in (base or T) if keep(t)])


T = luck.tests(HERE / "final.csv", "listener")
if __name__ == "__main__":
    print("NAMED IN THE PLAN")
    show("pages in theories/failed or theories/current", lambda t: page(t["row"]).startswith(("theories/failed", "theories/current")))
    mine = {str(n) for n, r in R.items() if OURS in r}
    print("\nrows by us:", len(mine), "of", len(R))
    show("without our own rows", lambda t: t["row"] not in mine)
    show("without p printed as '<'", lambda t: not t["p"].startswith("<"))
    first = {}
    for t in T:
        first.setdefault(t["row"], t)
    show("one test per row, the first", lambda t: first[t["row"]] is t)
    print("\nADDED AFTER THE SCORE. Lists of the readers: limits as printed in the row, else .05")
    for f, name in (("a.csv", "reader A alone"), ("b.csv", "reader B alone")):
        show(name, lambda t: True, luck.tests(HERE / f, "listener"))
    show("the same tests with a limit of .05 for all", lambda t: True, [dict(t, a=.025 if t["sides"] == "two" else .05, hit=luck.number(t["p"]) <= .05 and t["direction"] != "opposite") for t in T])
    old = {"p": ".053", "hit": False, "q": .053}
    show("T-426 with its first value, before its correction", lambda t: True, [dict(t, **old) if t["row"] == "178" else t for t in T])
    show("without T-2251, which weighs the codas of T-1079 anew", lambda t: t["row"] != "384")
    show("passed only if the row says that its whole rule was met", lambda t: True, [dict(t, hit=t["hit"] and t["passed"] == "yes") for t in T])
    show("the tests that did not pass", lambda t: not t["hit"])
    cue = {(r["row"], r["p"]): r for r in csv.DictReader(open(HERE / "cue.csv"))}
    is_ = lambda t, k, v: cue[t["row"], t["p"]][k] == v
    print("\nBY CUE, sorted by the rule in cue.md after the review, results known")
    for k, name in (("sound", "a coda, a buzz or the clicks themselves"), ("hunt", "the companion begins, goes on with or ends a hunt, dive or stay"), ("move", "its depth, course, place or presence")):
        show(name, lambda t: is_(t, "cue", k))
        show("   an earlier question asked again on new recordings", lambda t: is_(t, "cue", k) and is_(t, "again", "yes"))
    print("\nBY CUE, as first read, blind to the results")
    show("sound, asked again", lambda t: is_(t, "blind_cue", "sound") and is_(t, "blind_again", "yes"))
    show("act, asked again", lambda t: is_(t, "blind_cue", "act") and is_(t, "blind_again", "yes"))
    print("\nWITHOUT ONE KIND OF RECORDING")
    for k in sorted({t["recordings"] for t in T}):
        show("without " + k, lambda t: t["recordings"] != k)
    print("\nTHE PASSES")
    for t in T:
        if t["hit"]:
            print(f"   row {t['row']}, p {t['p']}, {t['recordings']}, limit {t['limit']}, whole rule met: {t['passed']}, {'ours, ' if t['row'] in mine else ''}{R[int(t['row'])].split(' | ')[1].strip()[:110]}")
    print("\nAN EARLIER LEAD ON NEW RECORDINGS")
    for t in T:
        if is_(t, "again", "yes"):
            print(f"   row {t['row']}, p {t['p']}, limit {t['limit']}, {'passed' if t['hit'] else 'not'}, {cue[t['row'], t['p']]['cue']}, {R[int(t['row'])].split(' | ')[1].strip()[:110]}")
