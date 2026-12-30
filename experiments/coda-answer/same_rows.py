#!/usr/bin/env python3
"""Two checks of the plan T-3198 that @lwroo asked for, and one line without a vote for the day of the score. The rules are in plan.md, "Where codas stand close together".
It uses answer.py as it is and changes nothing in it.

  same_rows.py shared FOLDER            a change that nobody answers, only where codas stand close together: how often do rule 9 and the new line let it pass?
  same_rows.py planted FOLDER TRIES     the new line if whales do answer
  same_rows.py recount FOLDER TRIES [silent | head]
                                        how often would "no change" be wrong? Each move is counted again on the changed clicks, beside the shorter way of the gate
  same_rows.py rehearse FOLDER          the new line with the move of the rehearsal in place of the true moments
  same_rows.py score FOLDER             the new line at the true moments: after the output of answer.py score is public, not before 28 December 2026, 00:00 UTC

FOLDER is that of answer.py fetch. All but the last compute nothing within 20 s of a true moment. Needs numpy and scipy.
"""
import datetime, importlib.util, multiprocessing, pathlib, sys
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("answer", HERE / "answer.py"); A = importlib.util.module_from_spec(spec); sys.modules["answer"] = A; spec.loader.exec_module(A)
KINDS, CLOSE = ("silent", "head"), 60.0                      # a row stands close to another one that begins in so many s before it
SPEEDS = (("for hours", 1e9), ("5 minutes", 300), ("2 minutes", 120), ("1 minute", 60), ("half a minute", 30))    # as in the gate of answer.py
PLANTS = (("silent", 0.10, 0), ("silent", 0.15, 0), ("head", 0.10, 10), ("head", 0.15, 10))


def pairs(steady, kind): return steady[..., list(A.COLUMNS[kind])]    # (sum, cases) of each row


def counted(job):
    """For each move, at the coda and in the three looks, for each row and both questions: sum and cases"""
    r, moves = job; x = np.stack([[r.steady(m, early) for early in range(A.EARLY + 1)] for m in moves]); return np.stack([pairs(x, kind) for kind in KINDS])


class Rows:
    """What is fixed for each row, whatever the move: encounter, pulses, does another row stand close before it, and which looks count for it by rule 9"""
    def __init__(self, data):
        n = [len(r.rows) for r in data]; self.encounter = np.repeat(A.encounters(data), n); self.pulses = np.repeat([r.recorder not in A.CLOSED for r in data], n); self.count = self.encounter.max() + 1; self.names = A.names(data, A.encounters(data))
        self.close = np.concatenate([[((r.every[0] < a) & (r.every[0] >= a - CLOSE)).any() for a in r.first] for r in data]); self.of = np.repeat(np.arange(len(data)), n)
        self.quiet = {kind: np.concatenate([np.stack([r.quiet(r.long, e * (A.AFTER + A.LONG), kind) for e in range(1, A.EARLY + 1)], 1) for r in data]) for kind in KINDS}

    def add(self, x, rows=slice(None)): return np.einsum("...rc,rn->...nc", x[..., rows, :], np.eye(self.count)[self.encounter[rows]])

    def tables(self, x, kind):
        """x: ... looks by rows by (sum, cases). Encounters by (sum, cases): the coda, after callers with pulses, the closest look, all looks; then the rows for which a look counts, at the coda and in the closest look that counts for them"""
        quiet = self.quiet[kind]; has = quiet.any(1); look = np.where(has, quiet.argmax(1) + 1, 0); own = x[..., look, np.arange(len(look)), :]; coda = x[..., 0, :, :]
        return [self.add(coda), self.add(coda, self.pulses), self.add(x[..., 1, :, :]), self.add(x[..., 1:, :, :].sum(-3)), self.add(coda, has), self.add(own, has)]


def more_than_before(now, then):
    """The new line. now, then: a table of the true moments and one of the moves, of the same rows at the coda and in their look. What is seen at the coda less what is seen in the look, each less the usual value of its encounters.
    The true moments and the moves are rows treated alike, for the usual values and for p. The interval as in rule 8: one encounter left out at a time, never narrower than the moves give."""
    from scipy.stats import t as student
    parts = []
    for real, null in (now, then): x = np.concatenate([real[None], null]); usual = x[..., 0].sum(0) / np.maximum(x[..., 1].sum(0), 1); parts.append((x[..., 0] - x[..., 1] * usual, x[..., 1]))
    size = lambda keep: [p[:, keep].sum(1) / np.maximum(n[:, keep].sum(1), 1) for p, n in parts]
    every = np.arange(now[0].shape[0]); used = np.flatnonzero(now[0][:, 1]); e = len(used); a, b = size(every); d = a - b; left = np.array([np.subtract(*[v[0] for v in size(every != j)]) for j in used])
    wide = student.ppf(0.975, max(e - 1, 1)) * max(np.sqrt((e - 1) / e * ((left - left.mean()) ** 2).sum()), d[1:].std())
    return dict(x=d[0], low=d[0] - wide, high=d[0] + wide, p=(np.abs(d) >= abs(d[0]) - 1e-12).mean(), now=a[0], then=b[0], n=now[0][:, 1].sum(), n_then=then[0][:, 1].sum(), e=e)


def verdict(kind, real, null):
    """Is a change read by the plan, p counted four times? And is the new line clear too: p .05 or less, on the same side?"""
    j, pulses, *before = (A.judge(x, y) for x, y in zip(real[:4], null[:4])); read = A.reading(kind, j, before, pulses, 4 * j["p"], A.LIMIT[kind]).startswith("A CHANGE"); d = more_than_before((real[4], null[4]), (real[5], null[5]))
    return read, read and d["p"] <= 0.05 and d["x"] * j["x"] > 0, d


def without(tables, k): return [np.delete(x, k, 0) for x in tables]


def ways(job):
    """The course, for each move, at the coda, in the closest look and in both: the votes summed, their number, and how much of each vote comes from rows with another one close before, summed"""
    r, m = job; close = np.array([((r.every[0] < a) & (r.every[0] >= a - CLOSE)).any() for a in r.first], float); out = []
    looks = [np.where(r.quiet(0 * r.long, ago, "course")[None, :, None], r.courses((r.first + m[:, None]) % r.end - ago), np.nan) for ago in A.AGO]
    for x in (r.courses((r.last + m[:, None]) % r.end), looks[0], np.concatenate(looks, 1)):
        v, d = A.votes(x), A.votes(np.where(np.isfinite(x), np.tile(close, x.shape[1] // len(close))[None, :, None], np.nan)); out.append(np.stack([np.nansum(v, 1), np.isfinite(v).sum(1), np.nansum(d, 1)], 1))
    return np.stack(out)


def turning(data, moves, pool):
    """The same for the course and a change that goes on for hours. It has no new line. The pace needs none: only first rows of a bout count, and they are the same before the coda"""
    group = A.encounters(data); t = np.zeros((4, A.MOVES, max(group) + 1, 3))          # the coda, after callers with pulses, the closest look, both
    for x, r, e in zip(pool.map(ways, list(zip(data, moves)), chunksize=1), data, group): t[0, :, e] += x[0]; t[1, :, e] += x[0] * (r.recorder not in A.CLOSED); t[2, :, e] += x[1]; t[3, :, e] += x[2]
    null = t[..., :2]; limit = A.limits({"course": null[0]})["course"]; share = [v[..., 2].sum() / v[..., 1].sum() for v in t]; print(f"  course: such rows give {share[0]:.0%} of the votes at the coda, {share[2]:.0%} in the closest look, {share[3]:.0%} in both. A change is read")
    for who, size, part in (("in all rows alike", limit, t[..., 1]), ("only in rows with another one close before", limit / share[0], t[..., 2])):
        y, hit = null.copy(), 0; y[..., 0] += size * part
        for k in range(A.MOVES): j, pulses, *before = (A.judge(y[i, k], np.delete(null[i], k, 0)) for i in range(4)); hit += A.reading("course", j, before, pulses, 4 * j["p"], limit).startswith("A CHANGE")
        print(f"    {who:44s}for hours {hit / A.MOVES:.1%}", flush=True)


def shared(data, moves, pool):
    rows = Rows(data); got = np.concatenate(pool.map(counted, list(zip(data, moves)), chunksize=1), 3)
    print(f"Moved moments only, {A.MOVES} moves. {len(rows.close)} rows, {rows.close.sum()} with another one that begins in the {CLOSE:.0f} s before\nShare of the cases that such rows give")
    for x, kind in zip(got, KINDS):
        quiet = rows.quiet[kind]; n = x[..., 1].mean(0); has = quiet.any(1); look = np.where(has, quiet.argmax(1) + 1, 0); own = n[look, np.arange(len(look))] * has; part = lambda v: v[rows.close].sum() / v.sum()
        print(f"  {kind:7s}at the coda {part(n[0]):.0%}, in the closest look {part(n[1]):.0%}, in all looks {part(n[1:].sum(0)):.0%}, in the new line {part(own):.0%}. {has.sum()} rows have a look that counts, {n[0][has].sum() / n[0].sum():.0%} of the cases at the coda: {n[0][has].sum():.0f} there, {own.sum():.0f} in the look")
    print("\nBoth whales share a change of the size of the limit and nobody answers. In so many of the moves a change is read, and the new line is clear too")
    for x, kind in zip(got, KINDS):
        null = rows.tables(x, kind); line = [more_than_before((null[4][k], np.delete(null[4], k, 0)), (null[5][k], np.delete(null[5], k, 0))) for k in range(A.MOVES)]
        print(f"  {kind}: if nothing happens, p of the new line is .05 or less in {np.mean([d['p'] <= 0.05 for d in line]):.1%}, and its interval leaves out 0 in {np.mean([d['low'] * d['high'] > 0 for d in line]):.1%}", flush=True)
        for who, where in (("in all rows alike", rows.close | True), ("only in rows with another one close before", rows.close)):
            size = A.LIMIT[kind] * where / (x[:, 0, where, 1].sum() / x[:, 0, :, 1].sum()); out = []
            for words, over in SPEEDS:
                part = np.array([1.0] + [max(0, 1 - s / over) for s in (15, 31, 47)]); c = np.zeros(2)
                for k in range(A.MOVES): y = x[k].copy(); y[..., 0] += part[:, None] * size * y[..., 1]; c += verdict(kind, rows.tables(y, kind), without(null, k))[:2]
                out.append(f"{words} {c[0] / A.MOVES:.0%} and {c[1] / A.MOVES:.0%}")
            print(f"    {who:44s}" + ", ".join(out), flush=True)
    turning(data, moves, pool)


def answered(job):
    """As plant in answer.py, but row by row: the counts of the tested move with planted answers, and what ten other moves see more"""
    r, moves, kind, share, size, seed, tries = job; out = []; every = range(A.EARLY + 1)
    for k in range(tries):
        rng = np.random.default_rng((seed, k)); c, spans = r.planted(moves[k], kind, share, size, rng); real = np.stack([pairs(r.steady(moves[k], e, c), kind) for e in every]); j = rng.integers(0, len(moves) - 1, A.OTHERS)
        out.append((real, np.stack([[pairs(r.steady(m, e, c, spans) - r.steady(m, e, None, spans), kind) for e in every] for m in moves[j + (j >= k)]]) if len(spans) else None))
    return out


def planted(data, moves, pool, tries):
    rows = Rows(data); got = np.concatenate(pool.map(counted, list(zip(data, moves)), chunksize=1), 3); print(f"Moved moments only. Answers planted as in the gate, {tries} tries each: a change is read | and the new line is clear too | on average the new line, at the coda, before it, half its interval")
    for kind, share, size in PLANTS:
        x = got[KINDS.index(kind)]; made = pool.map(answered, [(r, m, kind, share, size, 1000 + k, tries) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1); c, seen = np.zeros(2), []
        for k in range(tries):
            y, rng = np.delete(x, k, 0), np.random.default_rng((A.SEED, k)); real = np.concatenate([v[k][0] for v in made], 1)
            for i, v in enumerate(made):
                if v[k][1] is not None: y[:, :, rows.of == i] += v[k][1][rng.integers(0, A.OTHERS, A.MOVES - 1)]
            *hit, d = verdict(kind, rows.tables(real, kind), rows.tables(y, kind)); c += hit; seen.append((d["x"], d["now"], d["then"], (d["high"] - d["low"]) / 2))
        print(f"  {kind:7s}{share:.0%} of listeners {'fall silent' if kind == 'silent' else f'change by {size} dB':16s}{c[0] / tries:4.0%} | {c[1] / tries:4.0%} | " + ", ".join(f"{v:+.3f}" for v in np.mean(seen, 0)), flush=True)


def one_row(r, a, i, clicks, kind):
    """(sum, cases) of one row at one moment, as steady in answer.py has them"""
    s = n = 0; z = a + r.long[i]
    for g, m in r.listeners(clicks, a, i):
        x = float(r.silence(clicks, g, m, a, z) > 0) if kind == "silent" else abs(r.level(clicks, g, z + A.WAIT) - r.level(clicks, g, a - A.LOUD))
        if np.isfinite(x): s += x; n += 1
    return s, n


def again(job):
    """The coda alone. What every move sees more on the changed clicks, each at its own place, and which ten of the moves the gate takes. Only rows with an answer in the clicks that they use are counted again"""
    r, moves, kind, share, size, seed, tries = job; at = (r.first + moves[:, None]) % r.end; low, high = at - A.BEFORE, at + r.long + A.AFTER + A.LONG + 1; fits = np.stack([r.starts(m, 0)[1] for m in moves]); base = np.stack([pairs(r.steady(m), kind) for m in moves]); out = []
    for k in range(tries):
        rng = np.random.default_rng((seed, k)); c, spans = r.planted(moves[k], kind, share, size, rng); real = pairs(r.steady(moves[k], False, c), kind).sum(0); j = rng.integers(0, len(moves) - 1, A.OTHERS); more = np.zeros((len(moves), 2))
        for q, i in zip(*np.nonzero(fits & ((low[..., None] <= spans[:, 1]) & (high[..., None] >= spans[:, 0])).any(-1))): more[q] += np.subtract(one_row(r, at[q, i], i, c, kind), base[q, i])
        out.append((real, more if len(spans) else None, j + (j >= k)))
    return base.sum(1), out


def recount(data, moves, pool, tries, kinds=KINDS):
    group = A.encounters(data); print(f"Moved moments only. Answers planted as in the gate, {tries} tries each. The gate: what ten other moves see more is given to the other moves at random. Direct: every move is counted again on the changed clicks")
    for kind, share, size in PLANTS[1::2]:
        if kind not in kinds: continue
        got = pool.map(again, [(r, m, kind, share, size, 1000 + k, tries) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1); null = np.zeros((A.MOVES, max(group) + 1, 2)); found = {"gate": [], "direct": []}
        for (base, _), e in zip(got, group): null[:, e] += base
        for k in range(tries):
            real, other, rng = np.zeros(null.shape[1:]), {w: np.delete(null, k, 0) for w in found}, np.random.default_rng((A.SEED, k))
            for (_, out), e in zip(got, group):
                x, more, ten = out[k]; real[e] += x
                if more is not None: other["gate"][:, e] += more[ten][rng.integers(0, A.OTHERS, A.MOVES - 1)]; other["direct"][:, e] += np.delete(more, k, 0)
            for w in found: j = A.judge(real, other[w]); found[w].append((j["x"], j["sd"], (j["high"] - j["low"]) / 2, j["p"] > 0.05 and max(-j["low"], j["high"]) <= A.LIMIT[kind], 4 * j["p"] <= 0.05))
        v = {w: np.array(x, float) for w, x in found.items()}; print(f"  {kind}, {share:.0%} of listeners")
        for w, x in v.items(): print(f"    {w:7s}measured {x[:, 0].mean():+.4f}, spread of the moves {x[:, 1].mean():.4f}, half the interval {x[:, 2].mean():.4f} | no change larger than the limit {x[:, 3].mean():.1%} | corrected p .05 or less {x[:, 4].mean():.1%}")
        for i, words in ((3, "no change"), (4, "corrected p .05 or less")): g, d = v["gate"][:, i] > 0, v["direct"][:, i] > 0; print(f"    {words}: by the gate alone {(g & ~d).sum()}, by the direct count alone {(d & ~g).sum()}, by both {(g & d).sum()}", flush=True)


def line(data, pool, rehearsal):
    for r in data: r.sealed = rehearsal
    moves = A.draw(data, rehearsal); true, rest = ([m[:1] for m in moves], [m[1:] for m in moves]) if rehearsal else ([np.zeros(1) for _ in moves], moves); rows = Rows(data)
    real, null = (np.concatenate(pool.map(counted, list(zip(data, m)), chunksize=1), 3) for m in (true, rest)); print("REHEARSAL: one of the moves in place of the true moments. Nothing here is about codas\n" if rehearsal else "The true moments\n")
    print("No vote. The same rows at the coda and in the closest look before it that counts for each")
    for x, y, kind in zip(real, null, KINDS):
        a, b = rows.tables(x[0], kind), rows.tables(y, kind); d = more_than_before((a[4], b[4]), (a[5], b[5])); print(f"  {kind}: {d['n']:.0f} cases at the coda {d['now']:+.4f}, {d['n_then']:.0f} before it {d['then']:+.4f}, {d['e']} encounters. At the coda more by {d['x']:+.4f} (95% {d['low']:+.4f} to {d['high']:+.4f}), p {d['p']:.3f}")
        for words, where in (("with another one close before", rows.close), ("without", ~rows.close)): j = A.judge(rows.add(x[0, 0], where), rows.add(y[:, 0], where)); print(f"    all rows {words}, at the coda: {j['n']:.0f} cases {j['x']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f})")


def main():
    steps = "shared", "planted", "recount", "rehearse", "score"
    if len(sys.argv) < 3 or sys.argv[1] not in steps: print(__doc__); return
    if sys.argv[1] == "score" and datetime.datetime.now(datetime.timezone.utc) < A.CRITICS: raise SystemExit(f"Not before {A.CRITICS:%d %B %Y, %H:%M} UTC: see plan.md")
    data = A.load(pathlib.Path(sys.argv[2])); tries = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    with multiprocessing.Pool(A.JOBS) as pool:
        if sys.argv[1] in ("rehearse", "score"): line(data, pool, sys.argv[1] == "rehearse")
        else:
            moves = A.draw(data, True)
            if sys.argv[1] == "shared": shared(data, moves, pool)
            elif sys.argv[1] == "planted": planted(data, moves, pool, tries)
            else: recount(data, moves, pool, tries, sys.argv[4:] or KINDS)


if __name__ == "__main__": main()
