"""Conservative post hoc bounds from previous yes/no queries only."""

from collections import Counter
import base as b


def check(dest, streams, issues, extra, audit, policies):
    results = []
    byfile = {path.stem: (C, k) for path, k, n, C, *rest in streams}
    groups = ["May", "2018-05-20", "2018-05-23", "Remote", "2022", "2023"]
    for group in groups:
        for mode in policies:
            out = Counter()
            for r in issues:
                if r["mode"] != mode or group not in (r["panel"], r["period"]):
                    continue
                out["issued"] += 1
                out["triple"] += r["hit"]
                if not r["raw"]:
                    continue
                out["raw"] += 1
                key = r["file"], r["line"]
                e, a = extra[key], audit[key]
                C, k = byfile[r["file"]]
                z = int(C[r["j"], 2]) * k + k // 2
                d = [
                    int(a[col[:-6] + "d"])
                    for col, v in a.items()
                    if col.endswith("marked")
                    and not col.startswith("local")
                    and v == "1"
                    and int(a[col[:-6] + "d"]) >= 50
                ]
                assert bool(d) == bool(r["before"])
                if not d:
                    continue
                lo, hi = int(e["z"]) + (max(d) - 12) * k, int(e["z"]) + (min(d) + 12) * k
                assert z + 9 * k // 2 < lo <= hi
                out["timely"] += 1
                out["clean_timely"] += 1 - r["rail"]
                for m in "OMR":
                    center = z + k * r[m + "d"]
                    if center - 12 * k <= lo <= hi <= center + 12 * k:
                        out[m + "mark"] += 1
                        if r.get(m + "fhit", 0):
                            out[m + "both"] += 1
                            out[m + "clean_both"] += 1 - r["rail"]
            fields = ["issued", "triple", "raw", "timely", "clean_timely"] + [
                m + col for m in "OMR" for col in ("mark", "both", "clean_both")
            ]
            results.append(dict(group=group, mode=mode, **{c: out[c] for c in fields}))
    b.forecast.table(dest / "deadline.tsv", results)
