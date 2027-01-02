#!/usr/bin/env python3
"""The counts without the recorder dep03_s1, whose place on the chart is in question (#5709). After everything else, without a vote.   python3 site.py DATA A.csv B.csv"""
import pathlib
exec(open(pathlib.Path(__file__).parent / "attack.py").read().split('sets("as counted")')[0])
far = lambda q: q["place"] == "S1m"; print(f"dep03_s1: {sum(map(far, OLD))} old calls, {sum(map(far, NEW))} fresh, {len(set(P['block'][P['place'] == 'S1m']))} blocks; other recorders that share its like moments: {len({d for d, p in zip(P['dep'], P['place']) if p == 'S1m'}) - 1}")
k = ok & (P["place"] != "S1m"); G = fit(P, k)
for name, Q in (("first count", [q for q in OLD if q["up"]]), ("fresh", NEW), ("together", ALL)): go(f"without dep03_s1 | {name}", [q for q in Q if not far(q)], ok=k, F=G)
