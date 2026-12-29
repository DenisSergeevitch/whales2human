"""A second, independent count from method.md alone.

  second.py begin             beginnings from the click file, compared with the two lists
  second.py search even|odd   all searches of one half, kept in raw-<half>.pkl
  second.py silent even|odd   again those beginnings and hosts whose pieces hold silence (listed in silence.json), in the same file
  second.py report            found.csv, planted.csv, rhythm.csv and the numbers

It ran as it stands here, only the paths have become variables: CLICKS, the folder of the click file, SOUND, a folder with even.json and odd.json from gate.py pick and even, odd, even-after, odd-after
from gate.py cut and other.py cut, and OUT, where the results go. Seconds of a piece are counted after its first second was dropped, as in the text."""

import csv
import gzip
import json
import multiprocessing
import os
import pathlib
import pickle
import sys

OUT, SOUND = pathlib.Path(os.environ["OUT"]), pathlib.Path(os.environ["SOUND"])
os.environ["NUMBA_CACHE_DIR"] = str(OUT / "numba")
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[k] = "1"
REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "whale-minutes"), str(REPO / "adeon")]

import listen
import numpy as np
from lander import SOS, VERT, C
from numba import njit
from scipy.signal import sosfiltfilt

FS = 16000
RECORDER = "BLE2018-384"
CLICKS = pathlib.Path(os.environ["CLICKS"]) / f"{RECORDER}.parquet"
LISTS = {"even": SOUND / "even.json", "odd": SOUND / "odd.json"}


# ---------------------------------------------------------------- directions and tables
def unit(bearing, height):
    b, h = np.radians(bearing), np.radians(height)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def angles(v):
    v = v / np.linalg.norm(v)
    return np.degrees(np.arctan2(v[1], v[0])), np.degrees(np.arcsin(v[2]))


def to_arms(v, stamp):
    """From the level axes of the tables (0 = arm of hydrophone 2, 90 = other arm) to the arms. lander.azel counts from a, the tables 90 degrees more"""
    up = listen.array(RECORDER, stamp)["up"]
    a = np.cross(up, [1.0, 0, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    return v[1] * a - v[0] * b + v[2] * up  # azel angle = bearing - 90: cos = sin(bearing), sin = -cos(bearing)


def delays(v_arms, stamp):
    return -VERT @ np.linalg.solve(listen.array(RECORDER, stamp)["T"], v_arms) / C


def week(stamp):
    return int((np.datetime64(f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}") - np.datetime64("1970-01-01")).astype(int) // 7)


def table(kind):
    return list(csv.DictReader(gzip.open(REPO / "whale-minutes" / kind / f"{RECORDER}.csv.gz", "rt")))


def click_table():
    """recording -> second, unit vector, loudness, whale of the clicks that are no echoes"""
    import pyarrow.parquet as pq

    t = pq.read_table(CLICKS, columns=["recording", "second", "whale", "echo", "bearing", "height", "loud"])
    d = t["recording"].combine_chunks()
    names, code = np.array(d.dictionary.to_pylist()), d.indices.to_numpy()
    c = {k: t[k].to_numpy() for k in t.column_names[1:]}
    keep = ~c["echo"]
    code = code[keep]
    c = {k: v[keep] for k, v in c.items()}
    order = np.lexsort((c["second"], code))
    code = code[order]
    cuts = np.flatnonzero(np.diff(code)) + 1
    out = {}
    for part, k in zip(np.split(order, cuts), code[np.r_[0, cuts]]):
        out[str(names[k])] = (c["second"][part].astype(float), unit(c["bearing"][part].astype(float), c["height"][part].astype(float)), c["loud"][part].astype(float), c["whale"][part])
    return out


# ---------------------------------------------------------------- beginnings
def pace_of(t, against="before"):
    """Middle steady interval and how many there are"""
    i = np.diff(t)
    i = i[i > 0.12]
    ok = (i > 0.35) & (i < 2)
    ref = i[:-1] if against == "before" else i[1:]
    k = ok[1:] & ok[:-1] & (abs(np.diff(i)) < 0.2 * ref)
    s = i[1:][k]
    return (np.median(s) if len(s) else np.nan), len(s)


def beginnings(clicks, against="before"):
    fits = {r["recording"]: r["fit"] for r in table("recordings")}
    kind = {r["day"]: r["kind"] for r in csv.DictReader((REPO / "whale-minutes" / "days.csv").open()) if r["recorder"] == RECORDER}
    left = {r["recording"] for r in csv.DictReader((REPO / "silent-neighbour" / "left-out.csv").open()) if r["recorder"] == RECORDER}
    paced = {(r["recording"], int(r["whale"])) for r in table("whales") if r["interval"] and float(r["interval"]) < 1.4}
    c4, c6, c10, c15 = np.cos(np.radians([4, 6, 10, 15]))
    out = []
    for name in sorted(clicks):
        if name in left or not fits.get(name) or float(fits[name]) < 70 or kind.get(name[:8]) == "other":
            continue
        t, u, loud, whale = clicks[name]
        taken = []
        for i in range(len(t)):
            if t[i] < 60:
                continue
            a, b = np.searchsorted(t, [t[i] - 60, t[i] + 60])
            if b - i < 20 or (u[a:i] @ u[i] >= c6).sum() > 3:
                continue
            own = np.flatnonzero(u[i:b] @ u[i] >= c4) + i
            if len(own) < 20 or any(t[i] - s < 60 and g @ u[i] > c10 for s, g in taken):
                continue
            pace, steady = pace_of(t[own], against)
            if steady < 10 or not pace < 1.4:
                continue
            g = u[own].mean(0)
            g /= np.linalg.norm(g)
            taken.append((t[i], g))
            listeners = 0
            for w in np.unique(whale[whale >= 0]):
                if (name, int(w)) not in paced:
                    continue
                mine = whale == w
                near = [mine & (abs(t - s) <= 10) for s in (t[i] - 60, t[i], t[i] + 60)]
                if min(k.sum() for k in near) >= 5:
                    v = u[near[1]].mean(0)
                    listeners += v / np.linalg.norm(v) @ g <= c15
            bearing, height = angles(g)
            out.append({"recording": name, "begin": t[i], "bearing": bearing, "height": height, "pace": pace, "loud": np.median(loud[own]), "listeners": int(listeners)})
    return out


def compare(mine, half):
    given = json.loads(LISTS[half].read_text())["beginnings"]
    parity = 0 if half == "even" else 1
    own = {(b["recording"], round(b["begin"], 2)): b for b in mine if week(b["recording"]) % 2 == parity}
    theirs = {(b["recording"], round(b["begin"], 2)): b for b in given}
    both = own.keys() & theirs.keys()
    print(half, "weeks: mine", len(own), "list", len(theirs), "same recording and time", len(both), "weeks of the list, by parity", {week(b["recording"]) % 2 for b in given})
    for k in sorted(own.keys() - theirs.keys())[:12]:
        print("   only mine", k, own[k])
    for k in sorted(theirs.keys() - own.keys())[:12]:
        print("   only list", theirs[k])
    off = [np.degrees(np.arccos(min(1, unit(own[k]["bearing"], own[k]["height"]) @ unit(theirs[k]["bearing"], theirs[k]["height"])))) for k in both]
    print("   direction differs by at most", round(max(off), 3), "degrees")
    for f, tol in (("pace", 0.00051), ("loud", 0.051), ("listeners", 0)):
        bad = [k for k in both if abs(own[k][f] - theirs[k][f]) > tol]
        print("  ", f, "differs in", len(bad), [(k, own[k][f], theirs[k][f]) for k in bad[:5]])


# ---------------------------------------------------------------- the search
def filtered(path):
    return sosfiltfilt(SOS, np.load(path).astype(float), axis=1)


@njit(cache=True)
def _peaks(F, rest, floor, gap):
    out = []
    for i in range(1, len(F) - 1):
        if F[i] > 2.5 and F[i] >= F[i - 1] and F[i] > F[i + 1]:
            if out and i - out[-1] < gap:
                if F[i] > F[out[-1]]:
                    out[-1] = i
            else:
                out.append(i)
    return np.array([i for i in out if rest[i] < 2.5 * floor[i]], dtype=np.int64)


@njit(cache=True)
def _train(t, w, p):
    """Best row of peaks: indexes and score. best[j] is the best row that ends with peak j"""
    n = len(t)
    best, back, top, top_at = np.zeros(n), np.full(n, -1), np.zeros(n), np.zeros(n, np.int64)
    far = 0  # peaks before this one lie more than 0.3 p earlier than peak j
    for j in range(n):
        while t[j] - t[far] > 0.3 * p:
            far += 1
        b, a = 0.0, -1
        if far > 0 and top[far - 1] - 3 > b:
            b, a = top[far - 1] - 3, top_at[far - 1]
        for i in range(far - 1, -1, -1):
            d = t[j] - t[i]
            if d > 3.6 * p:
                break
            pay = 3.0
            for m in range(1, 4):
                pay = min(pay, 0.5 * (np.log(d / (m * p)) / 0.2) ** 2 + 0.7 * (m - 1))
            if best[i] - pay > b:
                b, a = best[i] - pay, i
        best[j], back[j] = w[j] + b, a
        if j == 0 or best[j] > top[j - 1]:
            top[j], top_at[j] = best[j], j
        else:
            top[j], top_at[j] = top[j - 1], top_at[j - 1]
    j = top_at[n - 1]
    score, row = best[j], []
    while j >= 0:
        row.append(j)
        j = back[j]
    return np.array(row[::-1]), score


class Piece:
    """Filtered sound of four hydrophones, the first second already dropped"""

    def __init__(self, y):
        self.y = y
        self.spec = np.fft.rfft(y, axis=1)
        self.f = np.fft.rfftfreq(y.shape[1], 1 / FS)

    def listen(self, v_arms, stamp):
        """Peaks (sample, weight) in this direction"""
        tau = delays(v_arms, stamp)
        moved = np.fft.irfft(self.spec * np.exp(2j * np.pi * self.f * tau[:, None]), self.y.shape[1], axis=1)
        box = np.ones(20) / 20
        total = np.convolve((moved**2).sum(0), box, "same")
        beam = np.convolve(moved.sum(0) ** 2 / 4, box, "same")
        rest = (total - beam) / 3
        full = len(rest) // FS
        floors = np.median(rest[: full * FS].reshape(full, FS)[:, ::8], 1)
        floor = floors[np.minimum(np.arange(len(rest)) // FS, full - 1)]
        F = beam / np.maximum(np.maximum(rest, floor), 1e-30)
        k = _peaks(F, rest, floor, 320)
        k = k[floor[k] > 1e-16]  # no clicks where the recording has ended or not begun: there F is 0 / 0
        return k, np.minimum(2.2 * np.log(F[k]) - 4, 4), v_arms, stamp

    def search(self, heard, p, begin, end):
        """Train between two seconds of the piece: times, score, degrees off, weights"""
        k, w, v, stamp = heard
        use = (k >= begin * FS) & (k <= end * FS)
        k, w = k[use], w[use]
        if not len(k):
            return {"t": np.zeros(0), "score": 0.0, "off": np.nan, "w": np.zeros(0)}
        row, score = _train(k / FS, w, p)
        return {"t": k[row] / FS, "score": score, "off": self.off(k[row], v, stamp), "w": w[row]}

    def off(self, k, v, stamp):
        """Degrees between the direction asked for and the one from which the clicks come best together"""
        k = k[(k >= 24) & (k + 40 <= self.y.shape[1])]
        s = np.fft.rfft(self.y[:, k[:, None] + np.arange(-24, 40)] * np.hanning(64), 128, axis=2)
        f = np.fft.rfftfreq(128, 1 / FS)
        band = (f >= 1900) & (f <= 7700)
        s, f = s[:, :, band], f[band]
        s = s / np.sqrt((np.abs(s) ** 2).sum((0, 2)))[None, :, None]
        cross = np.einsum("ikf,jkf->ijf", s, s.conj())
        cross[np.arange(4), np.arange(4)] = 0
        side = np.cross([0.0, 0, 1], v)
        side /= np.linalg.norm(side)
        above = np.cross(v, side)
        g = np.arange(-16, 17)
        a, b = (x.ravel() for x in np.meshgrid(g, g))
        a, b = a[a**2 + b**2 <= 256], b[a**2 + b**2 <= 256]
        way = v + np.radians(a)[:, None] * side + np.radians(b)[:, None] * above
        way /= np.linalg.norm(way, axis=1)[:, None]
        tau = np.array([delays(x, stamp) for x in way])
        turn = np.exp(2j * np.pi * tau[:, :, None] * f)  # moves hydrophone i ahead by its delay
        power = np.einsum("gif,gjf,ijf->g", turn, turn.conj(), cross, optimize=True).real
        return float(np.hypot(a, b)[power.argmax()])


def found(r):
    return bool(round(r["score"], 2) >= 3.6 and round(r["off"], 1) <= 5)


# ---------------------------------------------------------------- one beginning, one planted train
TABLE = None


def one_beginning(job):
    half, b = job
    name, begin, p, stamp = b["recording"], b["begin"], b["pace"], b["recording"]
    t, u, *_ = TABLE[name]
    v = unit(b["bearing"], b["height"])
    y = filtered(SOUND / half / f"b-{name}-{begin:.2f}.npy")[:, FS:]
    out = dict(b, week=week(name))
    power = np.median((y**2).mean(0)[: 62 * FS].reshape(62, FS), 1)
    out["seconds_louder"] = int((power[2:61] >= power[61] * 10**0.6).sum())
    piece = Piece(y)
    own = piece.listen(to_arms(v, stamp), stamp)
    out["own"] = piece.search(own, p, 1, 51)
    out["faint"] = piece.search(own, p, 1, 60.95)
    out["inside_faint"] = out["own"], piece.search(own, p, 51, 60.95)
    before = u[(t >= begin - 60.005) & (t < begin - 0.005)]
    out["before"] = int((before @ v >= np.cos(np.radians(6))).sum())
    out["turned"] = {}
    for turn in range(45, 360, 45):
        w = unit(b["bearing"] + turn, b["height"])
        if w @ v <= np.cos(np.radians(15)) and (before @ w >= np.cos(np.radians(6))).sum() <= 3:
            r = piece.search(piece.listen(to_arms(w, stamp), stamp), p, 1, 51)
            out["turned"][turn] = r | {"before": int((before @ w >= np.cos(np.radians(6))).sum())}
    piece = Piece(filtered(SOUND / f"{half}-after" / f"a-{name}-{begin:.2f}.npy")[:, FS:])
    own = piece.listen(to_arms(v, stamp), stamp)
    out["loud_train"] = piece.search(own, p, 0.99, 51)
    out["inside_loud"] = piece.search(own, p, 0.99, 41), piece.search(own, p, 41, 51)
    later = t[(t >= begin + 20) & (u @ v >= np.cos(np.radians(6)))]
    out["cut"] = None
    if len(later) and 1 + later[0] - begin < 61:
        cut = 1 + later[0] - begin
        out["cut"] = cut
        out["same"] = piece.search(own, p, 0.99, cut - 0.05), piece.search(own, p, cut - 0.01, min(cut + 50, 62))
    return out


def one_host(job):
    half, h, donor, level_axes = job
    name, begin, src = h["recording"], h["begin"], donor["recording"]
    y = filtered(SOUND / half / f"b-{name}-{begin:.2f}.npy")[:, FS:]
    x = filtered(SOUND / half / f"d-{src}-{donor['whale']}.npy")
    power = lambda z: np.convolve((z**2).sum(0), np.ones(8) / 8, "same")
    ramp = np.r_[np.sin(np.linspace(0, np.pi / 2, 16)) ** 2, np.ones(160 - 48), np.cos(np.linspace(0, np.pi / 2, 32)) ** 2]
    cuts, strength = [], []
    for s in donor["clicks"]:
        i = int(round((s - donor["start"] + 1) * FS)) - 32
        if i < 0 or i + 160 > x.shape[1]:
            continue
        c = x[:, i : i + 160] * ramp
        cuts.append((int(round((s - donor["start"] + 1) * FS)) - 32, c))  # second 1 of the host piece is its minute, as in the donor piece
        strength.append(power(c).max())
    floor = np.median(np.median(power(y)[: 62 * FS].reshape(62, FS), 1))
    pace = donor["pace"]
    out = {"recording": name, "begin": begin, "donor": src, "whale": donor["whale"], "week": week(name)}
    for level in (8.8, 5.8, 2.8, None):
        z = y.copy()
        if level is not None:
            scale = np.sqrt((10 ** (level / 10) - 1.12) * floor / np.median(strength))
            for i, c in cuts:
                if i + 160 <= z.shape[1]:
                    z[:, i : i + 160] += scale * c
        piece = Piece(z)
        v = to_arms(np.array(donor["direction"]), src if level_axes == "donor" else name)
        out[level] = piece.search(piece.listen(v, src if level_axes == "donor" else name), pace, 1, 51)
    return out


def start():
    global TABLE
    os.nice(10)
    TABLE = click_table()


def search(half, jobs=3):
    lists = json.loads(LISTS[half].read_text())
    with multiprocessing.get_context("spawn").Pool(jobs, start) as pool:
        out = {}
        for axes in ("donor", "host"):
            todo = [(half, h, lists["donors"][h["donor"]], axes) for h in lists["hosts"]]
            out[f"planted_{axes}"] = pool.map(one_host, todo, chunksize=2)
            print(half, "planted", axes, "done", flush=True)
        out["beginnings"] = []
        for i, r in enumerate(pool.imap(one_beginning, [(half, b) for b in lists["beginnings"]], chunksize=2), 1):
            out["beginnings"].append(r)
            if i % 100 == 0:
                print(half, i, flush=True)
    (OUT / f"raw-{half}.pkl").write_bytes(pickle.dumps(out))


# ---------------------------------------------------------------- the rhythm
def silent(half):
    """The first run took rounding noise in silence for clicks. Nothing else is changed by the line that leaves it out"""
    global TABLE
    TABLE = click_table()
    lists, path = json.loads(LISTS[half].read_text()), OUT / f"raw-{half}.pkl"
    out, at = pickle.loads(path.read_bytes()), json.loads((OUT / "silence.json").read_text())[half]
    hit = {(lists["beginnings"][n]["recording"], lists["beginnings"][n]["begin"]) for n in at}
    for n in at:
        out["beginnings"][n] = one_beginning((half, lists["beginnings"][n]))
    for n, h in enumerate(lists["hosts"]):
        if (h["recording"], h["begin"]) in hit:
            for axes in ("donor", "host"):
                out[f"planted_{axes}"][n] = one_host((half, h, lists["donors"][h["donor"]], axes))
    path.write_bytes(pickle.dumps(out))


def step(t, p):
    i = np.diff(t)
    i = i[i > 0.2]
    m = np.maximum(np.round(i / p), 1)
    i = (i / m)[m <= 3]
    return np.median(i) if len(i) >= 3 else np.nan


def mark(first, begin, own_step, p):
    """-1, 0, +1 or nan when nothing can be read. first: clicks of the first part, begin: first click of the second"""
    if len(first) < 7:
        return np.nan, np.nan
    x = (begin - first[-1]) / np.sqrt(step(first[-7:], p) * own_step)
    if not x <= 4.5:
        return np.nan, x
    if x <= 0.5:
        return -1.0, x
    return float(round(x) >= 1 and abs(x - round(x)) < 0.15), x


def another(first, begin, own_step, p, rng):
    got = []
    for shift in rng.random(40) * 5 * own_step:
        got.append(mark(first[first <= begin - shift - 0.05], begin - shift, own_step, p)[0])
    got = np.array(got)
    return np.nanmean(got) if np.isfinite(got).any() else np.nan


def rhythm(first, second, p, rng, latest=None, shift=0.0):
    """Score of two parts, the mean of 40 random starts, and x. shift: what to add to the times of the second part to count them as those of the first"""
    if not found(first) or len(first["t"]) < 7 or len(second["t"]) < 7 or (latest is not None and second["t"][0] > latest):
        return np.nan, np.nan, np.nan
    own = step(second["t"][:7], p)
    begin = second["t"][0] + shift
    s, x = mark(first["t"], begin, own, p)
    return s, (another(first["t"], begin, own, p, rng) if np.isfinite(own) else np.nan), x


# ---------------------------------------------------------------- the numbers
def by_weeks(weeks, columns, what, draws=4000, seed=1):
    """what(sums of the columns) with whole weeks drawn again"""
    names, at = np.unique(weeks, return_inverse=True)
    sums = np.stack([np.bincount(at, np.nan_to_num(np.asarray(c, float)), len(names)) for c in columns])
    drawn = sums[:, np.random.default_rng(seed).integers(0, len(names), (draws, len(names)))].sum(2)
    with np.errstate(all="ignore"):
        return what(sums.sum(1)), *np.nanpercentile(what(drawn), [2.5, 97.5])


def say(name, v):
    print(f"   {name}: {v[0]:.3f} ({v[1]:.3f} to {v[2]:.3f})")


def share_line(name, B):
    weeks = [b["week"] for b in B]
    f, n = [found(b["own"]) for b in B], np.ones(len(B))
    tf, tn = [sum(found(r) for r in b["turned"].values()) for b in B], [len(b["turned"]) for b in B]
    print(f"  {name}: {sum(f)} of {len(f)} found, turned {sum(tf)} of {sum(tn)}")
    say("share", by_weeks(weeks, [f, n], lambda s: s[0] / s[1]))
    say("turned", by_weeks(weeks, [tf, tn], lambda s: s[0] / s[1]))
    say("without the false finds", by_weeks(weeks, [f, n, tf, tn], lambda s: (s[0] / s[1] - s[2] / s[3]) / (1 - s[2] / s[3])))


def rhythm_line(name, R):
    """R: rows of week, score, another, same"""
    w, s, a, l = (np.array(c, float) for c in zip(*R))
    paired = np.isfinite(s) & np.isfinite(a)
    for label, other in (("another whale where the beginning itself is read", paired), ("another whale wherever it can be read", np.isfinite(a))):
        cols = [np.where(np.isfinite(s), s, 0), np.isfinite(s), np.where(other, a, 0), other, np.where(np.isfinite(l), l, 0), np.isfinite(l)]
        print(f"  {name}, {label}: read {np.isfinite(s).sum()} (+1 {(s == 1).sum()}, 0 {(s == 0).sum()}, -1 {(s == -1).sum()}), another {other.sum()}, same {np.isfinite(l).sum()} (+1 {(l == 1).sum()}, 0 {(l == 0).sum()}, -1 {(l == -1).sum()})")
        say("mean score", by_weeks(w, cols, lambda x: x[0] / x[1]))
        say("another whale", by_weeks(w, cols, lambda x: x[2] / x[3]))
        say("same whale", by_weeks(w, cols, lambda x: x[4] / x[5]))
        say("share", by_weeks(w, cols, lambda x: (x[0] / x[1] - x[2] / x[3]) / (x[4] / x[5] - x[2] / x[3])))


def report():
    halves = [h for h in LISTS if (OUT / f"raw-{h}.pkl").exists()]
    raw = {h: pickle.loads((OUT / f"raw-{h}.pkl").read_bytes()) for h in halves}
    F, P, R = [], [], []
    cell = lambda v, d: "" if not np.isfinite(v) else f"{v:.{d}f}"
    for h in halves:
        B = raw[h]["beginnings"]
        print(h.upper())
        for axes in ("donor", "host"):
            H = raw[h][f"planted_{axes}"]
            print(f"  planted, vertical of the {axes}:", {str(k): f"{sum(found(x[k]) for x in H)}/{len(H)}" for k in (8.8, 5.8, 2.8, None)})
        for x in raw[h]["planted_donor"]:
            for k in (8.8, 5.8, 2.8, None):
                P.append([h, x["recording"], f"{x['begin']:.2f}", x["donor"], x["whale"], "" if k is None else k, f"{x[k]['score']:.2f}", cell(x[k]["off"], 1), int(found(x[k])), len(x[k]["t"])])
        for b in B:
            b["after_noise"] = b["seconds_louder"] >= 10
            for turn, r in [(0, b["own"]), *b["turned"].items()]:
                F.append([h, b["recording"], f"{b['begin']:.2f}", turn, f"{r['score']:.2f}", cell(r["off"], 1), int(found(r)), len(r["t"]), int(b["after_noise"])])
        print("  after a noise:", sum(b["after_noise"] for b in B), "of", len(B))
        share_line("all", B)
        share_line("not after a noise", [b for b in B if not b["after_noise"]])
        rng = np.random.default_rng(20261227)
        near, inner = [], []
        for b in B:
            p = b["pace"]
            s, a, x = rhythm(b["faint"], b["loud_train"], p, rng, 1.5, 60.0)  # second 1 of the piece after is second 61 of the one before
            l, la, lx = rhythm(*b["same"], p, rng, b["cut"] + 0.5) if b["cut"] else (np.nan,) * 3
            near.append((b["week"], s, a, l))
            i, ia, ix = rhythm(*b["inside_faint"], p, rng)
            j, ja, jx = rhythm(*b["inside_loud"], p, rng)
            inner.append((b["week"], i, ia, j))
            R.append([h, b["recording"], f"{b['begin']:.2f}", int(found(b["faint"])), len(b["faint"]["t"]), len(b["loud_train"]["t"])]
                     + [cell(z, d) for z, d in ((x, 2), (s, 0), (a, 3), (lx, 2), (l, 0), (ix, 2), (i, 0), (ia, 3), (jx, 2), (j, 0))] + [int(b["after_noise"])])  # fmt: skip
        rhythm_line("at the beginning", near)
        rhythm_line("at the beginning, not after a noise", [r for r, b in zip(near, B) if not b["after_noise"]])
        rhythm_line("inside", inner)
    for name, head, rows in (
        ("found.csv", "weeks,recording,begin,turned,score,off,found,clicks,after_noise", F),
        ("planted.csv", "weeks,recording,begin,donor,whale,level,score,off,found,clicks", P),
        ("rhythm.csv", "weeks,recording,begin,found_to_60.95,faint_clicks,loud_clicks,steps,score,another,same_steps,same,inside_steps,inside,inside_another,inside_loud_steps,inside_loud,after_noise", R),
    ):
        (OUT / name).write_text("\n".join([head, *(",".join(map(str, r)) for r in rows), ""]))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "begin":
        clicks = click_table()
        for against in ("before", "itself"):
            print("an interval may differ from the one before by a fifth of the one", against)
            mine = beginnings(clicks, against)
            for h in LISTS:
                compare(mine, h)
    elif what == "search":
        search(sys.argv[2])
    elif what == "silent":
        silent(sys.argv[2])
    elif what == "report":
        report()
