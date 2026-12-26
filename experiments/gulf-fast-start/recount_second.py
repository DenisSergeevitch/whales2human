#!/usr/bin/env python3
"""The second program for the second round, written from the text of plan-whole.md and not from second.py. It hears with recount.py.

It takes the list of calls (whole.csv, and for the first round what recount.py found), reads every new call again from the
archive, follows every echo, makes encounters, lots and votes itself and counts both questions.

    python3 recount_second.py whole-recount.csv
"""
import csv, hashlib, random, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from scipy.stats import beta, hypergeom
import recount as ear, whale

HERE = __file__.rsplit("/", 1)[0] + "/"
read = lambda name: list(csv.DictReader(open(HERE + name)))
WAYS = ("down", "level", "up")


def again(r): return dict(ear.one(r), H=r["H"], new=r["new"])


def main(out):
    place = {r["deployment"]: r for r in read("deployments.csv")}; new = read("whole.csv"); old = {r["call"]: r for r in read("recount.csv")}; first = [r for r in read("calls.csv")]; name = lambda r: f"{r['file']}@{float(r['start']):.4f}"
    for d in place: ear.FILES.update({(d, whale.stamp(n)): (n, s) for n, s, _ in whale.recordings(d)})
    J = [dict(r, H=float(place[r["deployment"]]["depth_m"]) - 10, new=True) for r in new] + [dict(r, H=float(place[r["deployment"]]["depth_m"]) - 10, new=False) for r in first if old[name(r)]["ms"]]      # old calls without an echo need no second reading
    with Pool(8) as p:
        A = p.map(again, J, chunksize=4); had = {r["call"] for r in A}
        for r in first:
            o = old[name(r)]
            if o["call"] not in had: A.append(dict(call=o["call"], deployment=o["deployment"], clock=whale.clock(ear.FILES[r["deployment"], r["file"]][0]) + float(r["start"]), kind=o["kind"], readable=o["readable"] == "True", ms=None, open=o["open"], new=False, first_program=o["first_program"]))
        deep = [r for r in A if r.get("readable") and r["ms"] is not None]
        for r, w in zip(deep, p.map(ear.follow, deep, chunksize=1)): r["way"] = w
    A.sort(key=lambda r: (r["deployment"], r["clock"])); e = 0
    for a, b in zip([None] + A, A):
        if a and (a["deployment"] != b["deployment"] or b["clock"] - a["clock"] >= 21600): e += 1
        b["encounter"] = e
    eye = {r["call"]: r["eye"] for f in ("deep.csv", "looks.csv", "whole-looks.csv") for r in read(f) if r["eye"]}; fresh = [r for r in A if r["new"]]; print(f"{len(fresh)} new calls, {sum(r['kind'] == r['first_program'] for r in fresh)} of the same kind here, {sum(r['kind'] in ('none', 'not found') for r in fresh)} not a call here; {sum(bool(r.get('readable')) for r in A)} readable calls in all")

    C = [r for r in fresh if r.get("way") in WAYS]; unseen = [r for r in C if r["call"] not in eye]; print(f"\nfirst question: {len(C)} deep callers with a known way, {len(unseen)} without a look, {sum(eye.get(r['call']) == 'not' for r in C)} struck out"); C = [r for r in C if eye.get(r["call"]) == "call"]; E = defaultdict(list); dice = random.Random(2)
    for r in C: E[r["encounter"]].append((r["kind"], r["way"]))
    part = lambda X, k: sum(a == k and w == "down" for a, w in X) / max(1, sum(a == k for a, _ in X)); F, D = [], []
    for _ in range(10000):
        X = [x for _ in E for x in dice.choice(list(E.values()))]
        if any(a == "fast" for a, _ in X):
            F.append(part(X, "fast"))
            if any(a == "slower" for a, _ in X): D.append(part(X, "fast") - part(X, "slower"))
    X = [x for v in E.values() for x in v]; F.sort(); D.sort(); top, low = F[int(.975 * len(F))] if F else 1, D[int(.05 * len(D))] if D else -1; many = sum(any(a == "fast" for a, _ in v) for v in E.values())
    for k in ("fast", "slower"): print(" ", k, dict(Counter(w for a, w in X if a == k)))
    one = "a tie" if part(X, "fast") >= 2 / 3 and low > 0 else "no tie" if many >= 10 and top < 2 / 3 and low <= 0 else "open"; print(f"  fast {part(X, 'fast'):.0%} (at most {top:.0%}) in {many} encounters, slower {part(X, 'slower'):.0%}, difference at least {low:+.0%}: {one}")

    lots = defaultdict(list); V = []; dumb = 0
    for r in A:
        if r.get("readable"): lots[r["encounter"], r["kind"]].append((hashlib.sha256(r["call"].encode()).hexdigest(), r))
    for k, L in lots.items():
        for _, r in sorted(L, key=lambda x: x[0])[:5]:
            dumb += r["call"] not in eye
            if eye.get(r["call"]) == "call": r["vote"] = r.get("way", "no echo"); V.append(r); break
    ears = defaultdict(lambda: [0, 0])
    for r in read("hearing.csv"): ears[r["place"]][0] += int(r["heard"]) - int(r["fooled"]); ears[r["place"]][1] += int(r["readable"])
    whole = sum(v[0] for v in ears.values()) / sum(v[1] for v in ears.values()); N = {k: Counter(r["vote"] for r in V if r["kind"] == k) for k in ("fast", "slower")}; n, m = (sum(c.values()) for c in N.values()); S = sum((ears[q][0] / ears[q][1] if ears[q][1] >= 50 else whole) * float(place[r["deployment"]]["dives_seen"]) * float(r["open"]) for r in V if r["kind"] == "fast" for q in [place[r["deployment"]]["place"]]) / n
    a, b = N["fast"]["down"], N["slower"]["down"]; k = a + N["fast"]["cannot tell"]; most = min(1., beta.ppf(.9875, k + 1, n - k) / S) if k < n else 1.; p = hypergeom.sf(a - 1, n + m, a + b, n); told = sum(N["fast"][w] for w in WAYS)
    two = "carries over" if p <= .025 and told and a >= 2 / 3 * told else "does not carry over" if most < 2 / 3 else "undecided"
    print(f"\nsecond question, votes by lot ({dumb} calls passed over that nobody looked at)\n  fast {dict(N['fast'])} of {n}\n  slower {dict(N['slower'])} of {m}\n  p = {p:.2g}, S = {S:.2f}, at most {most:.0%} of fast callers go down: {two}")
    print("\nBOTH, by the second program:", "does not carry over" if (one, two) == ("no tie", "does not carry over") else "carries over" if (one, two) == ("a tie", "carries over") else "undecided")
    with open(out, "w", newline="") as f: w = csv.DictWriter(f, "call deployment encounter new first_program kind clicks first4 m clutter open readable strong ms way vote".split(), extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(r for r in A if r["new"] or r.get("way") or r.get("vote"))


if __name__ == "__main__": main(sys.argv[1])
