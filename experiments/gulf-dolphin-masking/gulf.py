"""Does the Gulf of Mexico list lose sperm whales while dolphins click? The rule of T-2760, unchanged, on other tables.

python3 -I gulf.py table SPERM_ZIP DOLPHIN_ZIP OUT.csv.xz   the two archives in one small table, prints structure only
python3 -I gulf.py count TABLE                               visits and exclusions, no sperm whale during or after a visit
python3 -I gulf.py trials TABLE N SEED [ROW..]               made-up visits on dolphin-free days, planted losses
python3 -I gulf.py score TABLE                               the one score
python3 -I gulf.py blank TABLE SPERM_ZIP OUT.zip DAYS        second step: the sperm whale archive without dolphin pieces (pattern moved by DAYS)

masking.py is the program of T-2760, byte for byte. Only the reading of the tables and the final answer are new. Rules: plan.md
"""
import copy
import csv
import io
import lzma
import os
import re
import sys
import zipfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masking as M

SITES = M.SITES = ["MC", "GC", "DT"]
KINDS = {"Ssp": "stenella", "Gg": "risso", "Gmsp": "pilot"}
T0, DAYS = np.datetime64("2010-05-01"), 2680                    # 1 May 2010 to 1 September 2017
FULL = 299                                                      # seconds of a piece that must have been kept
BINS = DAYS * M.DAY
ATLANTIC, ATLANTIC_LOW = .308, .284                             # T-2760: loss and lower end of its range
OUTPIECE = re.compile(r"<Detection>\s*<Start>([^<]+)</Start>\s*<Count>([^<]*)</Count>(.*?)</Detection>", re.S)


def piece(t):
    """number of the nearest full five minutes"""
    s = int((np.datetime64(t[:19]) - T0.astype("datetime64[s]")).astype(int))
    return (s + 150) // 300


def effort(text):
    a, b = (re.search(rf"<Effort>.*?<{k}>([^<]+)<", text, re.S).group(1) for k in ("Start", "End"))
    s = [int((np.datetime64(t[:19]) - T0.astype("datetime64[s]")).astype(int)) for t in (a, b)]
    return -(-s[0] // 300), s[1] // 300                         # whole pieces only


def table(sperm, dolphin, out):
    S, V = zipfile.ZipFile(sperm), zipfile.ZipFile(dolphin)
    rows = {}
    for site in SITES:
        w = np.full(BINS, -1, int)
        part = 0
        for n in sorted(S.namelist()):
            if n.startswith(site + "_Sperm"):
                for t, c, rest in OUTPIECE.findall(S.read(n).decode()):
                    e = re.search(r"<Bin_Effort_sec>([^<]*)<", rest).group(1)
                    if float(e) >= FULL:
                        w[piece(t)] = int(float(c))
                    else:
                        part += 1
        rows[site, "sperm"] = w
        print(f"{site} sperm whale list: full pieces {(w >= 0).sum()}, cut short and not used {part}")
        for code, name in KINDS.items():
            files = sorted(n for n in V.namelist() if re.match(rf"XML2/{code}_{site}_\d+\.xml$", n))
            if not files:
                continue
            v = np.full(BINS, -1, int)
            shared = outside = 0
            for n in files:
                text = V.read(n).decode()
                a, b = effort(text)
                v[a:b] = np.maximum(v[a:b], 0)
                for t, c, _ in OUTPIECE.findall(text):
                    i = piece(t)
                    if v[i] < 0:
                        outside += 1
                        continue
                    shared += v[i] > 0
                    v[i] += int(float(c))
            rows[site, name] = v
            print(f"{site} {name}: files {len(files)}, recorded pieces {(v >= 0).sum()}, with clicks {(v > 0).sum()}, "
                  f"two entries in one piece {shared}, entries outside the stated recording {outside}")
    text = io.StringIO()
    text.write("site,date,kind,then 288 pieces of 5 minutes from 00:00 universal time: clicks; empty = not (fully) recorded\n")
    for (site, name), v in rows.items():
        for d, day in enumerate(v.reshape(DAYS, M.DAY)):
            if (day >= 0).any():
                text.write(f"{site},{T0 + np.timedelta64(d, 'D')},{name}," + ",".join("" if x < 0 else str(x) for x in day) + "\n")
    with open(out, "wb") as f:
        f.write(lzma.compress(text.getvalue().encode(), preset=9 | lzma.PRESET_EXTREME))
    print("bytes", os.path.getsize(out))


def read(path):
    rows = {}
    with lzma.open(path, "rt") as f:
        f.readline()
        for r in csv.reader(f):
            v = rows.setdefault((r[0], r[2]), np.full(BINS, -1, np.int32))
            i = int((np.datetime64(r[1]) - T0).astype(int)) * M.DAY
            v[i:i + M.DAY] = [int(x) if x else -1 for x in r[3:]]
    return rows


class Gulf(M.Data):
    def __init__(self, path):
        rows = read(path)
        self.bins = BINS
        whale = np.array([rows[s, "sperm"] for s in SITES])
        heard = whale >= 0
        self.kinds = []
        for name in KINDS.values():
            k = np.zeros_like(whale)
            for j, s in enumerate(SITES):
                if (s, name) in rows:                          # a kind that is never listed at a recorder is not asked for there
                    k[j] = np.maximum(rows[s, name], 0)
                    heard[j] &= rows[s, name] >= 0
            self.kinds.append(k.ravel())
        self.whale = np.where(heard, whale, 0).ravel().astype(np.float32)
        self.dose = sum(self.kinds).astype(np.float32)
        self.heard = heard.ravel()
        self.sum_heard = np.r_[0, np.cumsum(self.heard)]
        self.sum_dolphin = np.r_[0, np.cumsum(self.dose > 0)]
        self.floor = np.array([w[w > 0].min() for w in self.whale.reshape(len(SITES), -1)])
        self.visits()


def share(data, seen, usual, first, keep, which, rng, draws=M.DRAWS):
    """T-2760's loss for any set of pieces of the visits, with its range over weeks"""
    span, n = data.span[None, :], data.size[:, None]
    near = ((span >= -M.FAR) & (span <= -M.NEAR)) | ((span >= n + M.NEAR - 1) & (span <= n + M.FAR - 1))
    w = which.sum(1) * keep
    week = (first % data.bins) // (7 * M.DAY)
    cols = [(seen * which).sum(1) * keep, (seen * near).sum(1) / 12 * w, (usual * which).sum(1) * keep, (usual * near).sum(1) / 12 * w]
    t = np.array([np.bincount(week, weights=np.asarray(c, float), minlength=week.max() + 1) for c in cols])
    f = lambda a, b, u, v: 1 - a / b * v / u
    pick = rng.multinomial(t.shape[1], np.ones(t.shape[1]) / t.shape[1], draws)
    with np.errstate(all="ignore"):
        low, high = np.nanpercentile(f(*(pick @ x for x in t)), [2.5, 97.5])
    return float(f(*t.sum(1))), float(low), float(high), int(cols[0].sum()), float(cols[1].sum() * t.sum(1)[2] / t.sum(1)[3])


def answer(old, point, rng95, without):
    """the answer of this study, in the order of the plan"""
    p, (low, high) = point["all"], rng95["all"]
    if old == "company":
        return "company"
    if high < .10:
        return "not"
    if low > 0 and p >= .10 and min(without) >= .05:
        if high < ATLANTIC_LOW:
            return "smaller"
        if low >= ATLANTIC / 2:
            return "repeats"
    return "open"


def contrast(data, seen, usual, first, keep, rng, draws=M.DRAWS):
    """loss with 1,000 or more dolphin clicks minus loss with under 200, with its range"""
    week = M.measure(data, seen, usual, first, keep)
    f = lambda t: M.loss(t, "heavy") - M.loss(t, "light")
    n = len(week["sall"])
    pick = rng.multinomial(n, np.ones(n) / n, draws)
    with np.errstate(all="ignore"):
        low, high = np.nanpercentile(f({c: pick @ v for c, v in week.items()}), [2.5, 97.5])
    return float(f({c: v.sum() for c, v in week.items()})), float(low), float(high)


def sign(loss, gaps, more):
    """what the loss looks like. Only read if there is a loss. gaps and more: value, low, high"""
    if gaps[1] > 0 and gaps[0] >= loss / 2:
        return "whole visit"
    if gaps[2] < 0 and gaps[0] <= -.05:
        return "names"
    if more[1] > 0 and more[0] >= .05:
        return "dose"
    return "flat"


def inner(data):
    """quiet pieces between the first and the last dolphin piece of a visit"""
    span = data.span[None, :]
    return (span >= 0) & (span < data.size[:, None]) & (data.clicks == 0)


# ---------------------------------------------------------------- made-up visits

def together(data, rng):
    """all visits of one recorder and week move by the same number of days, so that bunches stay bunches"""
    n = len(data.first)
    group = np.unique(data.first // (7 * M.DAY), return_inverse=True)[1]
    choice, ok = np.zeros(n, int), np.zeros(n, bool)
    for _ in range(40):
        days = (rng.integers(1, 61, group.max() + 1) * rng.choice([-1, 1], group.max() + 1))[group]
        new = data.free(data.first, data.size, days) & ~ok
        choice[new], ok[new] = days[new], True
    return data.first + M.DAY * choice, ok


def stolen(data, first, ok, part, rng):
    """the dolphin name is lost in a share of the pieces with sperm whales: the visits themselves change"""
    x = data.window(first)
    c = np.where((data.clicks > 0) & (x > 0) & (rng.random(x.shape) < part), 0, data.clicks)
    left = (c > 0).any(1) & ok
    a = (c > 0).argmax(1)
    z = M.WIDE - 1 - (c > 0)[:, ::-1].argmax(1)
    a, z = np.where(left, a, M.QUIET), np.where(left, z, M.QUIET)
    new = copy.copy(data)
    new.size, new.first = z - a + 1, first + a - M.QUIET
    new.inside = new.span[None, :] < (new.size + M.QUIET)[:, None]
    cell = data.span[None, :] + a[:, None]                      # old window position of each new one
    good = (cell >= 0) & (cell < M.WIDE)
    new.clicks = np.where(good & new.inside, np.take_along_axis(c, np.clip(cell, 0, M.WIDE - 1), 1), 0)
    return new, left


def plant(data, x, what, size, rng):
    c = data.clicks
    if what == "flat":                                          # every dolphin piece loses its whale with the same chance
        return np.where((c > 0) & (rng.random(x.shape) < size), 0, x)
    if what == "atlantic":                                      # losses of T-2760 by number of dolphin clicks
        p = np.select([c >= M.HEAVY, c >= M.LIGHT, c > 0], [.409, .293, .274], 0)
        return np.where(rng.random(x.shape) < p, 0, x)
    if what == "section":                                       # printed rule: a stretch with over 85% other clicks is thrown out
        return np.where(size * c > .85 * (size * c + x), 0, x)
    return M.plant(data, x, what, size, rng)


WORLDS = [
    ("nothing happens", None, None, 0),
    ("nothing, whole weeks of visits move together", "together", None, 0),
    ("nothing, both like the same days", "days", None, 0),
    ("nothing, dolphins come as whales fade", "fade", None, 0),
    ("nothing, dolphins come in whales' breaks", "avoid", None, 0),
    ("whales take the dolphin name, 16%", None, "stolen", .16),
    ("whales take the dolphin name, 40%", None, "stolen", .40),
    ("losses as in the Atlantic, by dolphin clicks", None, "atlantic", 0),
    ("one loss for all dolphin pieces, 31%", None, "flat", .31),
    ("one loss for all dolphin pieces, 20%", None, "flat", .20),
    ("one loss for all dolphin pieces, 15%", None, "flat", .15),
    ("one loss for all dolphin pieces, 10%", None, "flat", .10),
    ("one loss for all dolphin pieces, 5%", None, "flat", .05),
    ("85% rule, all listed dolphin clicks count", None, "section", 1.),
    ("85% rule, one dolphin click in five counts", None, "section", .2),
    ("whales silent exactly during, 31% of visits", None, "prompt", .31),
    ("whales leave in 30% of visits", None, "leave", .30)]


def trials(data, n, seed, only):
    print(f"{n} made-up sets a row, seed {seed}. True = share of whale pieces really removed during visits")
    print(f"{'world':46s} repeats smaller not open comp. | machine small undec. |  true  found in range half-range | light heavy step  first  gaps  after | sign: whole names dose flat")
    for row, (name, rule, what, size) in enumerate(WORLDS):
        if only and row not in only:
            continue
        rng = np.random.default_rng([seed, row])
        a, b, e, rows, hit = [], [], [], [], 0
        for _ in range(n):
            first, ok = together(data, rng) if rule == "together" else M.choose(data, rng, rule)
            d = data
            if what == "stolen":
                d, ok = stolen(data, first, ok, size, rng)
                first = d.first
            x = d.window(first)
            y = plant(d, x, what, size, rng)
            usual, got = d.usual(first)
            got = np.where(ok, got, 0)
            old, _, p, r, without, _, keep = M.judge(d, y > 0, usual, got, first, rng)
            m = (d.clicks > 0) & keep[:, None]
            true = 1 - ((y > 0) & m).sum() / ((x > 0) & m).sum()
            hit += r["all"][0] <= true <= r["all"][1]
            g = share(d, y > 0, usual, first, keep, inner(d), rng, 500)
            e.append(sign(p["all"], g, contrast(d, y > 0, usual, first, keep, rng, 500)))
            a.append(answer(old, p, r, without)), b.append(old)
            rows.append([true, p["all"], (r["all"][1] - r["all"][0]) / 2, p["light"], p["heavy"], p["step"], p["first"], g[0], p["after"]])
        v = np.mean(rows, 0)
        print(f"{name:46s} {a.count('repeats'):7d} {a.count('smaller'):7d} {a.count('not'):3d} {a.count('open'):4d} {a.count('company'):5d} |"
              f" {b.count('machine'):7d} {b.count('small'):5d} {b.count('undecided'):6d} | {v[0]:+.3f} {v[1]:+.3f} {hit:5d}   {v[2]:.3f}     |"
              f" {v[3]:+.3f} {v[4]:+.3f} {v[5]:+.3f} {v[6]:+.3f} {v[7]:+.3f} {v[8]:+.3f} |      "
              f" {e.count('whole visit'):5d} {e.count('names'):5d} {e.count('dose'):4d} {e.count('flat'):4d}", flush=True)


def count(data):
    print("dolphin visits:", data.lost["all"], " not fully recorded:", data.lost["cover"], " over 3 h:", data.lost["long"], " left:", len(data.first))
    _, got = data.usual(data.first)
    use = got >= M.LEAST
    print(f"fewer than {M.LEAST} comparison days: {(~use).sum()}  scored: {use.sum()} in {len(np.unique(data.first[use] % data.bins // (7 * M.DAY)))} weeks")
    c, site = data.clicks[use], data.site[use]
    before = (data.window(data.first)[use][:, :M.QUIET] > 0).sum(1)
    share_ = [100 * (w[h] > 0).mean() for w, h in zip(data.whale.reshape(len(SITES), -1), data.heard.reshape(len(SITES), -1))]
    print("recorder  joint days  scored visits  dolphin pieces  with a sperm whale in the hour before  % of all pieces with whale (whole table)  smallest whale count")
    for j, s in enumerate(SITES):
        m = site == j
        print(f"{s:8s} {data.heard.reshape(len(SITES), -1)[j].sum() / M.DAY:10.0f} {m.sum():14d} {(c[m] > 0).sum():15d} {(before[m] > 0).sum():12d} {share_[j]:40.1f} {data.floor[j]:20.0f}")
    print("visits with a sperm whale in the hour before:", int((before > 0).sum()))
    print("dolphin pieces: light", int(((c > 0) & (c < M.LIGHT)).sum()), " middle", int(((c >= M.LIGHT) & (c < M.HEAVY)).sum()), " heavy", int((c >= M.HEAVY).sum()))
    x, y = c[:, :-1], c[:, 1:]
    print("steps light to heavy", int(((x > 0) & (x < M.LIGHT) & (y >= M.HEAVY)).sum()), " heavy to light", int(((x >= M.HEAVY) & (y > 0) & (y < M.LIGHT)).sum()))
    cell = np.minimum(data.first[use][:, None] + data.span, len(data.dose) - 1)
    print("dolphin pieces by kind:", {n: int(((k[cell] > 0) & data.inside[use] & (c > 0)).sum()) for n, k in zip(KINDS.values(), data.kinds)})
    print("pieces per visit, quartiles:", np.percentile(data.size[use], [25, 50, 75]))


def score(data):
    M.score(data)                                               # the output of T-2760's own program
    rng = np.random.default_rng(2024)
    usual, got = data.usual(data.first)
    x = data.window(data.first)
    old, _, p, r, without, _, keep = M.judge(data, x > 0, usual, got, data.first, rng)
    print("\nanswer of this study:", answer(old, p, r, without))
    d = data.clicks > 0
    cell = np.minimum(data.first[:, None] + data.span, len(data.dose) - 1)
    kind = [(k[cell] > 0) & data.inside for k in data.kinds]
    names = sum(k.astype(int) for k in kind)

    def show(name, which, visits=True, seen=x > 0, use=usual):
        if not (which & (keep & visits)[:, None]).any():
            return print(f"{name:52s} none")
        s = share(data, seen, use, data.first, keep & visits, which, rng)
        print(f"{name:52s} {s[0]:+.3f}  {s[1]:+.3f} to {s[2]:+.3f}   seen {s[3]}, expected {s[4]:.0f}")
    m = contrast(data, x > 0, usual, data.first, keep, rng)
    g = share(data, x > 0, usual, data.first, keep, inner(data), rng)
    print("sign (only read if there is a loss):", sign(p["all"], g, m))
    print(f"loss with 1,000 or more minus loss with under 200    {m[0]:+.3f}  {m[1]:+.3f} to {m[2]:+.3f}")
    print("\nplanned beside it")
    show("quiet pieces inside a visit", inner(data))
    show("all pieces of the visits, dolphin or not", d | inner(data))
    for j, s in enumerate(SITES):
        show("recorder " + s, d, data.site == j)
        show("all but " + s, d, data.site != j)
    for k, n in zip(kind, KINDS.values()):
        show(f"pieces with {n} alone", k & (names == 1))
    many = np.zeros_like(usual)                                 # T-2760's list has no piece under 17 to 50 clicks
    have = np.zeros(len(data.first), int)
    for k in range(1, M.REACH + 1):
        for days in (k, -k):
            rows = np.flatnonzero(have < M.WANT)
            rows = rows[data.free(data.first[rows], data.size[rows], days)]
            many[rows] += data.window(data.first[rows] + M.DAY * days, rows) >= 50
            have[rows] += 1
    show("whale counts only with 50 clicks or more", d, True, x >= 50, many / np.maximum(have, 1)[:, None])


def blank(path, sperm, out, days):
    """second step: pieces with dolphins, three before and one after get no recording time and no clicks"""
    rows = read(path)
    off = {}
    for s in SITES:
        d = np.roll(sum(np.maximum(rows[s, k], 0) for k in KINDS.values() if (s, k) in rows) > 0, days * M.DAY)
        off[s] = np.any([np.roll(d, i) for i in (-3, -2, -1, 0, 1)], 0)
    Z = zipfile.ZipFile(sperm)
    cut = 0

    def change(m):
        nonlocal cut
        i = piece(m.group(1))
        if not mask[i]:
            return m.group(0)
        cut += 1
        t = re.sub(r"<Count>[^<]*<", "<Count>0<", m.group(0))
        return re.sub(r"<(Bin_Effort_sec|AdultFemale_Offspring|Mid-size|Adult_Male)>[^<]*<", r"<\1>0<", t)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as o:
        for n in Z.namelist():
            t = Z.read(n)
            if n.endswith(".xml"):
                mask = off[n.split("_")[0]]
                t = OUTPIECE.sub(change, t.decode()).encode()
            o.writestr(n, t)
    print("pieces blanked", cut)


if __name__ == "__main__":
    cmd, arg = sys.argv[1], sys.argv[2:]
    if cmd == "table":
        table(*arg)
    elif cmd == "count":
        count(Gulf(arg[0]))
    elif cmd == "trials":
        trials(Gulf(arg[0]), int(arg[1]), int(arg[2]), [int(a) for a in arg[3:]])
    elif cmd == "score":
        score(Gulf(arg[0]))
    elif cmd == "blank":
        blank(arg[0], arg[1], arg[2], int(arg[3]))
