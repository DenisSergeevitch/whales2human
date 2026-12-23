"""How large a gain could the forecast of each T-1467 'had a chance' test reach at best? Rule: reach.md.

python3 -B reach.py INPUTS [--out reach.csv]

Uses the page's own functions, checks the published headline and swaps the cue for one that knows the
answer. INPUTS is the folder of replay.py plus S01/DominicaCodas.csv, S02/pacific_coda_data.csv and eight
more S06 files: sw14_106a, sw14_114a, sw14_119a, sw15_061b, sw15_090a, sw15_100a, sw16_103a and sw16_115b.
Four pages whose inputs are not at hand rest on published numbers.
"""
import argparse
import contextlib
import csv
import io
import sys
import tempfile
import types
from collections import Counter, defaultdict
from math import log
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment, linprog

from replay import EXP, same  # also sets the import path
import score

sys.modules.setdefault("soundfile", types.ModuleType("soundfile"))  # before_both reads no audio here
S01 = "S01/sperm-whale-dialogues.csv"


def by_date(values, dates):
    return float(np.mean([np.mean(values[dates == d]) for d in dict.fromkeys(dates)]))


def deal(cue, miss, dates, sign=1):
    """The values of each date, handed out in the order of the rival's miss."""
    out = np.empty(len(cue))
    for d in set(dates):
        i = np.flatnonzero(dates == d)
        out[i[np.argsort(sign * miss[i], kind="stable")]] = np.sort(cue[i])
    return out


def levels(miss, allowed):
    """Best of a few allowed values per case for a fitted weight, found by turns."""
    allowed = np.array(allowed, dtype=float)
    cue = allowed[np.searchsorted(np.quantile(miss, np.arange(1, len(allowed)) / len(allowed)), miss)]
    for _ in range(100):
        slope, start = np.polyfit(cue, miss, 1)
        new = allowed[abs(miss[:, None] - start - slope * allowed).argmin(1)]
        if (new == cue).all():
            break
        cue = new
    return cue


def free(gain, y, miss):
    """A measured cue with a fitted weight can carry the outcome, or the rival's miss."""
    return max(gain(y), gain(miss))


def both_ways(gain, cue, miss, dates):
    return max(gain(deal(cue, miss, dates, s)) for s in (1, -1))


def final_slowdown(d):
    import final_slowdown as m
    cs = m.cases(m.read(d / S01), m.DEV, 2.0, defaultdict(int))
    B, _, y = m.design(cs)
    tag = np.array([c["tag"] for c in cs])

    def gain(cue):
        return float(np.mean([b - a for b, a, _, _ in m.lodo(cs, cue).values()]))
    miss = np.empty(len(y))
    for t in set(tag):
        miss[tag == t] = y[tag == t] - m.fit(B[tag != t], y[tag != t])[0](B[tag == t])
    cue = np.array([c["s"] for c in cs])
    return ["1646", "-0.00118"], [len(cs), gain(cue)], free(gain, y, miss), both_ways(gain, cue, miss, tag), "script"


def series(name, published):
    def page(d):
        m = __import__(name)
        recs = m.read(d / S01)
        cs = m.collect(recs, m.DEV, m.frequencies(recs), Counter())
        tag, y = (np.array([c[k] for c in cs]) for k in ("tag", "y"))

        def folds(cue):
            return m.folds(dict.fromkeys(m.DEV, [dict(c, f=v) for c, v in zip(cs, cue)]))

        def gain(cue):
            return m.mean_gain(m.lodo(folds(cue)))
        cue = np.array([c["f"] for c in cs])
        miss = np.empty(len(y))
        for _, _, te, loss in folds(cue).values():
            miss[te] = np.where(y[te] == 1, 1, -1) * np.sqrt(loss)
        return published, [len(cs), gain(cue)], free(gain, y, miss), both_ways(gain, cue, miss, tag), "script"
    return page


def turn_length(d):
    import turn_length as m
    m.HASHES.pop("S05/Haifa_annotations.csv")  # the transfer set is not part of the coded comparison
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("S01", "S05"):
            Path(tmp, name).mkdir()
        Path(tmp, S01).symlink_to((d / S01).resolve())
        Path(tmp, "S05/Haifa_annotations.csv").touch()
        rows = m.targets(m.load(tmp)[0], 10.0)[0]
    y, cue = (np.array([log(r[k]) for r in rows]) for k in ("nB", "nA"))
    dates = np.array([r["date"] for r in rows])
    miss = y - np.array([p for p, _ in m.lodo(rows)[1]])

    def gain(v):
        return m.datemean(m.lodo(rows, values=list(v))[0])
    return ["686", "-0.00077"], [len(rows), gain(cue)], free(gain, y, miss), both_ways(gain, cue, miss, dates), "script"


def turns_motion(d):
    import turns_motion as m
    rows = m.events(m.load(d / "Assayag/roles.csv"), {})[0]
    day, y, cue = (np.array([getattr(e, k) for e in rows]) for k in ("day", "y", "switches"))

    def forecast(v):
        x = [e.x + (() if v is None else (float(c),)) for e, c in zip(rows, y if v is None else v)]
        out = np.empty(len(rows))
        for t in set(day):
            tr, te = np.flatnonzero(day != t), np.flatnonzero(day == t)
            out[te] = m.predict([x[i] for i in tr], [y[i] for i in tr], [x[i] for i in te])
        return out
    base = forecast(None)

    def gain(v):
        return by_date(abs(y - base) - abs(y - forecast(v)), day)
    return (["1360", ".109896", ".110748"], [len(rows), by_date(abs(y - base), day), by_date(abs(y - forecast(cue)), day)],
            gain(levels(y - base, (1, 2, 3))), both_ways(gain, cue, y - base, day), "script")


def calling_listener(d):
    import calling_listener as m
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "S19A").mkdir()
        Path(tmp, "S19A/retag.csv").symlink_to((d / "Assayag/roles.csv").resolve())
        Path(tmp, "S06").symlink_to((d / "S06").resolve())
        rows = m.cases(Path(tmp))
    tags = np.array([r.tag for r in rows])
    x, y, _, cue = m.design(rows, False)

    def errors(v):
        return (m.fit(np.column_stack([x[:, :-1], v]), y, tags)[0] - y[:, None]) ** 2
    e, on = errors(cue), tags[cue]
    base = m.fit(x, y, tags)[0][:, 0]
    best = errors(levels(y - base, (0, 1)))
    per_date = [np.mean((e[:, 0] - e[:, 1])[cue & (tags == t)]) for t in dict.fromkeys(on)]
    shift = np.mean([np.mean((y - base)[cue & (tags == t)]) ** 2 for t in dict.fromkeys(on)])
    return (["1037", "188", ".0028489", ".0028438"], [len(y), cue.sum(), by_date(e[cue, 0], on), by_date(e[cue, 1], on)],
            by_date((best[:, 0] - best[:, 1])[cue], on), float(np.mean(np.maximum(per_date, 0))),
            f"script; cue on in every scored case; any size of shift per date {shift:.6f}")


def depth_order(d):
    import depth_order as m
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "retagged").mkdir()
        (root / m.S19).symlink_to((d / "Assayag/roles.csv").resolve())
        for name in ("S01", "S06"):
            (root / name).symlink_to((d / name).resolve())
        events = m.select(root, False)
    tags = np.array([e.tag for e in events])
    gaps = np.array([e.call.gaps[:4] for e in events])
    x, y = zip(*(e.now for e in events))
    x, y = np.column_stack([x, np.sort(gaps, axis=1) / 1e9]), np.array(y)
    base, cue = m.forecast(x, y, tags)[0], m.contrast(gaps)

    def loss(v):
        return by_date((y - m.forecast(np.column_stack([x, v]), y, tags)[0]) ** 2, tags)
    rival = by_date((y - base) ** 2, tags)

    def gain(v):
        return rival - loss(v)
    return (["349", ".15410", ".15458"], [len(y), rival, loss(cue)], free(gain, y, y - base),
            both_ways(gain, cue, y - base, tags), "script")


def count_order(d):
    import count_order as m
    blocks = m.load(d / S01, m.S01)[0]
    counts = m.tensors(blocks)
    day, old, last, y = map(np.array, zip(*((b.day, *b.seq[j - 2:j + 1]) for b in blocks for j in range(2, len(b.seq)))))

    def costs(v):
        code = 16 * v.astype(int) + 4 * last + y
        new = {k: np.concatenate([c[0, :20], np.bincount(code[day == k], minlength=64)])[None] for k, c in counts.items()}
        base, cost = np.empty(len(y)), np.empty(len(y))
        for k, train, _ in m.folds(new):
            p1, p2 = m.losses(train, 2)
            base[day == k], cost[day == k] = p1[0, code[day == k]], p2[0, code[day == k]]
        return by_date(base, day), by_date(cost, day)

    def gain(v):
        a, b = costs(v)
        return a - b
    return ["582", "0.5754", "0.5981"], [len(y), *costs(old)], gain(y), both_ways(gain, old, y, day), "script"


def dialect_clock(d):
    import dialect_clock as m
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "retag.csv").symlink_to((d / "Assayag/roles.csv").resolve())
        for name in ("S01", "S02", "S06"):
            (root / name).symlink_to((d / name).resolve())
        refs, labels = m.references(root)
        rows = m.trials(root, m.DEV, refs, labels, False)[0]
    y, w = np.array([r.delay for r in rows]), m.weights(rows)
    tag, cue = np.array([r.tag for r in rows]), np.array([r.estimates[0] for r in rows])

    def forecast(v):
        return m.predict([m.replace(r, estimates=[e]) for r, e in zip(rows, v)])

    def gain(v):
        a, b = m.error(y, forecast(v), w)
        return a - b
    miss = y - forecast(cue)[:, 0]
    # The weight is fixed at one, so the cue stays inside the range the catalogue gave.
    best = max(gain(np.clip(s * miss + c, cue.min(), cue.max())) for s in (1, 2, 5, 100) for c in np.arange(-3, 3.01, .1))
    return (["147", "1341.36", "1351.23"], [len(y), *m.error(y, forecast(cue), w)], best,
            both_ways(gain, cue, miss, tag), f"script; cue between {1000 * cue.min():.0f} and {1000 * cue.max():.0f} ms")


def before_both(d):
    import before_both as m
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "S19A").mkdir()
        (root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").symlink_to((d / "Assayag/roles.csv").resolve())
        (root / "S01").symlink_to((d / "S01").resolve())
        rows = m.sample("S19A", m.inputs(root, False)[0]["S19A"], {})
    dev, late = [e for e in rows if e.date in m.EARLY], [e for e in rows if e.date not in m.EARLY]
    typical, weights, _ = m.fit(dev)
    parts = [(m.features(p, typical), np.array([e.y for e in p]), np.array([e.date for e in p])) for p in (dev, late)]

    def loss(b, x, y, date):
        return by_date(m.losses(m.probs(x @ b), y), date)
    rival, common = (loss(weights[k], *parts[1]) for k in (2, 4))
    answers = [np.eye(9)[y][:, 1:] for _, y, _ in parts]

    def gain(cues):
        new = [np.concatenate([x[:, :, :33], c[:, :, None]], axis=2) for (x, _, _), c in zip(parts, cues)]
        b = m.fit(dev, lambda *_: new[0], [[], m.COLUMNS[2], m.COLUMNS[4]])[1][-1]
        return rival - loss(b, new[1], *parts[1][1:])
    dealt = []
    for (x, y, date), a in zip(parts, answers):
        cue, miss = x[:, :, 33], a - m.probs(x @ weights[2])[:, 1:]
        new = np.empty_like(cue)
        for t in set(date):
            i = np.flatnonzero(date == t)
            new[i] = cue[i[linear_sum_assignment(miss[i] @ cue[i].T, maximize=True)[1]]]
        dealt.append(new)
    return ["1107", ".171980", ".171999"], [len(late), rival, common], gain(answers), gain(dealt), "script"


def pitch_delay(d):
    import pitch_delay as m
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "calls.csv").symlink_to((d / "Assayag/roles.csv").resolve())
        for p in (d / "S06").iterdir():
            (root / p.name).symlink_to(p.resolve())
        tags = [t for t in m.DAYS if t != "103a"]
        calls = m.read_calls(root, tags)
        rows = [r for t in tags for r in m.analyze(root, t, calls[t], False)]
    tag = np.array([r.tag for r in rows])
    plain, late, known = np.array([(r.scores[5], r.scores[8], m.gain(r.mock)) for r in rows]).T
    per_date = [np.mean((late - plain)[tag == t]) for t in tags]
    return (["213", ".350118", ".349820"], [len(rows), by_date(plain, tag), by_date(late, tag)],
            by_date(np.maximum(plain, late) - plain, tag), float(np.mean(np.maximum(per_date, 0))),
            f"script; delay on in every scored case; a planted 300 ms delay gains {by_date(known, tag):.4f}")


def climb(score_of, moves, state, rng, starts=30):
    """Hill climbing with random starts. `moves` changes a state in place and returns the undo."""
    best = -1
    for _ in range(starts):
        s = state(rng)
        now, idle = score_of(s), 0
        while idle < 400:
            undo = moves(s, rng)
            new = score_of(s)
            idle = 0 if new > now else idle + 1
            if new < now:
                undo()
            else:
                now = new
        best = max(best, now)
    return best


def fixed_roles(d):
    import fixed_roles as m
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "roles.csv").symlink_to((d / "Assayag/roles.csv").resolve())
        (root / "S04").symlink_to((d / "S04").resolve())
        groups = m.read(root)
    rng, total = np.random.default_rng(1), Counter()
    for _, calls in sorted(groups.items()):
        if len({c.role for c in calls}) < 2 or max(c.end for c in calls) - min(c.start for c in calls) + 2 < 30:
            continue
        pools, slots = m.layout(calls, 0)
        pairs = [(a, b) for a in calls for b in calls if a.end + 2.5 < b.start <= a.end + 3.5]
        total.update(pairs=len(pairs), seen=sum(a.role != b.role for a, b in pairs),
                     expected=float(sum(m.probability(pools, slots[a.row], slots[b.row]) for a, b in pairs)))
        if not pairs:
            continue
        roles = sorted({c.role for c in calls})
        used = sorted({c.row for p in pairs for c in p})

        def relabel(s, rng):
            row, old = (r := used[rng.integers(len(used))]), s[r]
            s[row] = roles[rng.integers(len(roles))]
            return lambda: s.__setitem__(row, old)
        total["any"] += climb(lambda s: sum(s[a.row] != s[b.row] for a, b in pairs), relabel,
                              lambda rng: {r: roles[rng.integers(len(roles))] for r in used}, rng)
        ends = [(slots[a.row], slots[b.row]) for a, b in pairs]
        free = [p for p, v in pools.items() if len(set(v)) > 1]

        def swap(s, rng):
            if not free:
                return lambda: None
            v = s[free[rng.integers(len(free))]]
            i, j = rng.integers(len(v), size=2)
            v[i], v[j] = v[j], v[i]

            def undo():
                v[i], v[j] = v[j], v[i]
            return undo
        total["dealt"] += climb(lambda s: sum(s[p][a][i] != s[q][b][j] for (p, a, i), (q, b, j) in ends), swap,
                                lambda rng: {p: [v[k] for k in rng.permutation(len(v))] for p, v in pools.items()}, rng)
    n = total["pairs"]
    return (["285", "107", "134.581"], [n, total["seen"], total["expected"]], (total["any"] - total["expected"]) / n,
            (total["dealt"] - total["expected"]) / n, "script; the best labels are found by search")


def fourth_budget(d):
    import fourth_budget as m
    groups = m.screen(d / S01).values()
    total = sum((m.score(g, False) for g in groups), Counter())
    best = sum(min(sum(c.sharp for c in g), sum(c.seven for c in g)) for g in groups)
    room = (best - total["short"]) / total["alarms"]
    return ["56", "26", "28"], [total[k] for k in ("alarms", "sharp", "short")], room, room, "script; both readings are the same"


def gulf_ascent():
    """Bounds from the page: Brier score of the baseline and with every probability lowered, share of rises."""
    p, part = map(np.ravel, np.meshgrid(np.linspace(0, 1, 201), (0, .25, .5, .75, 1)))
    drop = part * (p - p * np.exp(-.4) / (1 - p + p * np.exp(-.4)))  # two donors can drop less than one
    p, drop, y = np.r_[p, p[p <= .5]], np.r_[drop, drop[p <= .5]], np.r_[0 * p, 1 + 0 * p[p <= .5]]
    before, after = (y - p) ** 2, (y - p + drop) ** 2
    rises = np.mean([18 / 151, 14 / 141, 16 / 137])
    ends = [linprog(s * np.where(y == 0, before - after, 0), A_eq=[y, 1 - y, before, after],
                    b_eq=[rises, 1 - rises, .091970, .095201]).fun * s for s in (1, -1)]
    return f"published numbers allow {ends[0]:.4f} to {ends[1]:.4f}"


def buzz_clustering():
    """Upper bound: every split of the 64 counts, a cue at its strongest, outcomes and error per date as published."""
    n = np.array([(i, j, k, 64 - i - j - k) for i in range(1, 62) for j in range(1, 63 - i) for k in range(1, 64 - i - j)])
    error, gain, seen = [], [], np.repeat(range(4), len(n))
    for y in range(4):
        e = n / 64 - np.eye(4)[y]
        step = n.min(1)[:, None] / 256 * np.array([1, -1, -1, 1]) * (1 if y in (0, 3) else -1)
        error.append((e ** 2).sum(1))
        gain.append(error[-1] - ((e + step) ** 2).sum(1))
    dates = [((354, 172, 170, 277), .574125), ((205, 49, 48, 42), .539520), ((255, 48, 48, 155), .436319), ((83, 61, 61, 138), .590901)]
    top = [-linprog(-np.concatenate(gain), A_eq=np.vstack([seen == y for y in range(4)] + [np.concatenate(error)]),
                    b_eq=[*np.divide(c, sum(c)), loss]).fun for c, loss in dates]
    return f"published numbers allow up to {np.mean(top):.3f}"


PAGES = {"before-both": before_both, "final-slowdown": final_slowdown, "depth-order": depth_order,
         "pitch-delay": pitch_delay, "dialect-clock": dialect_clock, "count-order": count_order,
         "speedup-invites": series("speedup_invites", ["1307", "-0.00024"]), "fixed-roles": fixed_roles,
         "calling-listener": calling_listener, "fourth-budget": fourth_budget, "turns-motion": turns_motion,
         "count-direction": series("count_direction", ["149", "-0.00532"]), "turn-length": turn_length}
NO_INPUTS = {
    "echo-pace": ("keeps", "by form: a measured cue with a fitted weight can carry the outcome itself"),
    "gap-shrink": ("cannot tell", "yes/no cue with a fitted weight; the page gives no spread of the misses"),
    "gulf-ascent": ("cannot tell", gulf_ascent), "buzz-clustering": ("cannot tell", buzz_clustering)}


KEEPS, NO_ROOM, UNKNOWN = "keeps", "no room", "cannot tell"


def judge(gain, plausible):
    return UNKNOWN if gain is None else KEEPS if gain >= plausible else NO_ROOM


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    codes = {**score.read(EXP / "fair-chance/first.csv"), **score.read(EXP / "fair-chance/corrected.csv")}
    table, verdicts = [], {}
    for page, old in codes.items():
        if score.verdict(old) != "had a chance":
            continue
        page, want = page[:-3], score.plausible(old)
        row = dict(page=page, plausible=f"{want:.6g}", found_80=old["mde"])
        if page in PAGES:
            with contextlib.redirect_stdout(io.StringIO()):
                published, seen, any_cue, this_cue, how = PAGES[page](args.inputs)
            if not same(published, seen):
                raise SystemExit(f"{page}: published {published}, replayed {seen}")
            row.update(published=" ".join(published), replayed=" ".join(f"{x:.6g}" for x in seen))
            if any(want > g > .9 * want for g in (any_cue, this_cue)):
                raise SystemExit(f"{page}: within a tenth of the plausible size, see reach.md")
            verdicts[page] = judge(any_cue, want), judge(this_cue, want)
            row.update(any_cue=f"{any_cue:.6g}", share=f"{want / any_cue:.2f}", this_cue=f"{this_cue:.6g}")
        else:
            verdict, how = NO_INPUTS[page]
            verdicts[page] = verdict, UNKNOWN
            row.update(published="", replayed="", any_cue="", share="", this_cue="")
            how = how() if callable(how) else how
        row.update(any_verdict=verdicts[page][0], this_verdict=verdicts[page][1], basis=how)
        table.append(row)
        print(*row.values(), sep=" | ", flush=True)
    for k, name in enumerate(("any cue", "this cue")):
        by, sizes = defaultdict(list), {}
        for page, s in score.read(score.HERE / "sample.csv").items():
            if s["use"] == "pilot":
                continue
            new = verdicts.get(page[:-3], (KEEPS,) * 2)[k]
            by[s["stratum"]].append(score.UNKNOWN if new == UNKNOWN else
                                    score.verdict(dict(codes[page], ceiling="yes") if new == NO_ROOM else codes[page]))
            sizes[s["stratum"]] = int(s["stratum_pages"])
        print(f"\n{name}:", dict(Counter(v[k] for v in verdicts.values())), dict(Counter(v for x in by.values() for v in x)))
        for v in score.VERDICTS[:5]:
            print("  {:24s} {:.0%} ({:.0%} to {:.0%})".format(v, *score.share(by, sizes, {v}, set(score.VERDICTS[:5]))))
        print("  reading:", score.reading(by, sizes)[2])
    if args.out:
        with args.out.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, table[0], lineterminator="\n")
            w.writeheader()
            w.writerows(table)


if __name__ == "__main__":
    main()
