"""Check 3 again, chosen AFTER the score: 60 harmless differences that really change the words of the link.
audit.py plant also counted links that its change left as they were (no accent to lose, no colon to cut at). Found by @siriusfreak.

  python3 -I harmless.py LEDGER CACHE        LEDGER is SOURCES.md of b0a770703, CACHE the answers written by audit.py ask
"""
import collections, copy, random, re, sys, unicodedata
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a
c = a.c


def cut(s):
    t = re.split(r"[:?.] ", s)[0]
    return t if len(c.words(t)) >= 4 else s


KINDS = {"capitals": str.upper, "no accents": lambda s: "".join(x for x in unicodedata.normalize("NFKD", s) if not unicodedata.combining(x)),
         "data from": lambda s: "Data from: " + s, "markup": lambda s: "*" + s + "*", "cut": cut}


def main():
    ps, whole = a.load(sys.argv[1]); recs = a.records(ps, sys.argv[2]); cl = a.classes(ps, recs, whole)
    tit = [p for p, (k, _) in zip(ps, cl) if k in ("right", "detail") and len(c.words(p["label"])) >= 4 and "10." not in p["label"]]

    def test(p, how):
        return a.GROUP[c.compare(dict(copy.deepcopy(p), label=KINDS[how](p["label"])), recs[p["doi"]], whole[p["section"]])[0]]

    first = []; kept = a.harmless                       # the published draw, made again by audit.py itself
    a.harmless = lambda p, rng: first.append((p["label"], *(r := kept(p, rng)))) or r
    a.plant(ps, recs, whole, cl, sys.argv[2])
    same = collections.Counter(how for was, q, how in first if q["label"] == was)
    print("of these %d links, left as they were: %d" % (len(first), sum(same.values())), dict(same), "\n")
    print("places right by title with at least 4 words in the link:", len(tit))
    print("\nevery place that a change alters")
    can = {how: [p for p in tit if f(p["label"]) != p["label"]] for how, f in KINDS.items()}
    for how, q in can.items():
        r = collections.Counter(test(p, how) for p in q); print("  %-11s altered %3d of %d, still right %3d" % (how, len(q), len(tit), r["right"]), {k: v for k, v in r.items() if k != "right"} or "")
    rng = random.Random(a.SEED + 3); used = set(); rows = []
    free = lambda how: [p for p in can[how] if p["id"] not in used]
    order = sorted(can, key=lambda h: len(can[h]))              # the rarest kind first, an equal share of what is left, no place twice
    for i, how in enumerate(order):
        q = free(how)
        for p in rng.sample(q, min(len(q), (60 - len(rows)) // (len(order) - i))):
            used.add(p["id"]); rows.append((how, p, test(p, how)))
    ok = sum(k == "right" for *_, k in rows)
    print("\n60 altered links: still right %d of %d, needed 57:" % (ok, len(rows)), "PASS" if len(rows) == 60 and ok >= 57 else "FAIL", dict(collections.Counter(r[0] for r in rows)))
    for how, p, k in rows:
        print("  %-11s %-11s line %-5d %s | %s -> %s" % (k, how, p["line"], p["doi"], p["label"], KINDS[how](p["label"])))


main()
