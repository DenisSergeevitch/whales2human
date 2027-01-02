"""Tried to break "company does not change the clicks of a whale". After the score, no vote.   python3 company_after.py"""
import numpy as np

import company as C
import who as W

ALL = ("2022",) + C.TEST


def gather(names, same=W.SAME, hours=C.HOURS):
    """every pair of recordings of one whale: change, and what both recordings were. For company the partner too"""
    out = {k: [] for k in ("pace", "level", "whale", "week", "kind", "sure", "count", "gap", "louder", "dt", "turn")}
    for name in names:
        d = C.load(name)
        i, j, dt, one, kind = W.relate(d)
        m = ~one & (dt > hours[0]) & (dt < hours[1]) & (abs(d["best"][i, 0] - d["best"][j, 0]) < same) & (d["with"][i] >= 0) & (d["with"][j] >= 0)
        i, j, dt = i[m], j[m], dt[m]
        flip = (d["with"][j] == 1) & (d["with"][i] == 0)
        a, b = np.where(flip, j, i), np.where(flip, i, j)                    # a in company if only one is
        of = {}
        for n, r in enumerate(d["rec"]):
            of.setdefault(r, []).append(n)
        sure, count, gap, louder = [], [], [], []
        for x in a:
            o = [n for n in of[d["rec"][x]] if n != x]
            q = [abs((d["bearing"][n] - d["bearing"][x] + 180) % 360 - 180) for n in o]
            o, q = [n for n, y in zip(o, q) if y >= C.APART], [y for y in q if y >= C.APART]
            sure.append(any(abs(d["best"][n, 0] - d["best"][x, 0]) > W.OTHER for n in o))
            count.append(len(o))
            gap.append(min(q) if q else np.nan)
            louder.append(max((d["level"][n] for n in o), default=np.nan) > d["level"][x])
        for k, v in (("pace", d["pace"][a] - d["pace"][b]), ("level", d["level"][a] - d["level"][b]), ("whale", np.array([f"{name} {x}" for x in a])), ("week", d["week"][a]),
                     ("kind", d["with"][a] + d["with"][b]), ("sure", sure), ("count", count), ("gap", gap), ("louder", louder), ("dt", dt),
                     ("turn", abs((d["bearing"][a] - d["bearing"][b] + 180) % 360 - 180))):
            out[k].append(np.array(v))
    out = {k: np.concatenate(v) for k, v in out.items()}
    return dict(out, sure=out["sure"].astype(bool), louder=out["louder"].astype(bool))


def line(label, p, m, how="whale"):
    if m.sum() < 10:
        return print(f"  {label:52s} {m.sum()} pairs")
    n = np.unique(p["whale"][m], return_inverse=True)[1]
    w = 1 / np.bincount(n)[n] if how != "pair" else np.ones(m.sum())
    if how == "week":
        g = np.unique(p["week"][m], return_inverse=True)[1]
        w = w / np.bincount(g, w)[g]
    a, b = (C.change(p[k][m], w, p["week"][m]) for k in ("pace", "level"))
    print(f"  {label:52s} pace {100 * a[0]:+5.1f}% ({100 * a[1][0]:+.1f} to {100 * a[1][1]:+.1f}), loudness {b[0]:+.1f} dB ({b[1][0]:+.1f} to {b[1][1]:+.1f}), {len(set(n))} whales, {len(set(p['week'][m]))} weeks")


if __name__ == "__main__":
    p = gather(C.TEST)
    k = p["kind"] == 1
    line("as planned", p, k)
    for how in ("pair", "week"):
        line(f"every {how} alike", p, k, how)
    line("the companion is surely another whale by its pulses", p, k & p["sure"])
    line("one companion", p, k & (p["count"] == 1))
    line("two or more", p, k & (p["count"] > 1))
    line("the nearest within 45 degrees", p, k & (p["gap"] < 45))
    line("a companion is louder than the whale", p, k & p["louder"])
    line("no companion is louder", p, k & ~p["louder"])
    line("the whale within 30 degrees of where it was", p, k & (p["turn"] < 30))
    line("recordings within one hour", p, k & (p["dt"] < 1))
    line("with 2022", (q := gather(ALL)), q["kind"] == 1)
    line("spacings less than 0.05 ms apart", (q := gather(C.TEST, .05)), q["kind"] == 1)
    line("up to 24 hours", (q := gather(C.TEST, hours=(.2, 24))), q["kind"] == 1)
    e = []
    u = np.unique(p["week"][k])
    for x in u:
        m = k & (p["week"] != x)
        n = np.unique(p["whale"][m], return_inverse=True)[1]
        w = 1 / np.bincount(n)[n]
        e.append([(w @ p[c][m]) / w.sum() for c in ("pace", "level")])
    e = np.array(e)
    print(f"  without any one week: pace {100 * e[:, 0].min():+.1f} to {100 * e[:, 0].max():+.1f}%, loudness {e[:, 1].min():+.1f} to {e[:, 1].max():+.1f} dB")

    print("DO SOME WHALES GO UP AND OTHERS DOWN? Spread of the change, middle size of the deviation from the middle")
    g = np.unique(p["week"], return_inverse=True)[1]
    by = [np.flatnonzero(g == n) for n in range(g.max() + 1)]
    mad = lambda v: np.median(abs(v - np.median(v)))
    for c, unit in (("pace", 100), ("level", 1)):
        rng, boot = np.random.default_rng(0), []
        see = {lab: p["kind"] == n for lab, n in (("alone both times", 0), ("alone and in company", 1), ("in company both times", 2))}
        for _ in range(2000):
            r = np.concatenate([by[n] for n in rng.integers(len(by), size=len(by))])
            boot.append([mad(p[c][r][m[r]]) for m in see.values()])
        boot = np.array(boot)
        for n, (lab, m) in enumerate(see.items()):
            q = np.percentile(boot[:, n], [2.5, 97.5])
            print(f"  {c:5s} {lab:24s} {unit * mad(p[c][m]):.1f} ({unit * q[0]:.1f} to {unit * q[1]:.1f}), {m.sum()} pairs")
        q = np.percentile(boot[:, 1] / boot[:, 0], [2.5, 97.5])
        m0, m1 = (mad(p[c][see[x]]) for x in ("alone both times", "alone and in company"))
        print(f"  {c:5s} alone and in company over alone both times {m1 / m0:.2f} ({q[0]:.2f} to {q[1]:.2f})")
