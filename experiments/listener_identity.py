"""T-26. Does knowing which whale is listening improve the forecast of its reply delay?

Scores the plan frozen in experiments/listener-identity-plan.md (commit 3917f88).
Pass the two S01 files from Sharma et al. (SOURCES.md, S01). Standard library only.

    python3 -I experiments/listener_identity.py "$D/S01/sperm-whale-dialogues.csv" \
        "$D/S01/DominicaCodas.csv" --details

Times are in seconds. A "turn" is a coda by another voice (Whale >= 2) on a tag that is
followed, next in the same REC segment, by the tag wearer's coda (Whale == 1).
Row locators are CSV line numbers of sperm-whale-dialogues.csv (header = line 1).

--no-reply-yet scores Revision 1 of the plan (requested in review, written after the original
outcome was known): a turn counts only if the wearer's reply starts strictly after the incoming
end, the prediction time; histories, eligibility, priors and pseudo-whale sets are rebuilt from
those positive delays. Without the flag the script prints the original frozen-plan output, which
is now a retrospective comparison of signed delays (244 of its 595 replies had already started).
"""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean, median

HASHES = {
    "dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "codas": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
# Development dates (experiments/README.md#which-recordings-count) and the six F04-spent dates.
DEV = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
SPENT = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw100b": "2015-04-10", "sw115b": "2016-04-24",
    "sw133a": "2016-05-12", "sw133b": "2016-05-12", "sw134a": "2016-05-13",
}
DATES = {**DEV, **SPENT}
FORK = "5151"
K = 5              # prior weight in the forecast
HORIZON = 10.0     # reply must start within this many seconds of the incoming end
MIN_TURNS = 5      # eligible turns for a tag-date to enter scoring
JOIN_TOL = 0.0005  # S01 -> DominicaCodas join, every ICI within 0.5 ms
LINK_TOL = 0.002   # cross-tag links and echo guard, every ICI within 2 ms
ECHO_WINDOW = 1.0
LINK_WINDOW = 3.0
SEED = 26
DRAWS = 10_000
EPS = 1e-12


def checked(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[key]:
        raise SystemExit(f"{path.name} differs from the release in SOURCES.md")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def icis(row, n):
    return [float(row[f"ICI{i}"]) for i in range(1, n)]


def same_shape(a, b, tol):
    return a["n"] == b["n"] and all(abs(x - y) <= tol for x, y in zip(a["ici"], b["ici"]))


def load_codas(dialogue_rows):
    codas = []
    for i, row in enumerate(dialogue_rows):
        tag = row["REC"][:6]
        n = int(row["nClicks"])
        start = float(row["TsTo"])
        codas.append({"line": i + 2, "rec": row["REC"], "tag": tag, "date": DATES[tag],
                      "role": int(row["Whale"]), "n": n, "ici": icis(row, n),
                      "start": start, "end": start + float(row["Duration"])})
    return codas


def name_wearers(codas, dc_rows):
    """Join on date + nClicks + every ICI within 0.5 ms; wearer = IDN of role 1."""
    def iso(d):
        dd, mm, yy = d.replace("/", "-").split("-")
        return f"{yy}-{mm}-{dd}"
    index = defaultdict(list)
    for row in dc_rows:
        if row["Date"][-4:] >= "2014":
            n = int(row["nClicks"])
            index[(iso(row["Date"]), n)].append((row["IDN"], icis(row, n)))
    by_role = defaultdict(Counter)
    for c in codas:
        best = None
        for idn, ici in index.get((c["date"], c["n"]), []):
            err = max((abs(a - b) for a, b in zip(c["ici"], ici)), default=0.0)
            if err < JOIN_TOL and (best is None or err < best[0]):
                best = (err, idn)
        if best:
            by_role[(c["tag"], c["role"] == 1)][best[1]] += 1
    wearer, report = {}, []
    for tag in sorted(DATES):
        own = by_role[(tag, True)]
        named = Counter({k: v for k, v in own.items() if k != "0"})
        others = by_role[(tag, False)]
        wearer[tag] = named.most_common(1)[0][0] if named else f"unnamed-{tag}"
        report.append((tag, dict(own), sum(v for k, v in others.items() if k != "0"),
                       sum(others.values())))
    return wearer, report


def clock_offsets(by_tag):
    """Mode of rounded time differences between same-shape codas (>= 3 clicks) on same-day tags."""
    offsets = {}
    days = defaultdict(list)
    for tag in by_tag:
        days[DATES[tag]].append(tag)
    for tags in days.values():
        for a, b in combinations(sorted(tags), 2):
            diffs = Counter(round(cb["start"] - ca["start"])
                            for ca in by_tag[a] if ca["n"] >= 3
                            for cb in by_tag[b] if same_shape(ca, cb, LINK_TOL))
            if diffs:
                (off, support), = diffs.most_common(1)
                ties = [d for d, v in diffs.items() if v == support]
                offsets[(a, b)] = (off, support, sum(diffs.values()), len(ties))
    return offsets


def links(by_tag, offsets):
    """Same-shape codas (any click count) within 3 s of the pair's clock offset."""
    linked = defaultdict(list)  # id(coda) -> [(other tag, other coda)]
    for (a, b), (off, *_rest) in offsets.items():
        for ca in by_tag[a]:
            for cb in by_tag[b]:
                if abs(cb["start"] - ca["start"] - off) <= LINK_WINDOW and same_shape(ca, cb, LINK_TOL):
                    linked[id(ca)].append((b, cb))
                    linked[id(cb)].append((a, ca))
    return linked


def turns_for(tag, codas, linked, gap=None):
    """Return (eligible turns, step counts, excluded records) for one tag.

    gap=None is the frozen plan. With a number (Revision 1), a reply must also start strictly
    after the incoming end and at least `gap` s after it; earlier replies are 'already replied'.
    """
    segs = defaultdict(list)
    for c in codas:
        segs[c["rec"]].append(c)
    own = [c for c in codas if c["role"] == 1]
    steps = Counter(codas=len(codas), wearer_codas=len(own),
                    incoming=sum(c["role"] >= 2 for c in codas), segments=len(segs))
    eligible, excluded = [], []
    for rec, seq in segs.items():
        seq.sort(key=lambda c: (c["start"], c["line"]))  # file order breaks ties
        for inc, nxt in zip(seq, seq[1:]):
            if inc["role"] < 2 or nxt["role"] != 1:
                continue
            steps["next_is_wearer"] += 1
            delay = nxt["start"] - inc["end"]
            record = (tag, inc["line"], nxt["line"], round(delay, 4))
            if nxt["start"] <= inc["start"]:
                steps["drop_not_after_start"] += 1
                excluded.append(("not after incoming start",) + record)
                continue
            if gap is not None and not (delay > 0 and delay >= gap):
                steps["drop_already_replied"] += 1
                excluded.append(("already replied at the incoming end",) + record)
                continue
            if any(o is not inc and o["start"] <= inc["start"] and inc["start"] - o["start"] <= ECHO_WINDOW
                   and same_shape(o, inc, LINK_TOL) for o in own):
                steps["drop_echo"] += 1
                excluded.append(("echo guard",) + record)
                continue
            other_wearers = {t for t, o in linked.get(id(inc), []) if o["role"] == 1}
            if len(other_wearers) >= 2:
                steps["drop_incoming_disputed"] += 1
                excluded.append(("incoming credited to two other wearers",) + record)
                continue
            if any(o["role"] == 1 for _t, o in linked.get(id(nxt), [])):
                steps["drop_reply_disputed"] += 1
                excluded.append(("reply credited to role 1 on another tag",) + record)
                continue
            if delay > HORIZON:
                steps["abstain_horizon"] += 1
                excluded.append(("beyond 10 s horizon",) + record)
                continue
            steps["eligible"] += 1
            eligible.append({"line_in": inc["line"], "line_reply": nxt["line"], "rec": rec,
                             "time": nxt["start"], "delay": delay, "decision": inc["end"]})
    eligible.sort(key=lambda t: (t["time"], t["line_reply"]))
    return eligible, steps, excluded


_RUNNING = {}


def mae(delays, prior, k=K):
    """Mean absolute error of (m * median of earlier delays today + K * prior) / (m + K)."""
    key = tuple(delays)
    if key not in _RUNNING:  # running medians do not depend on the prior; cache them
        _RUNNING[key] = [(m, median(delays[:m]) if m else 0.0, d) for m, d in enumerate(delays)]
    return mean(abs(d - (m * md + k * prior) / (m + k)) for m, md, d in _RUNNING[key])


def set_history(turns):
    """Revision 1: freeze each forecast's same-day history at its decision time (incoming end).

    History = earlier eligible turns whose reply started strictly before the decision time.
    Fills the running-median cache that mae() reads. Returns how many turns get a shorter
    history than 'all earlier turns in reply order' (0 means the two definitions agree).
    """
    _RUNNING.clear()
    shorter = 0
    for t, rows in turns.items():
        delays = [x["delay"] for x in rows]
        key = tuple(delays)
        assert key not in _RUNNING or not delays, f"duplicate delay sequence for {t}"
        out = []
        for i, x in enumerate(rows):
            m = sum(1 for y in rows[:i] if y["time"] < x["decision"])
            shorter += m != i
            out.append((m, median(delays[:m]) if m else 0.0, x["delay"]))
        _RUNNING[key] = out
    return shorter


def gain(target, members, pool, med, delays, k=K):
    """Gain for one target tag-date: MAE(pooled prior) - MAE(self prior).

    members: the target's 'whale' (real or pseudo); pool: all candidate tag-dates.
    """
    self_prior = mean(med[t] for t in members if t != target and DATES[t] != DATES[target])
    pooled = median(med[t] for t in pool if t not in members and DATES[t] != DATES[target])
    m_pool, m_self = mae(delays[target], pooled, k), mae(delays[target], self_prior, k)
    return m_pool - m_self, m_pool, m_self, self_prior, pooled


def triple_T(members, pool, med, delays, k=K):
    return mean(gain(t, members, pool, med, delays, k)[0] for t in members)


def followups(fork, dev_pool, med, delays, turns, wearer, T_fork, Ts_fork):
    """Exploratory checks written AFTER the primary verdict was seen. They cannot change it."""
    print("\n" + "=" * 100)
    print("FOLLOW-UP (exploratory, written after the primary verdict was seen; cannot change it)")
    sets = [s for s in combinations(dev_pool, 3) if len({DATES[t] for t in s}) == 3]

    def score(pool, k=K):
        T = triple_T(tuple(fork), pool, med, delays, k)
        sets_ = [s for s in combinations(pool, 3) if len({DATES[t] for t in s}) == 3]
        Ts = [triple_T(s, pool, med, delays, k) for s in sets_]
        return T, sum(x >= T - EPS for x in Ts), len(Ts)

    print("\n-- F1. Leave one non-Fork tag-date out of the pool (influence on T and p)")
    for t in dev_pool:
        if t in fork:
            continue
        T, h, n = score([x for x in dev_pool if x != t])
        print(f"   without {t} ({wearer[t]}, median {med[t]:+.3f}): T {T:+.4f}  p {h}/{n} = {h / n:.3f}")

    print("\n-- F2. Prior weight k (planned k = 5)")
    for k in (1, 2, 10, 20, 1e9):
        T, h, n = score(dev_pool, k)
        print(f"   k = {k:g}: T {T:+.4f}  p {h}/{n} = {h / n:.3f}")

    print("\n-- F3. Prior only (no same-day updating): per-tag-date MAE of a constant forecast")
    for t in fork:
        g = gain(t, fork, dev_pool, med, delays, 1e9)
        print(f"   {t}: self prior {g[3]:+.3f} MAE {g[2]:.3f} | pooled prior {g[4]:+.3f} MAE {g[1]:.3f} "
              f"| own-day median {med[t]:+.3f} MAE {mae(delays[t], med[t], 1e9):.3f} (in-sample, optimistic)")

    print("\n-- F4. Strongest rival, same encounter: the same-day partner tag's median as the prior")
    print("   (uses the partner's whole day, including later turns: descriptive, not a fair forecast)")
    for t in dev_pool:
        partners = [x for x in dev_pool if x != t and DATES[x] == DATES[t]]
        for x in partners:
            own = [y for y in dev_pool if wearer[y] == wearer[t] and y != t]
            self_txt = ""
            if own:
                sp = mean(med[y] for y in own)
                self_txt = f" | self prior {sp:+.3f} MAE {mae(delays[t], sp):.3f}"
            print(f"   {t} ({wearer[t]}) with partner {x} ({wearer[x]}) prior {med[x]:+.3f}: "
                  f"MAE {mae(delays[t], med[x]):.3f}{self_txt}")

    print("\n-- F5. Shape of the delays: share of replies starting within 0.5 s of the incoming end or overlapping it")
    for t in sorted(dev_pool, key=lambda t: (DATES[t], t)):
        d = delays[t]
        fast = sum(x <= 0.5 for x in d)
        q = sorted(d)
        print(f"   {t} {DATES[t]} {wearer[t]:>5} n={len(d):>3}  fast {fast:>3}/{len(d):<3} ({fast / len(d):.0%})  "
              f"quartiles {q[len(q) // 4]:+.2f} {median(d):+.2f} {q[(3 * len(q)) // 4]:+.2f}")

    print("\n-- F6. Fork's delays by REC segment (segments with >= 3 eligible turns)")
    for t in fork:
        segs = defaultdict(list)
        for x in turns[t]:
            segs[x["rec"]].append(x["delay"])
        parts = [f"{r.split('_')[-1]}:{len(v)}/{median(v):+.2f}" for r, v in segs.items() if len(v) >= 3]
        small = sum(len(v) for v in segs.values() if len(v) < 3)
        print(f"   {t}: {len(segs)} segments; start-s:n/median " + ", ".join(parts)
              + f"; {small} turns in smaller segments")


def revised(by_tag, linked, wearer, details):
    """Revision 1 of the plan: condition on no reply yet at the incoming end."""
    print("\n" + "=" * 100)
    print("REVISION 1: NO REPLY YET (requested in review, written after the original outcome was known;")
    print("plan revision committed before this score). Replies must start strictly after the incoming end.")

    def build(gap):
        turns, steps, excluded = {}, {}, []
        for tag in sorted(by_tag):
            turns[tag], steps[tag], ex = turns_for(tag, by_tag[tag], linked, gap)
            excluded += ex
        return turns, steps, excluded

    orig, _, _ = build(None)
    turns, steps, excluded = build(0.0)
    cols = ["next_is_wearer", "drop_not_after_start", "drop_already_replied", "drop_echo",
            "drop_incoming_disputed", "drop_reply_disputed", "abstain_horizon", "eligible"]
    print("\n== Counts per tag-date, original (signed delays) beside revised (positive delays)")
    print("   tag    date        wearer         orig_n orig_median | " + " ".join(f"{c[:9]:>9}" for c in cols)
          + "  rev_median")
    for tag in sorted(by_tag, key=lambda t: (t not in DEV, DATES[t], t)):
        o = [x["delay"] for x in orig[tag]]
        r = [x["delay"] for x in turns[tag]]
        print(f"   {tag} {DATES[tag]} {wearer[tag]:>14} {len(o):>6} {median(o) if o else float('nan'):>+11.3f} | "
              + " ".join(f"{steps[tag][c]:>9}" for c in cols)
              + f"  {median(r) if r else float('nan'):>+10.3f}" + ("" if tag in DEV else "  (F04-spent date)"))
    tot = Counter()
    for tag in DEV:
        tot.update(steps[tag])
    print("   development total: " + ", ".join(f"{c} {tot[c]}" for c in cols)
          + f"; original eligible {sum(len(orig[t]) for t in DEV)}")
    print("   per development date (original -> revised turns):")
    for d in sorted(set(DEV.values())):
        tags = [t for t in DEV if DEV[t] == d]
        print(f"     {d}: {sum(len(orig[t]) for t in tags):>3} -> {sum(len(turns[t]) for t in tags):>3}  "
              + ", ".join(f"{t} {len(orig[t])}->{len(turns[t])}" for t in sorted(tags)))

    shorter = set_history(turns)
    print(f"\n== History frozen at the incoming end: {shorter} turns would see a shorter history than "
          f"'all earlier turns' (0 = the two definitions agree)")
    delays = {t: [x["delay"] for x in turns[t]] for t in turns}
    med = {t: median(d) for t, d in delays.items() if d}
    dev_pool = sorted(t for t in DEV if len(delays.get(t, [])) >= MIN_TURNS)
    print(f"\n== Revised eligible development tag-dates (>= {MIN_TURNS} positive-delay turns): {len(dev_pool)}")
    for t in dev_pool:
        print(f"   {t} {DATES[t]} {wearer[t]:>14} turns {len(delays[t]):>3}  median delay {med[t]:.3f} s")
    print(f"   {len({wearer[t] for t in dev_pool})} whales, {len({DATES[t] for t in dev_pool})} dates, "
          f"{sum(len(delays[t]) for t in dev_pool)} turns")

    fork = [t for t in sorted(DEV) if wearer[t] == FORK]

    def score(pool, k=K, oracle=False):
        sets = [s for s in combinations(pool, 3) if len({DATES[t] for t in s}) == 3]
        rows = []
        for t in fork:
            g = gain(t, fork, pool, med, delays, k)
            if oracle:  # self prior = the day's own revised median (perfect self-knowledge)
                m_self = mae(delays[t], med[t], k)
                g = (g[1] - m_self, g[1], m_self, med[t], g[4])
            rows.append((t,) + g)
        T = mean(r[1] for r in rows)
        Ts = [triple_T(s, pool, med, delays, k) for s in sets]
        hits = sum(x >= T - EPS for x in Ts)
        return rows, T, hits, len(sets), Ts

    print(f"\n== REVISED PRIMARY: Fork ({FORK}) tag-dates {fork}")
    short = [t for t in fork if len(delays.get(t, [])) < MIN_TURNS]
    n_sets = len([s for s in combinations(dev_pool, 3) if len({DATES[t] for t in s}) == 3])
    if short or len(fork) != 3 or n_sets < 40:
        print(f"   INCONCLUSIVE by precondition: short Fork tag-dates {short}, sets {n_sets}")
        return
    rows, T, hits, n, Ts = score(dev_pool)
    for t, g, mp, ms, sp, pp in rows:
        print(f"   {t} {DATES[t]} n={len(delays[t]):>3}  self prior {sp:.3f}  pooled prior {pp:.3f}  "
              f"MAE pooled {mp:.3f}  MAE self {ms:.3f}  gain {g:+.3f}")
    mean_pool_mae = mean(r[2] for r in rows)
    p = hits / n
    print(f"   T = {T:+.4f} s; 5% of mean pooled MAE = {0.05 * mean_pool_mae:.4f} s (mean pooled MAE {mean_pool_mae:.4f})")
    print(f"   pseudo-whale sets: {n}; sets with T >= T_Fork: {hits}; exact p = {hits}/{n} = {p:.4f}; "
          f"Fork rank {1 + sum(x > T + EPS for x in Ts)} (1 = largest)")
    print(f"   null T: min {min(Ts):+.4f}, median {median(Ts):+.4f}, max {max(Ts):+.4f}")
    all_pos = all(r[1] > 0 for r in rows)
    if all_pos and p <= 0.05 and T >= 0.05 * mean_pool_mae:
        verdict = "IDENTITY HELPS (candidate)"
    elif T <= 0 or p > 0.20:
        verdict = "IDENTITY ADDS NOTHING (fail)"
    else:
        verdict = "INCONCLUSIVE"
    print(f"   gains all > 0: {all_pos};  T > 0: {T > 0};  p <= 0.05: {p <= 0.05};  p > 0.20: {p > 0.20}")
    print(f"   REVISED PRIMARY VERDICT: {verdict}")

    print("\n== Power check (fixed in Revision 1): oracle self prior = each Fork day's own revised median")
    o_rows, oT, o_hits, o_n, _ = score(dev_pool, oracle=True)
    print(f"   k = 5: oracle gains {', '.join(f'{r[1]:+.3f}' for r in o_rows)}; oracle T {oT:+.4f}; "
          f"null sets >= oracle T: {sum(x >= oT - EPS for x in Ts)}/{n}")
    _r, Tinf, h_inf, n_inf, Ts_inf = score(dev_pool, 1e9)
    o_rows_inf, oT_inf, _h, _n, _ = score(dev_pool, 1e9, oracle=True)
    print(f"   prior only: Fork T {Tinf:+.4f} (p {h_inf}/{n_inf}); oracle T {oT_inf:+.4f}, "
          f"null sets >= oracle T: {sum(x >= oT_inf - EPS for x in Ts_inf)}/{n_inf}")
    reachable = sum(x >= oT - EPS for x in Ts) / n <= 0.20
    if T <= 0:
        reading = "T <= 0: Fork's other-day prior pointed the wrong way again; the page stays in theories/failed/"
    elif verdict == "IDENTITY ADDS NOTHING (fail)" and p > 0.20 and not reachable:
        reading = ("fail only through p > 0.20 with T > 0, and p <= 0.20 was unreachable for the oracle: "
                   "uninformative; move the page to theories/current/")
    elif verdict == "IDENTITY HELPS (candidate)":
        reading = "candidate: move the page to theories/current/; needs new encounters"
    else:
        reading = "other: report as stated by the frozen rule"
    print(f"   READING (fixed in Revision 1): {reading}")

    print("\n== Sensitivity (fixed in Revision 1; cannot change the revised verdict)")
    print("   (a) leave one non-Fork tag-date out of the pool")
    for t in dev_pool:
        if t in fork:
            continue
        pool = [x for x in dev_pool if x != t]
        _r, T_, h_, n_, _ = score(pool)
        print(f"       without {t} ({wearer[t]}, median {med[t]:+.3f}): T {T_:+.4f}  p {h_}/{n_} = {h_ / n_:.3f}")
    print("   (b) prior weight k (planned k = 5)")
    for k in (1, 2, 10, 20, 1e9):
        r_, T_, h_, n_, _ = score(dev_pool, k)
        print(f"       k = {k:g}: gains {', '.join(f'{x[1]:+.3f}' for x in r_)}  T {T_:+.4f}  p {h_}/{n_} = {h_ / n_:.3f}")
    print("   (c) reply must start >= 1 ms after the incoming end")
    turns_c, _steps_c, _ex_c = build(0.001)
    set_history(turns_c)
    d_c = {t: [x["delay"] for x in turns_c[t]] for t in turns_c}
    med_c = {t: median(d) for t, d in d_c.items() if d}
    pool_c = sorted(t for t in DEV if len(d_c.get(t, [])) >= MIN_TURNS)
    sets_c = [s for s in combinations(pool_c, 3) if len({DATES[t] for t in s}) == 3]
    T_c = mean(gain(t, fork, pool_c, med_c, d_c)[0] for t in fork)
    Ts_c = [triple_T(s, pool_c, med_c, d_c) for s in sets_c]
    h_c = sum(x >= T_c - EPS for x in Ts_c)
    print(f"       turns {sum(len(d_c[t]) for t in pool_c)} on {len(pool_c)} tag-dates; "
          f"gains {', '.join(f'{gain(t, fork, pool_c, med_c, d_c)[0]:+.3f}' for t in fork)}; "
          f"T {T_c:+.4f}  p {h_c}/{len(sets_c)} = {h_c / len(sets_c):.3f}")
    set_history(turns)

    print("\n== REVISED SECONDARY 1 (reuses the six F04-spent dates; NOT an unseen test)")
    all_pool = sorted(t for t in DATES if len(delays.get(t, [])) >= MIN_TURNS)
    print(f"   eligible tag-dates on all 13 dates: {len(all_pool)}")

    def repeat_stat(label):
        groups = defaultdict(list)
        for t in all_pool:
            groups[label[t]].append(t)
        return {t: gain(t, ts, all_pool, med, delays) for w, ts in groups.items() if len(ts) >= 2 for t in ts}

    gains = repeat_stat(wearer)
    for t in sorted(gains, key=lambda t: (wearer[t], DATES[t])):
        g, mp, ms, sp, pp = gains[t]
        print(f"   whale {wearer[t]} {t} {DATES[t]}{'' if t in DEV else ' (spent)'} n={len(delays[t]):>3} "
              f"self {sp:.3f} pooled {pp:.3f} MAE pooled {mp:.3f} self {ms:.3f} gain {g:+.3f}")
    S = mean(g[0] for g in gains.values())
    pos = sum(g[0] > 0 for g in gains.values())
    print(f"   statistic S = mean gain over {len(gains)} repeat-whale tag-dates = {S:+.4f} s; positive {pos}/{len(gains)}")
    rng = random.Random(SEED)
    labels = [wearer[t] for t in all_pool]
    ge = done = rejected = 0
    while done < DRAWS:
        rng.shuffle(labels)
        lab = dict(zip(all_pool, labels))
        if len({(DATES[t], lab[t]) for t in all_pool}) < len(all_pool):
            rejected += 1
            continue
        done += 1
        gs = repeat_stat(lab)
        ge += bool(gs) and mean(x[0] for x in gs.values()) >= S - EPS
    print(f"   label permutation (seed {SEED}, {DRAWS} accepted draws, {rejected} rejected): p = {ge}/{DRAWS} = {ge / DRAWS:.4f}")

    if details:
        print("\n== Details: every revised eligible turn (tag, incoming line, reply line, delay s)")
        for t in sorted(turns, key=lambda t: (DATES[t], t)):
            for x in turns[t]:
                print(f"   {t} {x['line_in']} {x['line_reply']} {x['delay']:+.4f}")
        print("\n== Details: every revised exclusion (reason, tag, incoming line, reply line, delay s)")
        for e in excluded:
            print("   " + " | ".join(str(v) for v in e))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dialogues", type=Path)
    ap.add_argument("codas", type=Path)
    ap.add_argument("--details", action="store_true", help="list every turn and exclusion")
    ap.add_argument("--followup", action="store_true",
                    help="append checks written after the primary verdict was seen (exploratory)")
    ap.add_argument("--no-reply-yet", action="store_true",
                    help="score Revision 1 (replies starting after the incoming end only) instead")
    args = ap.parse_args()
    codas = load_codas(checked(args.dialogues, "dialogues"))
    wearer, join_report = name_wearers(codas, checked(args.codas, "codas"))

    by_tag = defaultdict(list)
    for c in codas:
        by_tag[c["tag"]].append(c)
    offsets = clock_offsets(by_tag)
    linked = links(by_tag, offsets)
    if args.no_reply_yet:
        print("== Inputs: SHA-256 match SOURCES.md (S01 dialogues and DominicaCodas)")
        print(f"   {len(codas)} codas on {len(by_tag)} tags, {len(set(DATES.values()))} dates")
        revised(by_tag, linked, wearer, args.details)
        return

    print("== Inputs: SHA-256 match SOURCES.md (S01 dialogues and DominicaCodas)")
    print(f"   {len(codas)} codas on {len(by_tag)} tags, {len(set(DATES.values()))} dates")
    print("\n== Wearer naming (role 1 IDN counts from the join; roles >= 2 named / matched)")
    for tag, own, other_named, other_matched in join_report:
        print(f"   {tag} {DATES[tag]} wearer={wearer[tag]:>14}  role1 {own}  roles>=2 named {other_named}/{other_matched}")

    print("\n== Same-day clock offsets (mode of rounded differences, >= 3 clicks, ICIs within 2 ms)")
    for (a, b), (off, sup, tot, nties) in sorted(offsets.items()):
        both1 = sum(1 for ca in by_tag[a] if ca["role"] == 1
                    for t, cb in linked.get(id(ca), []) if t == b and cb["role"] == 1)
        print(f"   {a}->{b}: offset {off:+d} s, support {sup}/{tot}{' (tie)' if nties > 1 else ''}, "
              f"role1-role1 links {both1}")

    turns, steps_by, excluded_all = {}, {}, []
    for tag in sorted(by_tag):
        turns[tag], steps_by[tag], ex = turns_for(tag, by_tag[tag], linked)
        excluded_all += ex

    cols = ["segments", "codas", "wearer_codas", "incoming", "next_is_wearer", "drop_not_after_start",
            "drop_echo", "drop_incoming_disputed", "drop_reply_disputed", "abstain_horizon", "eligible"]
    print("\n== Counts per tag-date (each step removes turns in this order)")
    print("   tag    date        wearer         " + " ".join(f"{c[:9]:>9}" for c in cols))
    for tag in sorted(by_tag, key=lambda t: (t not in DEV, DATES[t], t)):
        s = steps_by[tag]
        print(f"   {tag} {DATES[tag]} {wearer[tag]:>14} " + " ".join(f"{s[c]:>9}" for c in cols)
              + ("" if tag in DEV else "  (F04-spent date)"))
    tot = Counter()
    for tag in DEV:
        tot.update(steps_by.get(tag, Counter()))
    print("   development total: " + ", ".join(f"{c} {tot[c]}" for c in cols))

    delays = {t: [x["delay"] for x in turns[t]] for t in turns}
    med = {t: median(d) for t, d in delays.items() if d}
    dev_pool = sorted(t for t in DEV if len(delays.get(t, [])) >= MIN_TURNS)
    print(f"\n== Eligible development tag-dates (>= {MIN_TURNS} turns): {len(dev_pool)}")
    for t in dev_pool:
        print(f"   {t} {DATES[t]} {wearer[t]:>14} turns {len(delays[t]):>3}  median delay {med[t]:.3f} s")
    whales = {wearer[t] for t in dev_pool}
    print(f"   {len(whales)} whales, {len({DATES[t] for t in dev_pool})} dates")

    # ---------------- Primary test ----------------
    fork = [t for t in sorted(DEV) if wearer[t] == FORK]
    print(f"\n== PRIMARY: Fork ({FORK}) tag-dates {fork}")
    sets = [s for s in combinations(dev_pool, 3) if len({DATES[t] for t in s}) == 3]
    short = [t for t in fork if len(delays.get(t, [])) < MIN_TURNS]
    if short or len(fork) != 3 or len(sets) < 40:
        print(f"   INCONCLUSIVE by precondition: short Fork tag-dates {short}, sets {len(sets)}")
        return
    rows = [(t,) + gain(t, fork, dev_pool, med, delays) for t in fork]
    for t, g, mp, ms, sp, pp in rows:
        print(f"   {t} {DATES[t]} n={len(delays[t]):>3}  self prior {sp:.3f}  pooled prior {pp:.3f}  "
              f"MAE pooled {mp:.3f}  MAE self {ms:.3f}  gain {g:+.3f}")
    T = mean(r[1] for r in rows)
    mean_pool_mae = mean(r[2] for r in rows)
    Ts = [triple_T(s, dev_pool, med, delays) for s in sets]
    hits = sum(x >= T - EPS for x in Ts)
    p = hits / len(Ts)
    rank = 1 + sum(x > T + EPS for x in Ts)
    print(f"   T = {T:+.4f} s; 5% of mean pooled MAE = {0.05 * mean_pool_mae:.4f} s (mean pooled MAE {mean_pool_mae:.4f})")
    print(f"   pseudo-whale sets: {len(sets)}; sets with T >= T_Fork: {hits}; exact p = {hits}/{len(sets)} = {p:.4f}; "
          f"Fork rank {rank} (1 = largest)")
    print(f"   null T: min {min(Ts):+.4f}, median {median(Ts):+.4f}, max {max(Ts):+.4f}")
    all_pos = all(r[1] > 0 for r in rows)
    if all_pos and p <= 0.05 and T >= 0.05 * mean_pool_mae:
        verdict = "IDENTITY HELPS (candidate)"
    elif T <= 0 or p > 0.20:
        verdict = "IDENTITY ADDS NOTHING (fail)"
    else:
        verdict = "INCONCLUSIVE"
    print(f"   gains all > 0: {all_pos};  T > 0: {T > 0};  p <= 0.05: {p <= 0.05};  p > 0.20: {p > 0.20}")
    print(f"   PRIMARY VERDICT: {verdict}")

    # ---------------- Secondary 1: reused dates ----------------
    print("\n== SECONDARY 1 (reuses the six F04-spent dates; NOT an unseen test; nothing tuned on them)")
    all_pool = sorted(t for t in DATES if len(delays.get(t, [])) >= MIN_TURNS)
    print(f"   eligible tag-dates on all 13 dates: {len(all_pool)}")
    for t in all_pool:
        if t not in DEV:
            print(f"   {t} {DATES[t]} {wearer[t]:>14} turns {len(delays[t]):>3}  median {med[t]:.3f} s")

    def repeat_stat(label):
        groups = defaultdict(list)
        for t in all_pool:
            groups[label[t]].append(t)
        gains = {}
        for w, ts in groups.items():
            if len(ts) >= 2:
                for t in ts:
                    gains[t] = gain(t, ts, all_pool, med, delays)
        return groups, gains

    groups, gains = repeat_stat(wearer)
    for w, ts in sorted(groups.items()):
        if len(ts) >= 2:
            for t in ts:
                g, mp, ms, sp, pp = gains[t]
                print(f"   whale {w} {t} {DATES[t]}{'' if t in DEV else ' (spent)'} n={len(delays[t]):>3} "
                      f"self {sp:.3f} pooled {pp:.3f} MAE pooled {mp:.3f} self {ms:.3f} gain {g:+.3f}")
    S = mean(g[0] for g in gains.values())
    pos = sum(g[0] > 0 for g in gains.values())
    print(f"   statistic S = mean gain over {len(gains)} repeat-whale tag-dates = {S:+.4f} s; positive {pos}/{len(gains)}")
    rng = random.Random(SEED)
    labels = [wearer[t] for t in all_pool]
    ge = done = rejected = 0
    while done < DRAWS:
        rng.shuffle(labels)
        lab = dict(zip(all_pool, labels))
        if len({(DATES[t], lab[t]) for t in all_pool}) < len(all_pool):
            rejected += 1
            continue
        done += 1
        _g, gs = repeat_stat(lab)
        ge += mean(x[0] for x in gs.values()) >= S - EPS
    print(f"   label permutation (seed {SEED}, {DRAWS} accepted draws, {rejected} rejected for a whale twice on one date): "
          f"p = {ge}/{DRAWS} = {ge / DRAWS:.4f}")

    # ---------------- Secondary 2: the juvenile listener ----------------
    print("\n== SECONDARY 2: Tweak (6070, sw078c), one juvenile male on one date; no life-stage inference")
    tw = delays.get("sw078c", [])
    if tw:
        devmeds = [med[t] for t in dev_pool]
        pct = sum(m <= median(tw) for m in devmeds) / len(devmeds)
        print(f"   eligible turns {len(tw)}, delays {sorted(round(d, 3) for d in tw)}, median {median(tw):.3f} s; "
              f"share of {len(devmeds)} eligible dev tag-date medians <= it: {pct:.2f}"
              f"{'' if 'sw078c' in dev_pool else ' (Tweak itself below the 5-turn rule)'}")
    else:
        print("   no eligible turns")

    # ---------------- Secondary 3: same cue, two listeners ----------------
    print("\n== SECONDARY 3: third-party codas linked across sw090a (Pinchy) and sw090b (Fork), role >= 2 on both")
    nxt = {}
    for tag in ("sw090a", "sw090b"):
        segs = defaultdict(list)
        for c in by_tag[tag]:
            segs[c["rec"]].append(c)
        for seq in segs.values():
            seq.sort(key=lambda c: (c["start"], c["line"]))
            for x, y in zip(seq, seq[1:]):
                nxt[id(x)] = y
    outcome = Counter()
    wearer_next = {"Pinchy": [], "Fork": []}
    for ca in by_tag["sw090a"]:
        for t, cb in linked.get(id(ca), []):
            if t != "sw090b" or ca["role"] < 2 or cb["role"] < 2:
                continue
            na, nb = nxt.get(id(ca)), nxt.get(id(cb))
            def desc(n, inc):
                if n is None:
                    return "end of segment", None
                return f"role {n['role']} line {n['line']}", n["start"] - inc["end"]
            da, la = desc(na, ca)
            db, lb = desc(nb, cb)
            ka = "Pinchy" if na and na["role"] == 1 else "other/none"
            kb = "Fork" if nb and nb["role"] == 1 else "other/none"
            outcome[(ka, kb)] += 1
            if ka == "Pinchy":
                wearer_next["Pinchy"].append(la)
            if kb == "Fork":
                wearer_next["Fork"].append(lb)
            if args.details:
                fa = f"{la:+.3f}" if la is not None else "-"
                fb = f"{lb:+.3f}" if lb is not None else "-"
                print(f"   a line {ca['line']} -> {da} ({fa} s) | b line {cb['line']} -> {db} ({fb} s)")
    print(f"   linked third-party codas: {sum(outcome.values())}; next coda by wearer on each tag: "
          + ", ".join(f"{a} on a / {b} on b: {n}" for (a, b), n in sorted(outcome.items())))
    if args.details:
        # Added after the verdict to report the delays the plan asked for; printed only with --details,
        # so the planned output stays byte-identical.
        for who, ds in wearer_next.items():
            print(f"   delay to {who}'s next coda: n {len(ds)}, median {median(ds):+.3f} s, "
                  f"range {min(ds):+.3f} to {max(ds):+.3f} s")

    # ---------------- Secondary 4: ROLE labels ----------------
    print("\n== SECONDARY 4: ROLE track P(non-adult) labels: not available "
          "(ROLE verdict inconclusive; no role table was written)")

    if args.followup:
        followups(fork, dev_pool, med, delays, turns, wearer, T, Ts)

    if args.details:
        print("\n== Details: every eligible turn (tag, incoming line, reply line, delay s)")
        for t in sorted(turns, key=lambda t: (DATES[t], t)):
            for x in turns[t]:
                print(f"   {t} {x['line_in']} {x['line_reply']} {x['delay']:+.4f}")
        print("\n== Details: every exclusion (reason, tag, incoming line, reply line, delay s)")
        for e in excluded_all:
            print("   " + " | ".join(str(v) for v in e))


if __name__ == "__main__":
    main()
