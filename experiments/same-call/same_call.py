"""Does a listener move alike after hearing alike codas? The question and the rules are in plan.md.

  same_call.py D --who         codas and exchanges that qualify, nothing compared
  same_call.py D --calibrate   false alarms on wrong clocks and power on planted responses, never the real pairing
  same_call.py D --score       the score, the control before the coda, the forecast and the other checks
  same_call.py D --follow-up   the addendum: a tag without a wearer label, and the second listeners
  same_call.py --self-check    needs no data

D holds the S19A table and the S06 movement files named in inputs.sha256.
Append --cut-past to cap the centred acceleration averages used in the past at
the forecast time. Without this flag the original score is reproduced.
"""
import csv
import sys
import tempfile
from collections import namedtuple
from functools import cache
from pathlib import Path

import numpy as np
from scipy.io import loadmat, savemat

TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PAUSE, LEAST = 60.0, 5             # seconds that end an exchange, heard codas an exchange needs
SPAN, JUST = 5.0, 3.0              # seconds in a window of movement, seconds that show the current state
SCALE, PULL = 0.1, 10.0            # rhythm scale in s, codas' worth of pull towards "no effect" in the forecast
LARGEST = "2015-03-02"             # the date with 41% of the codas
UNLABELLED = "sw133b"              # none of its rows says whether the wearer called
MOVES = ["vertical speed", "nose up", "belly down", "activity", "turn"]
LEVELS = [0, 3, 4, 5]              # columns of a window that are measures by themselves
DATES = {"061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31", "091": "2015-04-01",
         "097": "2015-04-07", "100": "2015-04-10", "103": "2016-04-12", "106": "2014-04-16", "114": "2014-04-24",
         "115": "2016-04-24", "119": "2014-04-29", "133": "2016-05-12", "134": "2016-05-13"}

Codas = namedtuple("Codas", "date whale exchange gaps start kind")      # one entry per scored coda


@cache
def read_table(path):
    """Codas of each tag in time order. A row starting within 10 ms of the one before is a repeat."""
    tags = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            gaps = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
            own = r["Whale"] == "1" or r["Focal"] == "1.0"
            tags.setdefault(r["Tag"], []).append((float(r["TsTo"]), own, gaps, r["guy_coda_type"], r["Name"]))
    out = {}
    for tag, rows in tags.items():
        rows.sort(key=lambda r: r[0])
        rows = [r for i, r in enumerate(rows) if i == 0 or r[0] - rows[i - 1][0] >= .010]
        start, own, gaps, kind, name = (np.array(v) for v in zip(*rows))
        out[tag] = {"start": start, "end": start + gaps.sum(1), "own": own, "gaps": gaps, "kind": kind,
                    "whale": name[0], "exchange": np.r_[0, np.cumsum(np.diff(start) > PAUSE)]}
    return out


@cache
class Record:
    """Movement of one wearer. Running sums give the average over any window."""

    def __init__(self, path, cut_past=False):
        m = loadmat(path, squeeze_me=True, variable_names=["p", "fs", "pitch", "roll", "head", "A"])
        self.fs, self.depth = float(m["fs"]), np.asarray(m["p"], float)
        pitch, roll, head, a = (np.asarray(m[k], float) for k in ("pitch", "roll", "head", "A"))
        flat = np.ones(int(2 * self.fs) + 1) / (int(2 * self.fs) + 1)
        jolt = sum((a[:, k] - np.convolve(a[:, k], flat, "same")) ** 2 for k in range(3))
        x = np.column_stack([np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch),
                             np.cos(pitch) * np.cos(roll), jolt])
        self.acceleration = a if cut_past else None
        if cut_past:
            # Future gaps in acceleration must not make an earlier predictor unavailable.
            self.bad_activity = np.r_[0, np.cumsum(~np.isfinite(jolt))]
            x[~np.isfinite(jolt), 4] = 0
        good = np.isfinite(x).all(1) & np.isfinite(self.depth)
        self.bad = np.r_[0, np.cumsum(~good)]
        self.sums = np.vstack([np.zeros(5), np.cumsum(np.where(good[:, None], x, 0), 0)])
        self.until = (np.flatnonzero(self.depth > 5)[-1] + 1) / self.fs      # later the tag may be floating free

    def past_activity(self, i, j):
        """Sum the original activity up to the first mean that reaches sample j.
        Recompute the remainder from samples strictly before j, shortening the divisor too."""
        width = int(2 * self.fs) + 1
        left, right = width // 2, (width - 1) // 2  # 'same' takes 13 earlier and 12 later samples at 12.5 Hz
        stop = np.maximum(i, j - right)
        earlier = self.sums[stop, 4] - self.sums[i, 4]
        # At sample j-d the shortened mean uses d+left samples ending at j-1.
        distance = np.arange(1, width)
        index = j[:, None] - distance
        raw = np.where((index >= 0)[:, :, None], self.acceleration[np.maximum(index, 0)], 0)
        means = np.cumsum(raw, axis=1)[:, left:] / distance[None, left:, None]
        jolts = np.sum((raw[:, :right] - means) ** 2, axis=2)
        tail = np.where(index[:, :right] >= i[:, None], jolts, 0).sum(1)
        return earlier + tail, stop

    def window(self, a, b, cap=False):
        """Vertical speed, pointing direction (3), belly down and log activity in [a, b). nan where not covered."""
        n = len(self.depth)
        i, j = (np.floor(v * self.fs).astype(int) for v in (a, b))
        ok = (i >= 0) & (j <= n) & (b <= self.until)
        i, j = np.where(ok, i, 0), np.where(ok, j, 1)
        second = np.arange(int(self.fs))
        rim = [np.median(self.depth[np.clip(k, 0, n - 1)], 1) for k in (i[:, None] + second, j[:, None] - 1 - second)]
        total = self.sums[j] - self.sums[i]
        if self.acceleration is not None:
            stop = j
            if cap:
                total[:, 4], stop = self.past_activity(i, j)
            ok &= (self.bad_activity[stop] == self.bad_activity[i]) & np.isfinite(total[:, 4])
        m = total / (j - i)[:, None]
        out = np.column_stack([(rim[1] - rim[0]) / (b - a - 1), m[:, :4], np.log10(np.maximum(m[:, 4], 1e-12)) / 2])
        out[~ok | (self.bad[j] > self.bad[i])] = np.nan
        return out


def moves(w, before):
    """The five measures of a window. The last is the angle from the window before it."""
    u, v = w[:, 1:4], before[:, 1:4]
    cos = (u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9)
    return np.column_stack([w[:, LEVELS], np.arccos(np.clip(cos, -1, 1))])


def around(rec, t, k, span, shift):
    """Change of movement and the listener's own past, for a forecast made at the last click of codas k
    and, as a control, one window before their first click."""
    first = t["start"][np.searchsorted(t["exchange"], t["exchange"][k])]
    calls = [np.sort(t["end"][t["own"] == own]) for own in (True, False)]

    def view(said):
        at = said + shift
        # The far window ends at least five seconds before the forecast.
        far = rec.window(at - 2 * span, at - span)
        near = rec.window(at - span, at, cap=True)
        then = rec.window(at, at + span)
        then, near = moves(then, near), moves(near, far)
        now, far = rec.window(at - JUST, at, cap=True)[:, LEVELS], far[:, LEVELS]
        heard = [np.log1p(np.searchsorted(v, said) - np.searchsorted(v, said - 60)) for v in calls]
        depth = rec.depth[np.clip(np.floor(at * rec.fs).astype(int), 0, len(rec.depth) - 1)]
        past = [now, near, far, np.log1p(np.maximum(depth, 0)), *heard, np.log1p(np.maximum(said - first, 0))]
        return then - np.pad(now, ((0, 0), (0, 1))), np.column_stack(past)
    return {"after": view(t["end"][k]), "before": view(t["start"][k] - span)}


def gather(root, span=SPAN, own=False, rank=0, shift=0.0, skip=None, cut_past=False):
    """Scored codas of one tag per date: the one with most of them, or the next ones by rank."""
    dates = {}
    for tag, t in read_table(root / TABLE).items():
        rec = Record(next((root / "S06").glob(f"sw??_{tag[2:]}prh*.mat")), cut_past)
        k = np.flatnonzero(t["own"] == own)
        if not len(k) or tag == skip:
            continue
        both = around(rec, t, k, span, shift)
        ok = np.isfinite(np.column_stack([v for pair in both.values() for v in pair])).all(1)
        ex = t["exchange"][k]
        ok &= np.bincount(ex[ok], minlength=ex.max() + 1)[ex] >= LEAST
        if ok.any():
            dates.setdefault(DATES[tag[2:5]], []).append(
                {"tag": tag, "row": k[ok], "table": t, "spare": rec.until - span - t["end"][k[ok]].max(), **{q: [v[ok] for v in pair] for q, pair in both.items()}})
    out = {}
    for d, tags in sorted(dates.items()):
        tags.sort(key=lambda v: (-len(v["row"]), v["tag"]))
        if len(tags) > rank:
            out[d] = tags[rank]
    return out


def stack(data):
    def join(f):
        return np.concatenate([f(date, d) for date, d in data.items()])
    ex = np.unique(join(lambda date, d: 1000 * list(data).index(date) + d["table"]["exchange"][d["row"]]), return_inverse=True)[1]
    gaps, start, kind = (join(lambda date, d, q=q: d["table"][q][d["row"]]) for q in ("gaps", "start", "kind"))
    return Codas(join(lambda date, d: [date] * len(d["row"])), join(lambda date, d: [d["table"]["whale"]] * len(d["row"])),
                 ex, gaps, start, kind)


def keep(c, m):
    part = Codas(*(v[m] for v in c))
    return part._replace(exchange=np.unique(part.exchange, return_inverse=True)[1])


def surprise(y, x, whale):
    """Movement of each listener minus a ridge forecast from its own past, fitted on the other listeners.
    In units of the leftover spread on those others, limited to four."""
    out, names = np.zeros_like(y), np.unique(whale)
    share = 1 / np.array([(whale == q).sum() for q in whale])
    for q in names:
        tr = whale != q
        w, k = share[tr] / share[tr].sum(), len(names) - 1
        mx, my = w @ x[tr], w @ y[tr]
        sx = np.sqrt(w @ (x[tr] - mx) ** 2) + 1e-9
        z = (x[tr] - mx) / sx
        b = np.linalg.solve(k * z.T @ (z * w[:, None]) + np.eye(z.shape[1]), k * z.T @ ((y[tr] - my) * w[:, None]))
        spread = np.sqrt(w @ (y[tr] - my - z @ b) ** 2) + 1e-9
        out[~tr] = np.clip((y[~tr] - my - (x[~tr] - mx) / sx @ b) / spread, -4, 4)
    return out


def views(data):
    """What to forecast and the listener's own past, after the coda and before it."""
    return [[np.concatenate([d[view][q] for d in data.values()]) for q in (0, 1)] for view in ("after", "before")]


def both(data, whale):
    return [surprise(y, x, whale) for y, x in views(data)]


def centred(v, ex):
    return v - np.array([np.bincount(ex, c) for c in v.T]).T[ex] / np.bincount(ex)[ex][:, None]


def steady(v, c):
    """Values without each exchange's mean and straight-line drift in time."""
    ex, t = c.exchange, centred(c.start[:, None], c.exchange)[:, 0]
    v = centred(v, ex)
    slope = np.array([np.bincount(ex, t * q) for q in v.T]) / (np.bincount(ex, t * t) + 1e-9)
    return v - t[:, None] * slope.T[ex]


def likeness(gaps):
    return np.exp(-((gaps[:, None] - gaps[None]) ** 2).sum(2) / (2 * SCALE ** 2))


def pairs(c, within=False):
    """Likeness of two codas beyond what their exchanges have on average, for pairs heard by different whales.
    With `within`, for pairs from one exchange. Every listener, or exchange, weighs the same."""
    group = c.exchange if within else np.unique(c.whale, return_inverse=True)[1]
    same, n = group[:, None] == group, 1 / np.sqrt(np.bincount(group)[group])
    return centred(centred(likeness(c.gaps), c.exchange).T, c.exchange) * (same if within else ~same) * n[:, None] * n


def rotations(ex, draws, rng):
    """Row numbers that turn every exchange's movement by a random step against its codas, zero included."""
    idx = np.empty((len(ex), draws), int)
    for q in range(ex.max() + 1):
        m = np.flatnonzero(ex == q)
        idx[m] = m[(np.arange(len(m))[:, None] + rng.integers(len(m), size=draws)) % len(m)]
    return idx


def align(k, e, idx):
    """Sum over pairs of likeness times agreement in movement, for each rotation and measure."""
    u = e[idx]
    return (u * (k @ u.reshape(len(e), -1)).reshape(u.shape)).sum(0)


def tail(real, null):
    return (1 + (null >= real - 1e-9).sum(0)) / (1 + len(null))


def test(k, after, before, c, draws, rng, step=250):
    """z of the real pairing against rotations. p for the largest of the five after the coda and before it,
    for each measure alone, and for its excess after the coda over before it."""
    e = steady(np.hstack([after, before]), c)
    null = np.concatenate([align(k, e, rotations(c.exchange, min(step, draws - i), rng)) for i in range(0, draws, step)])
    mu, sd = null.mean(0), null.std(0)
    z, zn = (align(k, e, np.arange(len(e))[:, None])[0] - mu) / sd, (null - mu) / sd
    return {"z": z[:5], "z before": z[5:], "p": tail(z[:5].max(), zn[:, :5].max(1)),
            "p before": tail(z[5:].max(), zn[:, 5:].max(1)), "p each": tail(z[:5], zn[:, :5]),
            "p excess": tail(z[:5] - z[5:], zn[:, :5] - zn[:, 5:])}


def rule(after, before, c, draws, rng):
    """The primary score, the same without the largest date, and the three conditions of plan.md."""
    r, m = test(pairs(c), after, before, c, draws, rng), c.date != LARGEST
    rest = keep(c, m)
    r["rest"] = test(pairs(rest), after[m], before[m], rest, draws, rng)
    top = int(r["z"].argmax())
    r["holds"] = [r["p"] <= .01, r["p excess"][top] <= .05, r["rest"]["p each"][top] <= .05]
    r["verdict"] = "supported" if all(r["holds"]) else "not supported" if r["p"] > .05 else "inconclusive"
    return r


def forecast(e, c, draws, rng, dates=None):
    """Share of the error saved on each date by the coda that was heard, learned from the other listeners,
    against codas heard at other moments of the same exchanges. The first column is real, the others are rotations."""
    k, saved = likeness(c.gaps), []
    u = e[np.column_stack([np.arange(len(e)), rotations(c.exchange, draws, rng)])]
    for d in dates or np.unique(c.date):
        te = c.date == d
        tr = c.whale != c.whale[te][0]
        q = k[np.ix_(te, tr)]
        miss = ((u[te] - np.tensordot(q, u[tr], 1) / (q.sum(1) + PULL)[:, None, None]) ** 2).mean(0)
        saved.append(1 - miss / miss[1:].mean(0))
    return np.array(saved)


def response(t, sign, rng, lasting):
    """Average, over any window, of a push whose direction is set by the kind of each heard coda.
    It starts 1 s after the coda. A lasting push goes on for 20 s and adds to others.
    Otherwise the next coda replaces it, or it ends after 30 s."""
    o = np.argsort(t["end"][~t["own"]])
    end, kind = t["end"][~t["own"]][o] + 1, t["kind"][~t["own"]][o]
    value = np.array([sign.setdefault(q, rng.choice([-1., 1.])) for q in kind])
    stop = end + 20 if lasting else np.minimum(np.r_[end[1:], np.inf], end + 30)
    knot, turn = np.r_[end, stop], np.r_[value, -value]
    o = np.argsort(knot, kind="stable")
    knot, level = knot[o], np.cumsum(turn[o])
    area = np.r_[0, np.cumsum(level[:-1] * np.diff(knot))]

    def upto(at):
        i = np.searchsorted(knot, at, "right") - 1
        return np.where(i < 0, 0, area[i] + level[i] * (at - knot[i]))
    return lambda a, b: (upto(b) - upto(a)) / (b - a)


def planted(data, c, measure, size, lasting, rng, span=SPAN):
    """Movement turned by a random non-zero step within each exchange, then pushed by the codas in their real order."""
    idx = np.arange(len(c.exchange))
    for q in range(c.exchange.max() + 1):
        m = np.flatnonzero(c.exchange == q)
        idx[m] = np.roll(m, rng.integers(1, len(m)))
    out, sign = [], {}
    for view, (y, x) in zip(("after", "before"), views(data)):
        y, x, i = y[idx], x[idx], 0
        for d in data.values():
            t, w = d["table"], slice(i, i + len(d["row"]))
            at = t["end"][d["row"]] if view == "after" else t["start"][d["row"]] - span
            push = response(t, sign, rng, lasting)
            now = push(at - JUST, at)
            y[w, measure] += size * (push(at, at + span) - now)
            for column, v in ((0, now), (4, push(at - span, at)), (9, push(at - 2 * span, at - span))):
                x[w, column + measure] += size * v
            i = w.stop
        out.append((y, x))
    return out


def transfer(y, x, c, k, strict):
    """Belly-down change of the second listeners, and the change expected from the first listeners on other dates.
    If strict, nothing the second listeners did and nothing from the date in question enters the expectation."""
    def leftover(m):
        v = np.zeros(len(m))
        v[m] = steady(surprise(y[m], x[m], c.whale[m])[:, [2]], keep(c, m))[:, 0]
        return v
    day, _, late = np.char.partition(c.date, " ").T
    joint, out = leftover(np.ones(len(day), bool)), []
    for s in np.unique(c.date[late != ""]):
        me = c.date == s
        source = (late == "") & (day != day[me][0]) & (c.whale != c.whale[me][0])
        real, known = (leftover(source | me), leftover(source)) if strict else (joint, joint)
        out.append((real[me], k[np.ix_(me, source)] @ known[source]))
    return [np.concatenate(v) for v in zip(*out)]


def second_tag(data, tags):
    """Heard codas that another whale's tag recorded too, and how many of those it credits to its own wearer."""
    seen, theirs = 0, 0
    for date, d in data.items():
        t, credit = d["table"], {}
        for tag, o in tags.items():
            if DATES[tag[2:5]] == date and tag != d["tag"]:
                i, j = np.nonzero(np.abs(t["gaps"][:, None] - o["gaps"]).max(2) < .002)
                ahead = o["start"][j] - t["start"][i]
                near = np.abs(ahead[:, None] - ahead) < 1
                if len(i) and near.sum(1).max() >= 5:         # the clock offset that most equal rhythms share
                    best = near[near.sum(1).argmax()]
                    credit.update(zip(i[best], o["own"][j[best]]))
        named = [credit[k] for k in d["row"] if k in credit]
        seen, theirs = seen + len(named), theirs + sum(named)
    return seen, theirs


def who(root, *, cut_past=False):
    for name, how in (("one listener per date", {}), ("the second listener", {"rank": 1}), ("the wearer's own codas", {"own": True})):
        data = gather(root, cut_past=cut_past, **how)
        c = stack(data)
        print(f"{name}: {len(c.date)} codas, {c.exchange.max() + 1} exchanges, {len(data)} dates, {len(set(c.whale))} whales")
        if "own" not in how:
            print("  {} of the codas are on another tag too, which credits {} to its own wearer".format(*second_tag(data, read_table(root / TABLE))))
        for date, d in data.items():
            m = c.date == date
            kind, n = np.unique(c.kind[m], return_counts=True)
            print(f"  {date} {d['tag']} {d['table']['whale']}: {m.sum()} codas, {len(set(c.exchange[m]))} exchanges,",
                  ", ".join(f"{kind[i]} {n[i]}" for i in np.argsort(-n, kind="stable")[:4]) + ".",
                  f"Tag last below 5 m {d['spare'] / 60:.1f} min after the last window")


def calibrate(root, reps=50, draws=1000, *, cut_past=False):
    rng = np.random.default_rng(1)

    def show(name, rs):
        p, holds = np.array([r["p"] for r in rs]), np.array([r["holds"] for r in rs])
        print(f"{name:36} p<=.05 {np.mean(p <= .05):.2f}  p<=.01 {np.mean(p <= .01):.2f}  supported {holds.all(1).mean():.2f}", flush=True)
    wrong = []
    for minutes in (m for m in range(-60, 61, 3) if abs(m) >= 6):
        data = gather(root, cut_past=cut_past, shift=60.0 * minutes)
        c = stack(data)
        wrong.append(rule(*both(data, c.whale), c, draws, rng))
    show(f"{len(wrong)} wrong clocks", wrong)
    data = gather(root, cut_past=cut_past)
    c = stack(data)
    for lasting in (False, True):
        for measure, sizes in ((0, (.05, .1)), (1, (.05, .1)), (2, (.1, .2)), (3, (.1, .2))):
            for size in sizes:
                show(f"{'lasting' if lasting else 'replaced'} push, {MOVES[measure]} {size}",
                     [rule(*(surprise(*v, c.whale) for v in planted(data, c, measure, size, lasting, rng)), c, draws, rng)
                      for _ in range(reps)])


def line(name, values, form="{:15.2f}"):
    print(f"  {name:30}" + "".join(form.format(v) for v in values), flush=True)


def kinds(after, c):
    print("Kinds heard at least 5 times on at least 3 dates: movement against the rest of the exchange, mean of dates (dates above zero)")
    e = steady(after, c)
    for q in np.unique(c.kind):
        v = np.array([e[m].mean(0) for d in np.unique(c.date) if (m := (c.kind == q) & (c.date == d)).sum() >= 5])
        if len(v) >= 3:
            line(f"{q}, {len(v)} dates", [f"{a:.2f} ({b})" for a, b in zip(v.mean(0), (v > 0).sum(0))], "{:>15}")


def without_one_date(after, before, c, rng):
    print("After the coda, without one date")
    for d in np.unique(c.date):
        m = c.date != d
        q = test(pairs(keep(c, m)), after[m], before[m], keep(c, m), 4000, rng)
        line(f"{d}  p {q['p']:.3f}", q["z"])


def score(root, draws=20000, *, cut_past=False):
    rng = np.random.default_rng(2)
    data = gather(root, cut_past=cut_past)
    c = stack(data)
    after, before = both(data, c.whale)
    r = rule(after, before, c, draws, rng)
    print(f"{len(c.date)} codas, {c.exchange.max() + 1} exchanges, {len(data)} dates, {len(set(c.whale))} listeners")
    line("z against rotations", MOVES, "{:>15}")
    line("after the coda", r["z"])
    line("  p alone", r["p each"], "{:15.3f}")
    line("before the coda", r["z before"])
    line("  p of the excess after", r["p excess"], "{:15.3f}")
    line(f"after, without {LARGEST}", r["rest"]["z"])
    print(f"p for the largest of five: {r['p']:.4f} after, {r['p before']:.4f} before, {r['rest']['p']:.4f} after without {LARGEST}")
    print(f"conditions 1 to 3: {[bool(v) for v in r['holds']]}. Verdict: {r['verdict']}")

    without_one_date(after, before, c, rng)
    saved = forecast(after, c, 2000, rng)
    print("Forecast for each date from other listeners: % of error saved by the coda heard, against swapped codas")
    for d, v in zip(data, 100 * saved[:, 0]):
        line(f"{d}  {(c.date == d).sum()} codas", v)
    line("mean of dates", 100 * saved[:, 0].mean(0))
    line("  p against swapped codas", tail(saved[:, 0].mean(0), saved[:, 1:].mean(0)), "{:15.3f}")
    line("  dates above zero", (saved[:, 0] > 0).sum(0), "{:15d}")

    kinds(after, c)
    print("Other checks, none of them decides")
    for name, how in (("10 s windows", {"span": 10.}), ("20 s windows", {"span": 20.}), ("30 s windows", {"span": 30.}),
                      ("second listener", {"rank": 1}), ("the wearer's own codas", {"own": True}), ("pairs in one exchange", {})):
        data = gather(root, cut_past=cut_past, **how)
        c = stack(data)
        q = test(pairs(c, within=not how), *both(data, c.whale), c, draws, rng)
        line(f"{name}, {len(c.date)}", q["z"])
        line("  before the coda", q["z before"])
        print(f"    {len(data)} dates, p {q['p']:.3f} after, {q['p before']:.3f} before")


def follow_up(root, draws=20000, reps=200, *, cut_past=False):
    rng = np.random.default_rng(3)
    print("Forecast from other listeners, mean of dates: % of error saved, and p")
    line("", MOVES, "{:>15}")

    def saved(name, v):
        v = v.mean(0)
        line(name, 100 * v[0])
        line("  p", tail(v[0], v[1:]), "{:15.3f}")
    data = gather(root, cut_past=cut_past)
    c = stack(data)
    after, before = both(data, c.whale)
    saved("after the coda", forecast(after, c, 2000, rng))
    saved("before the coda", forecast(before, c, 2000, rng))
    saved("after, means and drift removed", forecast(steady(after, c), c, 2000, rng))
    (y, x), rows = views(data)[0], []
    for d, v in data.items():
        e, others = after.copy(), c.whale != v["table"]["whale"]
        e[others] = surprise(y[others], x[others], c.whale[others])
        rows += list(forecast(e, c, 2000, np.random.default_rng(4), [d]))
    saved("after, fitted without the date", np.array(rows))
    least = []
    for minutes in (m for m in range(-60, 61, 3) if abs(m) >= 6):
        data = gather(root, cut_past=cut_past, shift=60.0 * minutes)
        c = stack(data)
        v = forecast(both(data, c.whale)[0], c, 2000, rng).mean(0)
        least.append(tail(v[0], v[1:]).min())
    print(f"  smallest p of five on {len(least)} shifted clocks: {np.sum(np.array(least) <= .002)} at or below .002")

    print(f"Without {UNLABELLED}, the rule of plan.md")
    line("z after the coda", MOVES, "{:>15}")
    for span in (5., 10., 20., 30.):
        data = gather(root, cut_past=cut_past, span=span, skip=UNLABELLED)
        c = stack(data)
        after, before = both(data, c.whale)
        r = rule(after, before, c, draws, rng)
        line(f"{span:.0f} s windows, {len(c.date)} codas", r["z"])
        line(f"  without {LARGEST}", r["rest"]["z"])
        print(f"    p {r['p']:.4f} after, {r['p before']:.4f} before, conditions {[bool(v) for v in r['holds']]}")
        if span == SPAN:
            without_one_date(after, before, c, np.random.default_rng(5))

    print("Own past learned from every tag, the same codas scored")
    for skip in (None, UNLABELLED):
        data = {d + late: v for rank, late in enumerate(("", " second", " third")) for d, v in gather(root, cut_past=cut_past, rank=rank, skip=skip).items()}
        c = stack(data)
        first = np.char.find(c.date, " ") < 0
        r = rule(*(e[first] for e in both(data, c.whale)), keep(c, first), draws, rng)
        line(f"{len(data)} tags, {len(set(c.whale))} whales", r["z"])
        print(f"    {f'without {skip}, ' if skip else ''}p {r['p']:.4f} after, {r['p before']:.4f} before, conditions {[bool(v) for v in r['holds']]}")

    print("The second listeners")
    data = gather(root, cut_past=cut_past, rank=1, skip=UNLABELLED)
    c = stack(data)
    kinds(both(data, c.whale)[0], c)
    print("Belly down: the second listeners against the pattern of the first listeners on other dates")
    for span in (10., 5., 20.):
        data = {d + late: v for rank, late in enumerate(("", " second")) for d, v in gather(root, cut_past=cut_past, span=span, rank=rank, skip=UNLABELLED).items()}
        c = stack(data)
        late = np.char.find(c.date, " ") > 0
        group = np.unique(c.date, return_inverse=True)[1]
        n = 1 / np.sqrt(np.bincount(group)[group])
        k = centred(centred(likeness(c.gaps), c.exchange).T, c.exchange) * n[:, None] * n

        def match(y, x, strict, draws):
            real, known = transfer(y, x, c, k, strict)
            idx = np.column_stack([np.arange(late.sum()), rotations(keep(c, late).exchange, draws, rng)])
            a = (real[idx] * known[:, None]).sum(0)
            return (a[0] - a[1:].mean()) / a[1:].std(), tail(a[0], a[1:])
        print(f"  {span:.0f} s windows, {late.sum()} codas, {len(set(c.date[late]))} dates")
        for name, strict in (("as frozen", False), ("fitted without them", True)):
            power = [np.mean([match(*planted(data, c, 2, size, True, rng, span)[0], strict, 1000)[1] <= .05 for _ in range(reps)])
                     for size in (.1, .2)]
            after, before = (match(*v, strict, draws) for v in views(data))
            print(f"    {name:20} after z {after[0]:.2f} p {after[1]:.3f}, before z {before[0]:.2f} p {before[1]:.3f};",
                  f"a lasting push of 0.1 is seen in {power[0]:.0%} of tries, 0.2 in {power[1]:.0%}")


def check_past(folder, fs):
    """Only the outcome may change when acceleration changes from the forecast on."""
    rng = np.random.default_rng(1079)
    a = rng.normal(size=(900, 3))
    t = {"start": np.array([32.13]), "end": np.array([33.38]), "exchange": np.array([0]), "own": np.array([False])}
    stationary = {"fs": fs, "p": np.full(len(a), 10.), **{k: np.zeros(len(a)) for k in ("pitch", "roll", "head")}}

    def read(name, raw, cut):
        path = Path(folder) / f"{fs}-{view}-{name}.mat"
        savemat(path, {**stationary, "A": raw})
        return around(Record(path, cut), t, np.array([0]), SPAN, 0.)[view]

    for view, u in (("after", t["end"][0]), ("before", t["start"][0] - SPAN)):
        j = int(np.floor(fs * u))
        y, x = read("original", a, True)
        altered = a.copy()
        altered[j:j + 3] += 25.
        changed, past = read("altered", altered, True)
        np.testing.assert_array_equal(x, past)
        assert not np.isclose(y[0, 3], changed[0, 3])
        assert not np.allclose(read("uncut", a, False)[1], read("uncut-altered", altered, False)[1])
        altered[j] = np.nan
        np.testing.assert_array_equal(x, read("missing", altered, True)[1])

        width = int(2 * fs) + 1
        for seconds, column in ((JUST, 3), (SPAN, 7)):
            energy = []
            for k in range(int(np.floor(fs * (u - seconds))), j):
                left = k - width // 2
                mean = a[left:min(left + width, j)].mean(0)
                energy.append(np.sum((a[k] - mean) ** 2))
            np.testing.assert_allclose(x[0, column], np.log10(np.mean(energy)) / 2, atol=1e-12)


def self_check():
    rng = np.random.default_rng(0)
    t = {"end": np.array([10., 14., 50.]), "own": np.zeros(3, bool), "kind": np.array(["a", "b", "a"])}
    at = np.arange(0, 120, .001)
    for lasting, stops in ((False, (15, 45, 81)), (True, (31, 35, 71))):
        value = sum(v * ((at >= a) & (at < b)) for v, a, b in zip((1, -1, 1), (11, 15, 51), stops))
        push = response(t, {"a": 1., "b": -1.}, rng, lasting)
        for a, b in ((0, 12), (12, 22), (30, 60), (70, 119)):
            assert abs(push(np.array([a]), np.array([b]))[0] - value[(at >= a) & (at < b)].mean()) < 1e-3
    with tempfile.TemporaryDirectory() as d:
        for fs in (10., 12.5):
            check_past(d, fs)
        n = 6000
        savemat(f"{d}/x.mat", {"p": 10 + .05 * np.arange(n), "fs": 10., "pitch": np.full(n, -.3), "roll": np.full(n, .2),
                               "head": np.full(n, 1.), "A": rng.normal(size=(n, 3))})
        w = Record(f"{d}/x.mat").window(np.array([100., 590., 598.]), np.array([105., 600., 603.]))
    assert np.allclose(w[:2, [0, 3, 4]], [.5, np.sin(-.3), np.cos(.3) * np.cos(.2)], atol=.01) and np.isnan(w[2]).all()
    ex, kind = np.repeat(np.arange(12), 25), rng.integers(2, size=300)
    c = Codas(*[np.array(["a", "b", "c", "d"])[ex // 3]] * 2, ex, np.where(kind, .5, .1)[:, None] * np.ones((1, 4)),
              np.tile(5. * np.arange(25), 12), kind)
    noise = rng.normal(size=(300, 5))
    ps = [test(pairs(c), noise + extra, noise, c, 1000, rng)["p"] for extra in (0, .8 * kind[:, None], c.start[:, None] / 5)]
    assert ps[1] < .01 < min(ps[0], ps[2]), ps
    assert (ex[rotations(ex, 9, rng)] == ex[:, None]).all()
    c, x = c._replace(date=np.where(ex < 9, c.date, "a second")), rng.normal(size=(300, 6))
    moved = noise + (ex >= 9)[:, None] * rng.normal(size=(300, 5))
    fixed = [np.allclose(*(transfer(y, x, c, pairs(c), strict)[1] for y in (noise, moved))) for strict in (False, True)]
    assert fixed == [False, True], "only the strict expectation may ignore what the second listener did"
    print("self-check passed")


if __name__ == "__main__":
    args = sys.argv[1:]
    cut_past = args[-1:] == ["--cut-past"]
    if cut_past:
        args.pop()
    commands = {"--who": who, "--calibrate": calibrate, "--score": score, "--follow-up": follow_up}
    if args == ["--self-check"]:
        self_check()
    elif len(args) == 2 and args[1] in commands:
        commands[args[1]](Path(args[0]), cut_past=cut_past)
    else:
        sys.exit(__doc__)
