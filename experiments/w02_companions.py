"""W02 · H8: do other whales use regular codas while the tag wearer descends?

Standalone reproduction of the pre-registered H8 test (plan: w02-companions-plan.md)
and its skeptic checks S1-S3, plus one post-hoc date split (D1) that was not planned.

    python3 -I experiments/w02_companions.py --dialogues S01/sperm-whale-dialogues.csv --tags S06

Needs numpy and scipy (for the .mat depth files). Runs in about a minute.
"""
import argparse
import csv
import random
from pathlib import Path

TAGS = ["sw14_106a", "sw14_106b", "sw14_114b", "sw14_119a", "sw14_119b", "sw15_061b", "sw15_078a", "sw15_078b",
        "sw15_078c", "sw15_085a", "sw15_090a", "sw15_090b", "sw14_114a", "sw15_091a", "sw15_091b", "sw15_097a",
        "sw15_100a", "sw15_100b", "sw16_115b", "sw16_133a"]


def depth_series(path):
    """Depth (m) and pitch (deg) at 10 Hz, as in w02-new-tags-plan.md amendment 1."""
    import numpy as np
    from scipy.io import loadmat
    from scipy.ndimage import median_filter
    d = loadmat(str(path), squeeze_me=True, variable_names=["p", "fs", "pitch"])
    assert d["fs"] == 10
    raw = np.asarray(d["p"], float); raw[0] = raw[1]
    depth = np.roll(median_filter(raw, 5, mode="nearest"), 2); depth[:4] = np.nan
    deep = np.where(np.nan_to_num(depth) > 10)[0]
    end = int(deep[-1]) + 1 if len(deep) else 0
    return depth[:end], np.degrees(np.asarray(d["pitch"], float)[:end])


def is_regular(c):
    """Frozen call-type rule: each of the first four gaps is 20-30% of their sum."""
    g = [float(c["ICI%d" % k]) for k in range(1, 5)]; s = sum(g)
    return all(.2 <= x / s <= .3 for x in g)


def state(sp, pitch, steep_up=False):
    """Wearer state from 5-s vertical speed (m/s, positive = down) and mean pitch over the last 5 s."""
    if sp >= .5 and pitch <= -20: return "desc"
    if steep_up and sp <= -.5 and pitch >= 20: return "asc"
    if abs(sp) < .3 and abs(pitch) < 20: return "level"
    return None


def duplicate_calls(rows, tol=1.0):
    """Wearer calls annotated on two tags of the same date: same click count, first four gaps within 1 ms,
    and a clock offset between the two tags shared by at least one other such pair (within 1 s). Returns ids of both copies."""
    by = {}
    for c in rows:
        if c["Whale"] == "1": by.setdefault(c["REC"][2:5], []).append(c)
    pairs = {}
    for cs in by.values():
        for a in cs:
            for b in cs:
                if a["REC"][:6] >= b["REC"][:6] or a["nClicks"] != b["nClicks"]: continue
                if all(abs(float(a["ICI%d" % k]) - float(b["ICI%d" % k])) < .001 for k in range(1, 5)):
                    pairs.setdefault((a["REC"][:6], b["REC"][:6]), []).append((float(a["TsTo"]) - float(b["TsTo"]), a, b))
    dup = set()
    for ps in pairs.values():
        for o, a, b in ps:
            if sum(abs(o - o2) < tol for o2, _, _ in ps) >= 2: dup |= {id(a), id(b)}
    return dup


def wearer_calls(rows, tags_dir):
    import numpy as np
    dup = duplicate_calls(rows)
    out = []
    for name in TAGS:
        tag = "sw" + name[5:]
        depth, pitch = depth_series(Path(tags_dir) / (name + "prh10.mat"))
        for c in rows:
            if c["Whale"] != "1" or c["REC"][:6] != tag or int(c["nClicks"]) < 5: continue
            if id(c) in dup: continue  # one tag wearer per call: copies on two tags are dropped on both
            t = float(c["TsTo"]); i = round(t * 10)
            if i - 60 < 4 or i >= len(depth): continue
            sp = float((depth[i - 10] - depth[i - 60]) / 5); p = float(np.nanmean(pitch[i - 50:i]))
            out.append({"rec": c["REC"], "t": t, "tag": tag, "name": name, "sp": sp, "pitch": p})
    return out


def companion_rows(rows, wear, states=("desc", "level"), drop_near=None):
    """Each other-whale call (>= 5 clicks, same file, within 60 s) once, under its nearest wearer call."""
    by_file = {}
    for c in rows: by_file.setdefault(c["REC"], []).append(c)
    wear_t = {}  # S1 uses every tag-wearer call, of any length
    for c in rows:
        if c["Whale"] == "1": wear_t.setdefault(c["REC"], []).append(float(c["TsTo"]))
    best = {}
    for w in wear:
        st = state(w["sp"], w["pitch"], steep_up="asc" in states)
        if st not in states: continue
        for k, o in enumerate(by_file[w["rec"]]):
            if o["Whale"] == "1" or int(o["nClicks"]) < 5: continue
            to = float(o["TsTo"]); dt = abs(to - w["t"])
            if dt > 60: continue
            if drop_near and any(abs(to - x) < drop_near for x in wear_t.get(w["rec"], [])): continue
            key = (w["rec"], k)
            if key not in best or dt < best[key][0]:
                best[key] = (dt, {"tag": w["tag"], "name": w["name"], "st": st, "reg": is_regular(o), "anchor": (w["rec"], w["t"]), "before": to < w["t"]})
    return [v[1] for v in best.values()]


def diff(rows, a="desc", b="level", min_n=3):
    by = {}
    for r in rows: by.setdefault(r["tag"], {}).setdefault(r["st"], []).append(r["reg"])
    d = [sum(v[a]) / len(v[a]) - sum(v[b]) / len(v[b]) for v in by.values() if len(v.get(a, [])) >= min_n and len(v.get(b, [])) >= min_n]
    return (sum(d) / len(d) if d else float("nan")), len(d)


def shuffle_state(rows, rnd):
    by = {}
    for r in rows: by.setdefault(r["tag"], []).append(r)
    out = []
    for rr in by.values():
        s = [r["st"] for r in rr]; rnd.shuffle(s)
        out += [dict(r, st=x) for r, x in zip(rr, s)]
    return out


def perm(rows, P, rnd, a="desc", b="level"):
    obs, n = diff(rows, a, b)
    null = [diff(shuffle_state(rows, rnd), a, b)[0] for _ in range(P)]
    p = (1 + sum(abs(x) >= abs(obs) for x in null if x == x)) / (1 + P)
    return obs, n, p


def share(rows, st):
    s = [r for r in rows if r["st"] == st]
    return len(s), sum(r["reg"] for r in s)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dialogues", type=Path, required=True); ap.add_argument("--tags", type=Path, required=True)
    ap.add_argument("--permutations", type=int, default=9999)
    a = ap.parse_args(); rnd = random.Random(7); P = a.permutations
    with a.dialogues.open(encoding="utf-8-sig", newline="") as s:
        rows = list(csv.DictReader(s))
    wear = wearer_calls(rows, a.tags)
    print("DUP wearer calls annotated on two tags (both copies dropped): %d" % len(duplicate_calls(rows)))

    o = companion_rows(rows, wear)
    for st in ("desc", "level"):
        n, r = share(o, st); print("H8  companions near wearer %-5s %4d calls, %4d regular (%.2f)" % (st, n, r, r / max(1, n)))
    obs, n, p = perm(o, P, rnd)
    print("H8  within-tag regular share, descent minus level: %+.3f over %d tags, p = %.4f  (plan: >= 0.2 and p < 0.05)" % (obs, n, p))

    s1 = companion_rows(rows, wear, drop_near=3)
    obs1, n1, p1 = perm(s1, P, rnd)
    print("S1  without companion calls within 3 s of any wearer call: %+.3f over %d tags, p = %.4f" % (obs1, n1, p1))

    s2 = companion_rows(rows, wear, states=("asc", "level"))
    n, r = share(s2, "asc"); obs2, n2 = diff(s2, "asc", "level")
    print("S2  wearer in steep ascent: %d of %d companion calls regular; ascent minus level %+.3f over %d tags" % (r, n, obs2, n2))

    by = {}
    for x in o: by.setdefault(x["tag"], {}).setdefault(x["st"], []).append(1)
    tags = sorted(t for t, v in by.items() if len(v.get("desc", [])) >= 3 and len(v.get("level", [])) >= 3)
    loo = [diff([x for x in o if x["tag"] != t])[0] for t in tags]
    print("S3  leave one tag out: %d of %d runs keep the difference >= 0.2 (min %+.3f)" % (sum(d >= .2 for d in loo), len(loo), min(loo)))

    # D1 (post hoc, not in the plan): the F04 holdout began on 1 April 2015 (day 091).
    early = lambda x: x["name"][2:4] == "14" or (x["name"][2:4] == "15" and int(x["name"][5:8]) < 91)
    for lab, sub in (("before 1 Apr 2015", [x for x in o if early(x)]), ("1 Apr 2015 onward", [x for x in o if not early(x)])):
        d, k, p = perm(sub, P, rnd)
        print("D1  %-18s %+.3f over %d tags, p = %.4f" % (lab, d, k, p))

    # R1 (review of PR 539): companion calls share wearer anchors, so report anchors and two cluster-level checks.
    for st in ("desc", "level"):
        print("R1  %-5s %4d companion calls on %3d distinct wearer calls" % (st, sum(x["st"] == st for x in o), len({x["anchor"] for x in o if x["st"] == st})))
    by = {}
    for x in o: by.setdefault(x["tag"], {}).setdefault(x["st"], {}).setdefault(x["anchor"], []).append(x["reg"])
    dd = [sum(sum(v) / len(v) for v in s_["desc"].values()) / len(s_["desc"]) - sum(sum(v) / len(v) for v in s_["level"].values()) / len(s_["level"]) for t, s_ in by.items() if t in tags]
    print("R1  each wearer call weighted equally: %+.3f over %d tags" % (sum(dd) / len(dd), len(dd)))
    tagd = [diff([x for x in o if x["tag"] == t])[0] for t in tags]
    flips = [sum(d * (1 if (m >> i) & 1 else -1) for i, d in enumerate(tagd)) / len(tagd) for m in range(2 ** len(tagd))]
    print("R1  exact sign flip of the %d tag contrasts: %d of %d, p = %.4f" % (len(tagd), sum(abs(f) >= abs(sum(tagd) / len(tagd)) - 1e-12 for f in flips), len(flips), sum(abs(f) >= abs(sum(tagd) / len(tagd)) - 1e-12 for f in flips) / len(flips)))

    print("R2  per tag: " + ", ".join("%s %+.2f" % (t, d) for t, d in zip(tags, tagd)))
    days = {}
    for t, d in zip(tags, tagd): days.setdefault(next(x["name"] for x in o if x["tag"] == t)[2:8], []).append(d)
    dayd = [sum(v) / len(v) for v in days.values()]; m0 = abs(sum(dayd) / len(dayd))
    fl = [abs(sum(d * (1 if (m >> i) & 1 else -1) for i, d in enumerate(dayd)) / len(dayd)) >= m0 - 1e-12 for m in range(2 ** len(dayd))]
    print("R2  tags averaged within date: %d of %d dates positive; exact sign flip %d of %d, p = %.4f" % (sum(d > 0 for d in dayd), len(dayd), sum(fl), len(fl), sum(fl) / len(fl)))
    print("R2  companion codas that start before their assigned wearer call: %d of %d" % (sum(x["before"] for x in o), len(o)))

    pr = paired(rows, a.tags, wear)
    print("D2  companion calls that match another tag wearer's own calls on the same date: %d" % len(pr))
    for w_st in ("desc", "level"):
        for o_st in ("desc", "level", None):
            s_ = [x for x in pr if x["wear"] == w_st and x["own"] == o_st]
            if s_: print("D2  wearer %-5s companion's own state %-5s %3d calls, %3d regular (%.2f)" % (w_st, o_st or "other", len(s_), sum(x["reg"] for x in s_), sum(x["reg"] for x in s_) / len(s_)))


def paired(rows, tags_dir, wear):
    """D2 (post hoc): companion calls that are the other tag wearer's own annotated calls, scored by its own state."""
    import numpy as np
    series = {}
    for name in TAGS:
        series["sw" + name[5:]] = depth_series(Path(tags_dir) / (name + "prh10.mat"))
    wt = {}
    for c in rows:
        if c["Whale"] == "1": wt.setdefault(c["REC"][:6], []).append(float(c["TsTo"]))
    by_file = {}
    for c in rows: by_file.setdefault(c["REC"], []).append(c)
    out = []
    seen = set()
    for w in wear:
        st_w = state(w["sp"], w["pitch"])
        if st_w not in ("desc", "level"): continue
        for k, o in enumerate(by_file[w["rec"]]):
            if o["Whale"] == "1" or int(o["nClicks"]) < 5 or (w["rec"], k) in seen: continue
            to = float(o["TsTo"])
            if abs(to - w["t"]) > 60: continue
            for tag, (depth, pitch) in series.items():
                if tag == w["tag"] or tag[2:5] != w["tag"][2:5] or not any(abs(to - x) < .2 for x in wt.get(tag, [])): continue
                i = round(to * 10)
                if i - 60 < 4 or i >= len(depth): continue
                sp = float((depth[i - 10] - depth[i - 60]) / 5); p = float(np.nanmean(pitch[i - 50:i]))
                seen.add((w["rec"], k))
                out.append({"tag": w["tag"], "wear": st_w, "own": state(sp, p), "reg": is_regular(o)})
                break
    return out


if __name__ == "__main__":
    main()
