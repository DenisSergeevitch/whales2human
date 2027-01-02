#!/usr/bin/env python3
"""Where every one of the calls went: a class, a reason and, for the callers whose echo comes 100 ms or later, a row of their own.

    python3 every_call.py        after move.py, in the same folder. Writes every-call.csv and every-deep-caller.csv
"""
import csv
from collections import Counter
import move as m, second as q
from score import CLEAN, OPEN, PLACES, delay, heard, key, readable, strong

CLASSES = ("no open space after its clicks: other clicks hide more than half of it", "other sound right before its clicks is as loud as an echo would be", "no echo heard: near the surface, or too far away",
           "echo after less than 100 ms: at least 16 m deep", "echo after 100 ms or more: at least 75 m deep")
WHY = {"": "way not beyond doubt", "struck": "the eye does not take it for a call", "later": "passed over: five other calls of its encounter came first by lot", "lot": "another call of its encounter has the vote by lot", "vote": "votes"}


def place(r):
    if readable(r): return (3 if delay(r) < m.DEEP else 4) if heard(r) else 2
    return 1 if r["clutter"] is not None and r["clutter"] > CLEAN else 0


def main():
    R = q.calls(); eye, saw = q.words(); late = {r["call"]: r["eye"] + ", after the count" for r in q.rows("looks-after.csv")}; G = {r["name"]: r for r in q.rows("sure-callers.csv") if r["turned"] == "0"}; E = {r["call"]: r for r in q.rows("whole-ways.csv")}
    looked, V = {key(r) for r in m.deep(R)}, {key(r) for r in m.votes(R, eye)}; both = {key(r) for r in q.votes(R, eye).values()}; A, D = [], []
    for r in R:
        k, c = key(r), place(r); A.append(dict(call=k, recorder=r["deployment"], encounter=r["encounter"], kind=r["kind"], reason=CLASSES[c], echo_ms=f"{delay(r):.1f}" if c > 2 else "", eye=eye.get(k, ""), votes=" and ".join(w for w, S in (("first count", V), ("second count", both)) if k in S)))
        if c == 4:
            g, known = G.get(k, {}), G.get(k, {}).get("way") in q.KNOWN
            why = "" if not known else "struck" if eye.get(k) == "not" else "later" if k not in looked else "vote" if k in V else "lot"
            D.append(dict(call=k, recorder=r["deployment"], encounter=r["encounter"], kind=r["kind"], echo_ms=f"{delay(r):.0f}", at_least_m=f"{.75 * delay(r):.0f}", way=g.get("way", "cannot tell"), ms_per_s=(g["speed"] if g["way"] in m.MOVES else g["level_speed"]) if known else "", moving_line=g.get("move", ""), level_line=g.get("level", ""), before_clicks=g.get("back", ""), way_rule_e=E[k]["way"], eye=eye.get(k) or late.get(k, ""), why=WHY[why]))
    for name, T in (("every-call.csv", A), ("every-deep-caller.csv", D)):
        with open(q.HERE / name, "w", newline="") as f: w = csv.DictWriter(f, list(T[0]), lineterminator="\n"); w.writeheader(); w.writerows(T)
    print(len(A), "calls in", len({r["encounter"] for r in A}), "encounters"); n = Counter(r["reason"] for r in A)
    for c in CLASSES: print(f"   {n[c]:5d}  {c}: " + ", ".join(f"{sum(r['reason'] == c and PLACES[r['recorder']]['place'] == p for r in A)} at {p}" for p in sorted({PLACES[r['recorder']]['place'] for r in A})))
    print(f"\n{len(D)} callers with an echo after 100 ms or more, in {len({r['encounter'] for r in D})} encounters"); n = Counter(r["why"] for r in D)
    for w in WHY.values(): X = [r for r in D if r["why"] == w]; k = Counter(r["way"] for r in X); print(f"   {n[w]:5d}  {w}" + (f": {k['up']} up, {k['level']} level, {k['down']} down" if w != WHY[""] else ""))


if __name__ == "__main__": main()
