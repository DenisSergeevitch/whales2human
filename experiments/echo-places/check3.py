"""Counts the three-microphone tests again from three_cases.csv. Standard library only: python3 -I check3.py
'holds' counts the 25 m square of the four-buoy place or one of its eight neighbours; 'exact' only the square itself."""
import csv, os
R = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "three_cases.csv"))))
for stretch in ("used", "new", "29dec"):
    A = {(r["pick"]): r for r in R if r["stretch"] == stretch and r["sound"] == "after_click"}
    B = {(r["pick"]): r for r in R if r["stretch"] == stretch and r["sound"] == "before_click"}
    tracks = {}
    for p in A.keys() & B.keys(): tracks.setdefault(A[p]["track"], []).append(p)
    share = lambda f: {t: sum(f(p) for p in ps) / len(ps) for t, ps in tracks.items()}
    alone, echo = share(lambda p: float(A[p]["off_alone"]) < 200), share(lambda p: float(A[p]["off"]) < 200)
    before, holds = share(lambda p: float(B[p]["off"]) < 200), share(lambda p: float(A[p]["holds"]))
    exact = share(lambda p: float(A[p]["holds_exact"])) if all(A[p]["holds_exact"] for p in A) else None
    mean = lambda d, skip=None: sum(v for t, v in d.items() if t != skip) / (len(d) - (skip is not None))
    def verdict(area):
        if len(tracks) < 6 or mean(alone) >= .9: return "NO VERDICT"
        if area is None: return "NOT KNOWN"
        ok = mean(area) >= .8 and all(mean(echo) - mean(o) >= .1 and all(mean(echo, t) > mean(o, t) for t in tracks) for o in (alone, before))
        return "PASS" if ok else "NOT PASSED"
    print(f"{stretch:5} {verdict(holds)} within 200 m: alone {mean(alone):.2f}, before the clicks {mean(before):.2f}, echoes {mean(echo):.2f}; "
          f"holds, neighbours allowed {mean(holds):.2f}; exact square {'not known' if exact is None else format(mean(exact), '.2f')}: {verdict(exact)}; "
          f"lowest gain without one track {min(mean(echo, t) - mean(alone, t) for t in tracks):.2f} and {min(mean(echo, t) - mean(before, t) for t in tracks):.2f}; "
          f"places {sum(map(len, tracks.values()))}, tracks {len(tracks)}, with one or two places {sum(len(p) < 3 for p in tracks.values())}")
