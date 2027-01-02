"""Counts both evenings again from cases.csv. Standard library only: python3 -I check.py"""
import csv, math, os, statistics as st
rows = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.csv"))))
F = lambda r, k: float(r[k])
def summary(rs, key):
    tracks = {}
    for r in rs: tracks.setdefault(r[key], []).append(r)
    def score(ts):
        m = lambda f: sum(f(tracks[t]) for t in ts) / len(ts)
        return dict(area=m(lambda q: math.exp(st.median(math.log(F(r, "area") / F(r, "area_alone")) for r in q))),
                    holds=m(lambda q: sum(F(r, "holds") for r in q) / len(q)),
                    logp=m(lambda q: sum(F(r, "logp") - F(r, "logp_alone") for r in q) / len(q)),
                    off=m(lambda q: st.median(F(r, "off") for r in q)), alone=m(lambda q: st.median(F(r, "off_alone") for r in q)))
    ok = lambda s: s["area"] <= .5 and s["holds"] >= .8 and s["logp"] > 0
    T = sorted(tracks); s = score(T)
    return s, ok(s) and all(ok(score([t for t in T if t != x])) for x in T), len(T), len(rs)
for day, keys in (("2024-01-01", ["track"]), ("2024-01-11", ["track_merged", "track"])):
    for key in keys:
        for sound in ("after_click", "before_click"):
            s, p, n, c = summary([r for r in rows if r["evening"] == day and r["sound"] == sound], key)
            print(f"{day} {key:12} {sound:12} {'PASS' if p else 'NOT PASSED':10} area {s['area']:.2f} holds {s['holds']:.2f} logp {s['logp']:+.2f} off {s['off']:.0f} m (two microphones alone {s['alone']:.0f} m) cases {c} tracks {n}")
