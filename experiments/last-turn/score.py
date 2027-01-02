"""T-NEW. Does another whale's last coda tell more about the next coda than one a few turns away? Rules: plan.md

python3 -IB score.py replay DATA     the two published gains of CodaLab again. No other count
python3 -IB score.py coverage DATA   how many pairs are left and how far apart in time they lie. Nothing about rhythm
python3 -IB score.py why DATA        why nearness rises in made-up worlds without an answer, half a minute
python3 -IB score.py worlds DATA     made-up worlds only, into worlds.csv, about a quarter of an hour
python3 -IB score.py rates DATA      from worlds.csv: false alarms of every line, and how often an answer that was put in is found
python3 -IB score.py score DATA      the score, read against worlds.csv

DATA holds sperm-whale-dialogues.csv, rhythms.p and retag.csv. rhythms.p is read as a list of small numbers and never unpickled."""

import csv
import hashlib
import pickletools
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import coda_pairs

SHA = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "rhythms.p": "cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b",
    "retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
LATE = {"sw133a": 7446.3355}  # s. The dialogue table sets this tag too late
MONTH = {"מרץ": "03", "מאי": "05"}
GAP = 10.0  # s from the end of the other whale's coda to the start of the next. Negative if they overlap
BLOCK = 4  # turns
MOVES, SEED = 9999, 20270104
CAP = 0.2  # in log length. Two codas further apart than 22% count as equally far
SCATTER = 0.04  # of a planted copy, in log length
LABELS = 18
LARGEST = "2015-03-02"  # 43% of the repaired pairs
QUICK = 2.0  # s. CodaLab's second claim: the second coda starts 0 to 2 s after the end of the first
LINES = "published", "renamed", "repaired", "without", "quick published", "quick repaired", "nearness"
WORLDS = Path(__file__).resolve().with_name("worlds.csv")
MADE = [("none", 0, 600)] + [("copy", q, 100) for q in (0.05, 0.1, 0.15, 0.2, 0.3, 0.5)] + [("pull", q, 100) for q in (0.25, 0.5)]


# ---------- the tables
def load(folder):
    folder = Path(folder)
    for name, want in SHA.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == want, name
    raw = list(csv.DictReader(open(folder / "sperm-whale-dialogues.csv", encoding="utf-8-sig")))
    label = [a for o, a, _ in pickletools.genops((folder / "rhythms.p").read_bytes()) if o.name == "BININT1"]
    assert len(label) == len(raw)
    place, date = defaultdict(list), {}
    for q in csv.DictReader(open(folder / "retag.csv", encoding="utf-8-sig")):
        place[q["Tag"]].append((float(q["TsTo"]), q))
        d, m, y = q["Date"].split("-")
        date[q["Tag"]] = f"{y}-{MONTH.get(m, m)}-{d}"
    second = coda_pairs.second("dialogues")
    rows = []
    for i, (r, k) in enumerate(zip(raw, label)):
        gaps, n, d = [float(r[f"ICI{j}"]) for j in range(1, 29)], int(r["nClicks"]), float(r["Duration"])
        tag = r["REC"][:6]
        t = float(r["TsTo"])
        near = [
            (abs(u - t + LATE.get(tag, 0)), q["Bout"])
            for u, q in place[tag]
            if abs(u - t + LATE.get(tag, 0)) <= 0.05 and int(q["nClicks"]) == n and abs(float(q["ICI1"] or 0) - gaps[0]) <= 0.002
        ]
        rows.append(
            dict(line=i + 2, rec=r["REC"], tag=tag, date=date[tag], who=int(r["Whale"]), t=t, d=d, n=n, label=k, second=i + 2 in second,
                 bout=min(near)[1] if near else None, linked=bool(near), good=n >= 3 and abs(sum(gaps) - d) <= 1e-3)
        )
    files = defaultdict(list)
    for r in rows:
        files[r["rec"]].append(r)
    for rs in files.values():  # a call without a partner in S19A takes the conversation of its neighbours
        rs.sort(key=lambda r: (r["t"], r["line"]))
        known = [r["bout"] for r in rs]
        for j, r in enumerate(rs):
            if known[j] is None:
                left = next((b for b in reversed(known[:j]) if b), None)
                right = next((b for b in known[j + 1 :] if b), None)
                r["bout"] = left if left == right or right is None else right if left is None else f"line {r['line']}"
    rows = sorted((r for r in rows if r["good"]), key=lambda r: (r["rec"], r["t"], r["line"]))
    for r in rows:
        r["talk"] = (r["rec"], r["bout"])
        r["len"], r["pace"] = np.log(r["d"]), np.log(r["d"] / (r["n"] - 1))
    return rows


# ---------- pairs
def chain(rows, key):
    """For each coda the same number's coda before it and the coda of anybody just before it, both inside one `key`, and its change of length"""
    last, just = {}, None
    for r in rows:
        r["own"] = last.get((r[key], r["who"]))
        r["near"] = just if just is not None and just[key] == r[key] else None
        r["turn"] = r["len"] - r["own"]["len"] if r["own"] else 0.0
        last[r[key], r["who"]] = just = r


def feature(r):
    x = np.zeros(LABELS + 4)
    x[r["label"]] = 1
    x[LABELS:] = r["n"], r["len"], r["pace"], r["turn"]
    return x


def before(rows, key):
    """Pairs of CodaLab: the coda just before is by another whale, ended at most 10 s earlier, and the second whale has an own coda before"""
    ps = [r for r in rows if r["near"] and r["own"] and r["near"]["who"] != r["who"] and r["t"] - r["near"]["t"] - r["near"]["d"] <= GAP]
    two = lambda r: (r[key], r["near"]["who"], r["who"])
    many = Counter(map(two, ps))
    ps = [r for r in ps if many[two(r)] >= 2]
    names = {k: i for i, k in enumerate(dict.fromkeys(map(two, ps)))}
    return ps, np.array([names[two(r)] for r in ps])


# ---------- the forecast
def errors(x, y, fold):
    """Squared error of a ridge forecast of each fold from the others. Columns are scaled on the training rows, penalty 1, as in CodaLab"""
    k, p = fold.max() + 1, x.shape[1]
    n, sy = np.bincount(fold, minlength=k), np.bincount(fold, y, minlength=k)
    xx, xy, sx = np.empty((k, p, p)), np.empty((k, p)), np.empty((k, p))
    for f in range(k):
        part = x[fold == f]
        xx[f], xy[f], sx[f] = part.T @ part, y[fold == f] @ part, part.sum(0)
    m = (n.sum() - n)[:, None]  # all below: the other parts
    mean, ym = (sx.sum(0) - sx) / m, (sy.sum() - sy) / m[:, 0]
    g = xx.sum(0) - xx - m[:, :, None] * mean[:, :, None] * mean[:, None, :]
    scale = np.sqrt(np.maximum(np.diagonal(g, axis1=1, axis2=2) / m, 0))
    scale[scale < 1e-7] = 1
    right = (xy.sum(0) - xy - m * mean * ym[:, None]) / scale
    b = np.linalg.solve(g / scale[:, :, None] / scale[:, None, :] + np.eye(p), right[:, :, None])[:, :, 0] / scale
    return (y - ym[fold] - ((x - mean[fold]) * b[fold]).sum(1)) ** 2


class Local:
    """CodaLab's local move: the rows of a group in blocks of at most four from a random cut, each block turned by 1 to 3 places"""

    def __init__(self, group):
        self.at = np.argsort(group, kind="stable")
        g = np.asarray(group)[self.at]
        size = np.bincount(g)
        self.g, self.size = g, size[g]
        self.first = (np.cumsum(size) - size)[g]
        self.place = np.arange(len(g)) - self.first

    def draw(self, rng):
        cut = rng.integers(0, BLOCK, self.g.max() + 1)[self.g]
        block = (self.place - cut) // BLOCK  # -1 for a short first block
        start, end = np.maximum(0, cut + BLOCK * block), np.minimum(self.size, cut + BLOCK * block + BLOCK)
        long = end - start
        turn = rng.random(len(self.g))[self.first + start]  # one number for each block
        turn = np.where(long > 1, 1 + np.floor(turn * (long - 1)).astype(int), 0)
        out = np.empty(len(self.g), int)
        out[self.at] = self.at[self.first + start + (self.place - start - turn) % long]
        return out


def last_turn(ps, group, fold, rng, draws, columns=slice(None)):
    """How much of the spread of the change in length the other whale's coda adds, by pair, and the sum of it after each local move"""
    own = np.array([feature(r["own"]) for r in ps])
    other = np.array([feature(r["near"]) for r in ps])[:, columns]
    y = np.array([r["len"] - r["own"]["len"] for r in ps])
    spread = ((y - y.mean()) ** 2).sum()
    base = errors(own, y, fold)
    gain = lambda at: (base - errors(np.hstack([own, other[at]]), y, fold)) / spread
    local = Local(group)
    return gain(np.arange(len(ps))), np.array([gain(local.draw(rng)).sum() for _ in range(draws)])


def nearness(ps, group, rng, draws, cap=CAP):
    """Mean distance in log length between the coda of the other whale and the next one, capped. The same after each local move.
    Returned with a minus, so that more is nearer"""
    a, b = (np.array([x["len"] for x in xs]) for xs in ([r["near"] for r in ps], ps))
    near = lambda at: -np.minimum(np.abs(b - a[at]), cap).mean()
    local = Local(group)
    return near(np.arange(len(ps))), np.array([near(local.draw(rng)) for _ in range(draws)])


def height(seen, drawn):
    """How many spreads of the moves the real value lies above their mean"""
    return (seen - drawn.mean()) / drawn.std(ddof=1)


def tail(seen, drawn):
    return (1 + (drawn >= seen - 1e-12).sum()) / (1 + len(drawn))


def number(values):
    return np.unique(values, return_inverse=True)[1]


def once(ps, group):
    """Every coda that two tags recorded is forecast once. Groups that fall below two pairs leave, as in CodaLab"""
    keep = np.array([not r["second"] for r in ps])
    ps = [r for r in ps if not r["second"]]
    group = number(group[keep])
    many = np.bincount(group)[group] >= 2
    return [r for r, k in zip(ps, many) if k], number(group[many])


# ---------- made-up worlds
def world(rows, rng, how, size):
    """No link at the last turn. Every conversation is read backwards by lot. Inside it the codas of each whale change places by one to
    three inside blocks of four, times stay. Then a share `size` of copies is put in, or a pull of strength `size`"""
    talks, out = defaultdict(list), []
    for r in rows:
        talks[r["talk"]].append(r)
    take = "label", "n", "d", "len", "pace"
    for rs in talks.values():
        new = [{k: r[k] for k in (*take, "rec", "talk", "date", "who", "t", "line", "second")} for r in rs]
        if rng.random() < 0.5:
            span = min(r["t"] for r in new) + max(r["t"] + r["d"] for r in new)
            for r in new:
                r["t"] = span - r["t"] - r["d"]
            new.sort(key=lambda r: (r["t"], r["line"]))
        group = number([r["who"] for r in new])
        for r, old in zip(new, [{k: new[j][k] for k in take} for j in Local(group).draw(rng)]):
            r.update(old)
        for a, b in zip(new, new[1:]):
            if a["who"] != b["who"] and 0 <= b["t"] - a["t"] - a["d"] <= GAP:
                if how == "copy" and rng.random() < size:
                    b.update({k: a[k] for k in take})
                    b["len"] += rng.normal(0, SCATTER)
                elif how == "pull" and a["label"] == b["label"] and a["n"] == b["n"]:
                    b["len"] += size * (a["len"] - b["len"])
                else:
                    continue
                b["d"], b["pace"] = np.exp(b["len"]), b["len"] - np.log(b["n"] - 1)
        out += new
    return out


# ---------- the three ways to read the table
def files(ps):
    """Five groups of files of like size, as GroupKFold makes them"""
    names, at, size = np.unique([r["rec"] for r in ps], return_inverse=True, return_counts=True)
    full, fold = np.zeros(5), np.zeros(len(names), int)
    for j in np.argsort(size, kind="stable")[::-1]:
        fold[j] = full.argmin()
        full[fold[j]] += size[j]
    return fold[at]


def dates(ps):
    return number([r["date"] for r in ps])


def published(rows):
    chain(rows, "rec")
    ps, group = before(rows, "rec")
    return ps, group, files(ps)


def renamed(rows):
    """As published, but a number is one whale inside one conversation only"""
    chain(rows, "talk")
    ps, group = before(rows, "talk")
    return ps, group, files(ps)


def repaired(rows):
    """And every coda is forecast once, from other dates"""
    chain(rows, "talk")
    ps, group = once(*before(rows, "talk"))
    return ps, group, dates(ps)


def without(ps, group, date):
    keep = np.array([r["date"] != date for r in ps])
    ps = [r for r in ps if r["date"] != date]
    return ps, number(group[keep]), dates(ps)


def quick(ps, group, fold, parts):
    """Only pairs in which the second coda starts 0 to 2 s after the end of the first. Groups of two or more, parts made anew"""
    keep = np.array([0 <= r["t"] - r["near"]["t"] - r["near"]["d"] <= QUICK for r in ps])
    group = number(group[keep])
    many = np.bincount(group)[group] >= 2
    ps = [r for r, k in zip([r for r, k in zip(ps, keep) if k], many) if k]
    return ps, number(group[many]), parts(ps)


LOW, HIGH = 0.03, 0.07  # two standard errors of 600 worlds on each side of .05


def verdict(p):
    """p: for each line the share of worlds without an answer that lie as high above their own moves as the real table"""
    if p["renamed"] <= LOW and p["repaired"] <= LOW and p["without"] <= 0.2:
        return "the gain holds"
    if p["renamed"] > HIGH and p["repaired"] > HIGH:
        return "no excess detected"
    return "undecided"


def second(p):
    return "the quick gain holds" if p["quick repaired"] <= LOW else "no quick excess detected" if p["quick repaired"] > HIGH else "quick undecided"


# ---------- what is printed
def coverage(rows):
    rng = np.random.default_rng(SEED)

    def moved(ps, group):
        local = Local(group)
        far = [abs(ps[j]["near"]["t"] - ps[i]["near"]["t"]) for _ in range(50) for i, j in enumerate(local.draw(rng)) if i != j]
        return f"the local move takes the other whale's coda away by a middle {np.median(far):.1f} s, nine in ten by less than {np.quantile(far, 0.9):.0f} s"

    overlap = lambda ps: sum(r["t"] < r["near"]["t"] + r["near"]["d"] for r in ps)
    by = lambda ps: dict(sorted(Counter(r["date"] for r in ps).items()))
    ps, group, _ = published(rows)
    far = [r for r in ps if r["own"]["talk"] != r["talk"]]
    print(f"PUBLISHED {len(ps)} pairs in {len({r['rec'] for r in ps})} files · overlap {overlap(ps)} · {moved(ps, group)}")
    print(f"  own coda before in another conversation {len(far)} ({sum(r['linked'] and r['own']['linked'] for r in far)} with both rows linked directly), of a whale without the tag {sum(r['who'] != 1 for r in far)}, by file {dict(Counter(r['rec'] for r in far))}")
    print(f"  coda just before in another conversation {sum(r['near']['talk'] != r['talk'] for r in ps)} · coda that stands a second time from another tag {sum(r['second'] for r in ps)}")
    ps, group, _ = renamed(rows)
    print(f"RENAMED {len(ps)} pairs · overlap {overlap(ps)}")
    ps, group, _ = repaired(rows)
    print(f"REPAIRED {len(ps)} pairs in {len({r['talk'] for r in ps})} conversations on {len(by(ps))} dates {by(ps)} · overlap {overlap(ps)} · {moved(ps, group)}")


def replay(rows):
    first = published(rows)
    for (ps, group, fold), told in ((first, "+0.0573536846, +0.0374, p 0.0010"), (quick(*first, files), "+0.1254, +0.0405, p 0.0110")):
        seen, drawn = last_turn(ps, group, fold, np.random.default_rng(SEED), 999)
        print(f"{len(ps)} pairs, gain {seen.sum():+.10f}, after the local move {drawn.mean():+.4f}, p {tail(seen.sum(), drawn):.4f} · published {told}")


def why(rows, count=200):
    """Nearness in worlds without an answer that keep less or more of the drift inside a conversation"""
    take = "label", "n", "d", "len", "pace"

    def changed(rng, how):
        talks, out = defaultdict(list), []
        for r in rows:
            talks[r["talk"]].append(r)
        for rs in talks.values():
            who, place = np.array([r["who"] for r in rs]), np.arange(len(rs))
            for w in set(who):
                i = np.flatnonzero(who == w)
                if how == "dealt anew":
                    place[i] = rng.permutation(i)
                elif how == "row turned as a whole":
                    place[i] = np.roll(i, rng.integers(0, len(i)))
                else:
                    cut = rng.integers(0, 8)
                    for block in np.split(i, [c for c in range(cut, len(i), 8) if 0 < c < len(i)]):
                        place[block] = rng.permutation(block)
            out += [dict(r, **{k: rs[j][k] for k in take}) for r, j in zip(rs, place)]
        return out

    for how in ("dealt anew", "row turned as a whole", "dealt inside blocks of eight", "turned inside blocks of four"):
        got = []
        for i in range(count):
            rng = np.random.default_rng([5, i])
            ps, group, _ = repaired(world(rows, rng, "copy", 0) if how == "turned inside blocks of four" else changed(rng, how))
            got.append(tail(*nearness(ps, group, rng, 199)) <= 0.05)
        print(f"{how}: p by the moves .05 or less in {np.mean(got):.1%} of {count} worlds", flush=True)


def heights(rows, rng, moves=99):
    out = {}

    def gain(name, ps, group, fold):
        seen, drawn = last_turn(ps, group, fold, rng, moves)
        out[name] = height(seen.sum(), drawn)
        return ps, group, fold

    gain("quick published", *quick(*gain("published", *published(rows)), files))
    gain("renamed", *renamed(rows))
    ps, group, fold = gain("repaired", *repaired(rows))
    gain("quick repaired", *quick(ps, group, fold, dates))
    gain("without", *without(ps, group, LARGEST))
    out["nearness"] = height(*nearness(ps, group, rng, moves))
    return out


def worlds(rows):
    with open(WORLDS, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["how", "size", "world", *LINES])
        for k, (how, size, count) in enumerate(MADE):
            for i in range(count):
                rng = np.random.default_rng([SEED, k, i])
                h = heights(world(rows, rng, how, size), rng)
                out.writerow([how, size, i, *(f"{h[n]:.4f}" for n in LINES)])
                f.flush()


def made():
    got = defaultdict(list)
    for r in csv.DictReader(open(WORLDS)):
        got[r["how"], float(r["size"])].append({n: float(r[n]) for n in LINES})
    return got


def rare(height, line, none):
    return (1 + sum(w[line] >= height for w in none)) / (1 + len(none))


def rates(rows=None):
    got = made()
    none = got["none", 0.0]
    print(f"{len(none)} worlds without an answer. Share that lies 1.645 spreads or more above its own moves, 5% if the moves were fair:")
    print("  " + ", ".join(f"{n} {np.mean([w[n] >= 1.645 for w in none]):.1%}" for n in LINES))
    print("  height that 1 in 20 and 1 in 100 of them reach: " + ", ".join(f"{n} {np.quantile([w[n] for w in none], 0.95):.2f} and {np.quantile([w[n] for w in none], 0.99):.2f}" for n in LINES))
    for key, ws in got.items():
        read = [Counter(), Counter()]
        for i, w in enumerate(ws):
            rest = none[:i] + none[i + 1 :] if key[0] == "none" else none
            p = {n: rare(w[n], n, rest) for n in LINES}
            read[0][verdict(p)] += 1
            read[1][second(p)] += 1
        found = ", ".join(f"{n} {np.mean([rare(w[n], n, none) <= 0.05 for w in ws]):.0%}" for n in LINES)
        print(f"{key[0]} {key[1]:.0%}, {len(ws)} worlds: higher than 19 in 20 worlds without an answer: {found} · " + " · ".join(", ".join(f"{k} {v / len(ws):.0%}" for k, v in r.items()) for r in read))


def limit(height, how="copy"):
    """The smallest size put in of which, as of all larger ones, at least 97.5% of worlds lie nearer than the real table"""
    got, best = made(), None
    for size in sorted((size for kind, size, _ in MADE if kind == how), reverse=True):
        if np.mean([w["nearness"] > height for w in got[how, size]]) < 0.975:
            break
        best = size
    return best  # None: no size is excluded


def fall(published, renamed):
    """Share of the worlds with 20 to 50% copies in which the height falls at least as much once numbers are read inside a conversation"""
    some = [w["published"] - w["renamed"] for (how, size), ws in made().items() if how == "copy" and size >= 0.2 for w in ws]
    return (1 + sum(d >= published - renamed for d in some)) / (1 + len(some))


def score(rows):
    rng, none = np.random.default_rng(SEED), made()["none", 0.0]
    p, h = {}, {}

    def line(name, ps, group, fold, columns=slice(None), draws=MOVES):
        seen, drawn = last_turn(ps, group, fold, rng, draws, columns)
        text = ""
        if name in LINES:
            h[name] = height(seen.sum(), drawn)
            p[name] = rare(h[name], name, none)
            text = f" · as high in worlds without an answer {p[name]:.4f}"
        print(f"{name}: {len(ps)} pairs, gain {seen.sum():+.4f}, after the local move {drawn.mean():+.4f} ({np.quantile(drawn, 0.025):+.4f} to {np.quantile(drawn, 0.975):+.4f}), height {height(seen.sum(), drawn):+.2f}, p by the moves {tail(seen.sum(), drawn):.4f}{text}", flush=True)
        return seen

    first = ps, group, fold = published(rows)
    seen = line("published", *first)
    far = np.array([r["own"]["talk"] != r["talk"] for r in ps])
    print(f"  of the gain {seen[far].sum():+.4f} comes from the {far.sum()} pairs whose own coda before lies in another conversation, {seen[~far].sum():+.4f} from the rest")
    line("quick published", *quick(*first, files))
    line("renamed", *renamed(rows))
    ps, group, fold = repaired(rows)
    line("repaired", ps, group, fold)
    line("without", *without(ps, group, LARGEST))
    line("quick repaired", *quick(ps, group, fold, dates))
    print("READING:", verdict(p), "·", second(p))
    print(f"  height falls by {h['published'] - h['renamed']:+.2f} with the numbers read inside a conversation, as much or more in {fall(h['published'], h['renamed']):.4f} of worlds with 20 to 50% copies")
    for cap in (CAP, CAP / 2, np.inf):
        seen, drawn = nearness(ps, group, rng, MOVES, cap)
        near = height(seen, drawn)
        text = f" · LIMIT: excluded are copies from a share of {limit(near)} on, pulls from {limit(near, 'pull')} on" if cap == CAP else ""
        print(f"nearness, cap {cap}: mean distance {-seen:.4f}, after the local move {-drawn.mean():.4f}, height {near:+.2f}{text}")
    print("No vote")
    for d in sorted({r["date"] for r in ps}):
        some = without(ps, group, d)
        if d != LARGEST:
            line(f"gain without {d}", *some, draws=1999)
        print(f"  nearness without {d}: height {height(*nearness(*some[:2], rng, 1999)):+.2f}")
    line("only the kind of the other whale's coda", ps, group, fold, slice(0, LABELS + 1))
    line("only its length, pace and turn", ps, group, fold, slice(LABELS + 1, None))
    for name, take in (
        ("the other whale's coda had ended", lambda r: r["t"] >= r["near"]["t"] + r["near"]["d"]),
        ("they overlap", lambda r: r["t"] < r["near"]["t"] + r["near"]["d"]),
        ("the second whale keeps its own kind", lambda r: r["label"] == r["own"]["label"]),
    ):
        keep = np.array([take(r) for r in ps])
        some = [r for r in ps if take(r)]
        line(name, some, number(group[keep]), dates(some))


if __name__ == "__main__":
    what, folder = sys.argv[1:3]
    {"replay": replay, "coverage": coverage, "why": why, "worlds": worlds, "rates": rates, "score": score}[what](load(folder))
