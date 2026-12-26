"""POST HOC, 26 December 2026, after the result and after a review. Not planned.

The plan puts the prediction time at a0, the start of A's coda, and says the cue
and the rival features are known by then. This script counts how often they are
not, splits the raw table by the place of the cue, and refits both models with
the unsettled cases removed or with B's own silence added to the rival.

It changes nothing in score.py. It rebuilds the events with extra flags, stops if
any event, feature, cue or outcome differs from score.py, and then uses the same
penalty and the same clip bootstrap.

A cue of 1 is SETTLED at a0 if a click of the overlapped coda later than the
entry had already come by a0. A cue of 0 is never contradicted by a later click,
but when the cue event shares A's coda it cannot be confirmed at a0 either.

usage: python3 -I timing_split.py --data DIR --result result.json --out FILE
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402

BASE = list(score.FEATS)
CLOCK = BASE + ["silence", "silence_neg"]
KNOWN = BASE + ["quiet", "logquiet"]


def entry(gap):
    return "overlap" if gap < 0 else ("near" if gap <= 1.5 else "late")


def events(codas, window=3.0, shared=0.001):
    """Scored events of one unit, as score.events_for_unit, with timing flags."""
    c = sorted(codas, key=lambda q: (q["s"], q["e"]))
    s = np.array([q["s"] for q in c])
    e = np.array([q["e"] for q in c])
    v = [q["voice"] for q in c]
    reach = np.maximum.accumulate(e)
    ex = np.concatenate([[0], np.cumsum(s[1:] > reach[:-1] + 10.0)])
    kept = []
    for k in range(1, len(c)):
        if ex[k] != ex[k - 1] or v[k] == v[k - 1]:
            continue
        if not (s[k - 1] < s[k] and s[k] - e[k - 1] <= window):
            continue
        d = np.abs(c[k - 1]["clicks"][:, None] - c[k]["clicks"][None, :])
        if d.min() < shared:
            continue
        kept.append((k, int(s[k] < e[k - 1])))
    gap = {k: float(s[k] - e[k - 1]) for k, _ in kept}

    def late(k, y, a0):
        """An overlap at entry k that no click up to a0 has shown yet."""
        after = c[k - 1]["clicks"][c[k - 1]["clicks"] > s[k]]
        return bool(y == 1 and after[0] > a0)

    out = []
    for i, (k, y) in enumerate(kept):
        if i == 0 or ex[kept[i - 1][0]] != ex[k]:
            continue
        kc, x = kept[i - 1]
        a0 = s[k - 1]
        B = [j for j in range(k - 1) if ex[j] == ex[k] and v[j] == v[k] and s[j] < a0]
        A = [j for j in range(k - 1) if ex[j] == ex[k] and v[j] == v[k - 1] and s[j] < a0]
        if len(B) < 2 or not A:
            continue
        b, a = B[-1], A[-1]
        m = float(np.clip(2 * s[b] - s[B[-2]] - a0 - (e[a] - s[a]), -5.0, 5.0))
        before = [(kk, yy) for kk, yy in kept if s[kk] < s[kc]]
        heard = max(t for j in B for t in c[j]["clicks"] if t <= a0)
        silence = float(a0 - e[b])
        out.append(dict(
            y=y, x=x, m=m, m_neg=float(m < 0),
            logDA=float(np.log(max(e[a] - s[a], 0.01))),
            logDB=float(np.log(max(e[b] - s[b], 0.01))),
            logn30=float(np.log1p(np.sum((s >= a0 - 30.0) & (s < a0)))),
            runrate=(sum(yy for _, yy in before) + 0.5) / (len(before) + 1.0),
            logrunn=float(np.log1p(len(before))), b_voice=v[k],
            # uses clicks after a0 when negative (B still in its coda)
            silence=float(np.clip(silence, -3.0, 10.0)), silence_neg=float(silence < 0),
            # uses only clicks up to a0
            quiet=float(min(a0 - heard, 10.0)),
            logquiet=float(np.log(max(a0 - heard, 0.01))),
            entry=entry(gap[k]), cue_entry=entry(gap[kc]),
            shares=kc == k - 1, b_spoke_before_a=v[k - 2] == v[k], cue_late=late(kc, x, a0),
            dA_late=bool(e[a] > a0), dB_late=bool(e[b] > a0),
            rate_late=any(late(kk, yy, a0) for kk, yy in before),
            # silence at a0 of the coda whose end decides the cue, past clicks only
            cue_quiet=float(a0 - max(t for t in c[kc - 1]["clicks"] if t <= a0)),
            # T-569's guard: silence at a0 of both whales
            both_quiet=float(a0 - max(t for q in c[:k - 1] if q["voice"] in (v[k - 1], v[k])
                                      for t in q["clicks"] if t < a0)),
            pair=(c[k - 1], c[k]),
            used=[c[j] for j in (k - 1, k, kc - 1, kc, a, b, B[-2])]))
    return out


def build(units, group_of, **kw):
    rows = []
    for u in sorted(units):
        for r in events(units[u], **kw):
            r["unit"], r["group"] = u, group_of(u)
            rows.append(r)
    return rows


def same_as_score(rows, units, group_of, window):
    ref, _ = score.build(units, group_of, window, True)
    assert len(ref) == len(rows)
    for p, q in zip(ref, rows):
        for f in ["x", "y", "unit", "group", "b_voice"]:
            assert p[f] == q[f], f
        for f in BASE:
            assert abs(p[f] - q[f]) < 1e-9, f


class Model:
    def __init__(self, rows, feats):
        self.feats = feats
        F = self.raw(rows)
        self.mu, self.sd = F.mean(0), F.std(0)
        self.sd[self.sd == 0] = 1.0
        y = np.array([r["y"] for r in rows], float)
        self.wR = score.fit(self.mat(rows, False), y)
        self.wF = score.fit(self.mat(rows, True), y)

    def raw(self, rows):
        return np.array([[r[f] for f in self.feats] for r in rows], float)

    def mat(self, rows, cue):
        Z = (self.raw(rows) - self.mu) / self.sd
        M = np.column_stack([np.ones(len(rows)), Z])
        return np.column_stack([M, [r["x"] for r in rows]]) if cue else M

    def gains(self, rows):
        y = np.array([r["y"] for r in rows], float)
        return (score.ll(self.mat(rows, True), self.wF, y)
                - score.ll(self.mat(rows, False), self.wR, y))


def cluster_ci(values, clusters, seed=score.SEED, n=2000):
    """Percentile interval of a mean, whole clusters resampled."""
    ids = sorted(set(clusters))
    cl = np.array(clusters)
    tot = np.array([values[cl == i].sum() for i in ids])
    cnt = np.array([np.sum(cl == i) for i in ids])
    p = np.random.default_rng(seed).integers(0, len(ids), (n, len(ids)))
    b = tot[p].sum(1) / cnt[p].sum(1)
    return [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def summary(dev, may, later, feats):
    mod = Model(dev, feats)
    d = mod.gains(may)
    g = np.array([r["group"] for r in may])
    return dict(n_dev=len(dev), n_may=len(may), n_later=len(later),
                may_overlaps=sum(r["y"] for r in may),
                cue_weight=float(mod.wF[-1]),
                dev_gain_in_sample=float(mod.gains(dev).mean()),
                may_gain=float(d.mean()),
                may_ci_clips=cluster_ci(d, [r["unit"] for r in may]),
                may_by_date={i: float(d[g == i].mean()) for i in sorted(set(g))},
                later_gain=float(mod.gains(later).mean()))


def cell(rows, x):
    q = [r["y"] for r in rows if r["x"] == x]
    return dict(overlaps=sum(q), n=len(q), share=sum(q) / len(q) if q else None)


def difference(rows, key, n=2000):
    """Overlap share after an overlap minus after none, clusters resampled."""
    if len(set(r["x"] for r in rows)) < 2:
        return None
    ids = sorted(set(r[key] for r in rows))
    t = np.array([[sum(r["y"] for r in rows if r[key] == i and r["x"] == x)
                   for x in (1, 0)]
                  + [sum(1 for r in rows if r[key] == i and r["x"] == x)
                     for x in (1, 0)] for i in ids], float)
    p = np.random.default_rng(score.SEED).integers(0, len(ids), (n, len(ids)))
    b = t[p].sum(1)
    ok = (b[:, 2] > 0) & (b[:, 3] > 0)
    diff = b[ok, 0] / b[ok, 2] - b[ok, 1] / b[ok, 3]
    a = t.sum(0)
    return dict(points=100 * float(a[0] / a[2] - a[1] / a[3]),
                ci=[100 * float(np.percentile(diff, q)) for q in (2.5, 97.5)],
                clusters=len(ids))


def timing(q):
    one = [r for r in q if r["shares"] and r["x"] == 1]
    count = lambda f, sel=q: sum(bool(f(r)) for r in sel)
    return dict(
        n=len(q), shares_A_coda=count(lambda r: r["shares"]),
        cue_uses_click_after_a0=count(lambda r: r["cue_late"]),
        logDB_uses_click_after_a0=count(lambda r: r["dB_late"]),
        logDA_uses_click_after_a0=count(lambda r: r["dA_late"]),
        running_rate_uses_click_after_a0=count(lambda r: r["rate_late"]),
        any_of_these=count(lambda r: not all_known(r)),
        shares_cue_0_quiet_under_600_ms=count(
            lambda r: r["shares"] and r["x"] == 0 and r["cue_quiet"] < 0.6),
        shares_cue_1_quiet_600_ms_or_more=count(
            lambda r: r["shares"] and r["x"] == 1 and r["cue_quiet"] >= 0.6),
        shares_and_B_was_the_voice_before_A=count(
            lambda r: r["shares"] and r["b_spoke_before_a"]),
        shares_and_cue_1=len(one),
        shares_and_cue_1_B_still_in_its_coda_at_a0=count(lambda r: r["dB_late"], one))


def all_known(r):
    return not (r["cue_late"] or r["dA_late"] or r["dB_late"] or r["rate_late"])


def split(q, name):
    key = "unit" if name == "may" else "group"
    parts = dict(all=q, cue_shares_A_coda=[r for r in q if r["shares"]],
                 cue_on_another_coda=[r for r in q if not r["shares"]])
    return {k: dict(after_overlap=cell(v, 1), after_none=cell(v, 0),
                    difference=difference(v, key)) for k, v in parts.items()}


def classes(q):
    names = ("overlap", "near", "late")
    return {k: {c: {o: sum(r["cue_entry"] == c and r["entry"] == o for r in v)
                    for o in names} for c in names}
            for k, v in dict(cue_shares_A_coda=[r for r in q if r["shares"]],
                             cue_on_another_coda=[r for r in q if not r["shares"]]).items()}


def load(data):
    score.verify(data, ["S01/sperm-whale-dialogues.csv"]
                 + ["S04/%s.xls" % c for c in score.S04_CLIPS])
    s01, _ = score.load_s01(os.path.join(data, "S01", "sperm-whale-dialogues.csv"))
    s04, _ = score.load_s04(data)
    return dict(
        dev=({u: c for u, c in s01.items() if u[2:5] in score.DEV_DAYS},
             lambda u: score.DEV_DAYS[u[2:5]]),
        may=(s04, lambda u: score.S04_DATE[u[:5]]),
        later=({u: c for u, c in s01.items() if u[2:5] in score.LATER_DAYS},
               lambda u: score.LATER_DAYS[u[2:5]]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--result", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    sets = load(a.data)
    rows = {}
    for w in (3.0, 1.5):
        for name, (units, grp) in sets.items():
            rows[name, w] = build(units, grp, window=w)
            same_as_score(rows[name, w], units, grp, w)
    res = dict(note="POST HOC, after result.json and a review")
    res["timing"] = {n: timing(rows[n, 3.0]) for n in sets}
    res["split"] = {n: split(rows[n, 3.0], n) for n in sets}
    res["split_window_1_5"] = {n: split(rows[n, 1.5], n) for n in sets}
    res["timing_window_1_5"] = {n: timing(rows[n, 1.5]) for n in sets}
    res["entry_classes"] = {n: classes(rows[n, 3.0]) for n in sets}

    def refit(keep, feats=BASE, w=3.0):
        return summary(*[[r for r in rows[k, w] if keep(r)] for k in ("dev", "may", "later")],
                       feats)

    # the two selections "settled" and "all_known" look at clicks after a0; "past"
    # and "guard" use only clicks up to a0 and could have been applied in time
    settled = lambda r: not r["cue_late"]
    past = lambda r: not r["shares"] or r["cue_quiet"] >= 0.6
    guard = lambda r: r["both_quiet"] > 0.6
    res["refit"] = {
        "as_planned": refit(lambda r: True),
        "rival_plus_B_silence_with_later_clicks": refit(lambda r: True, CLOCK),
        "rival_plus_B_silence_known_at_a0": refit(lambda r: True, KNOWN),
        "cue_settled_at_a0": refit(settled),
        "cue_settled_plus_B_silence_known_at_a0": refit(settled, KNOWN),
        "all_inputs_settled_at_a0": refit(all_known),
        "past_only_cue_on_another_coda_or_600_ms_quiet": refit(past),
        "past_only_both_whales_600_ms_quiet": refit(guard),
        "cue_shares_A_coda": refit(lambda r: r["shares"]),
        "cue_on_another_coda": refit(lambda r: not r["shares"]),
        "cue_on_another_coda_plus_B_silence_known_at_a0":
            refit(lambda r: not r["shares"], KNOWN),
        "window_1_5_as_declared": refit(lambda r: True, w=1.5),
        "window_1_5_cue_shares_A_coda": refit(lambda r: r["shares"], w=1.5),
        "window_1_5_cue_on_another_coda": refit(lambda r: not r["shares"], w=1.5)}
    ref = json.load(open(a.result))["primary"]
    got = res["refit"]["as_planned"]
    assert abs(got["may_gain"] - ref["may"]["gain"]) < 1e-9
    assert abs(got["later_gain"] - ref["later"]["gain"]) < 1e-9
    assert abs(got["cue_weight"] - ref["coef_F"]["X"]) < 1e-9
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    for name, t in res["timing"].items():
        print("%s: cue uses a click after a0 in %d of %d"
              % (name, t["cue_uses_click_after_a0"], t["n"]))
    for k, r in res["refit"].items():
        print("%-48s cue weight %+.3f dev %+.4f May %+.4f"
              % (k, r["cue_weight"], r["dev_gain_in_sample"], r["may_gain"]))


if __name__ == "__main__":
    main()
