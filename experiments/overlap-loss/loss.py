#!/usr/bin/env python3
"""How often does the Hawaii coda finder lose one of two codas that begin within a second of each other? Rules: plan.md.

  loss.py DATA fetch      35 minutes of NOAA's array, checked by SHA-256, three hydrophones kept at 50 kHz
  loss.py DATA rebuild    the published table of codas made again from the sound: which rows come back. No pair is counted
  loss.py DATA supply     how many pairs there are to copy, minutes and blocks. No sound is changed
  loss.py DATA rehearse   the whole run in a made-up sea without any real sound
  loss.py selftest        made-up codas in noise: two that should survive, two that should not
  loss.py power           how often each word is said in made-up studies
  loss.py DATA plant OUT  the planned run: moves real codas beside real codas and writes what the finder gives back
  loss.py score OUT       the planned numbers from that table

DATA is a folder outside the repository. Needs numpy, scipy and soundfile, about 700 MB of memory and 600 MB of disk.
"""
import csv, hashlib, math, pathlib, sys, time, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import array_codas as ac                       # the click and coda finder of T-1090, unchanged
import hawaii_within_group_join as wg          # the pair rules of T-1475, unchanged

FS, MARGIN = ac.FS, 1.5
RUNS = (("20170719_0036", "20170719_0043"), ("20170719_0045", "20170719_0050"),
        ("20170719_0058", "20170719_0107"), ("20170719_0135", "20170719_0145"))
WIRE = ((1, 2), 0, ac.WIRING[ac.DAY][2])       # rows kept: hydrophone 3, then 4 and 5
NEAR, LOCAL = (0.05, 1.0), (3.0, 10.0)
FAR_LAG = (10.0, 60.0)                         # s between the two codas of a pair that is copied: never counted by T-1475
CUT, EDGE = (-0.002, 0.014), 0.0005            # s round each click; cosine edge
SEED, EACH = 20270101, {"close": 1500, "wide": 1000, "groups": 600}
MADE = 1500                                    # made-up codas of the check against T-1090
SPLIT = 4.0                                    # degrees, as on the page of T-1475
BLOCK = 120.0


# ------------------------------------------------------------------ sound
def files():
    for stem, (sha, recording, name) in sorted(ac.manifest().items()):
        for r, (a, b) in enumerate(RUNS):
            if recording == ac.DAY and a <= stem[5:18] <= b:
                yield r, stem, sha, name


def fetch(data):
    import soundfile as sf
    from scipy.signal import resample_poly
    (data / "s50").mkdir(parents=True, exist_ok=True)
    for _, stem, sha, name in files():
        out = data / "s50" / f"{stem}.npy"
        if out.exists():
            continue
        raw = data / "x.flac"
        urllib.request.urlretrieve(ac.BUCKET + name, raw)
        if hashlib.sha256(raw.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"SHA-256 mismatch for {name}")
        with sf.SoundFile(raw) as f:
            x, i = np.empty((3, f.frames), np.int16), 0
            for b in f.blocks(1 << 20, dtype="int16"):
                x[:, i : i + len(b)] = b[:, 2:5].T
                i += len(b)
        y = np.stack([resample_poly(c.astype(np.float32), 1, 10) for c in x])
        np.save(out, np.clip(np.rint(y), -32768, 32767).astype("<i2"))
        raw.unlink()


def start_of(stem):
    return (ac.when(stem) - ac.MIDNIGHT).total_seconds()


class Run:
    """Minutes that follow each other. t0: seconds from 19 July 2017, 00:00 UTC, of the first sample."""

    def __init__(self, data, r):
        stems = [s for k, s, _, _ in files() if k == r]
        self.r, self.t0 = r, start_of(stems[0])
        self.x = np.concatenate([np.load(data / "s50" / f"{s}.npy") for s in stems], 1)
        self.end = self.t0 + self.x.shape[1] / FS
        parts = []
        for i in range(len(stems)):                     # minute by minute with 1.5 s of the neighbours, as T-1090 did
            parts.append(self.clicks(self.t0 + 60 * i, self.t0 + 60 * (i + 1)))
        self.c = np.concatenate(parts)

    def clicks(self, a, b, x=None, x0=None):
        """Clicks from a to b. x: changed sound that begins at x0, else the run itself."""
        x, x0 = (self.x, self.t0) if x is None else (x, x0)
        lo, hi = round((a - MARGIN - x0) * FS), round((b + MARGIN - x0) * FS)
        n = x.shape[1]
        y = np.zeros((3, hi - lo), np.float32)
        y[:, max(0, -lo) : max(0, -lo) + min(hi, n) - max(lo, 0)] = x[:, max(lo, 0) : min(hi, n)]
        c, _ = ac.clicks(y, WIRE)
        c[:, 0] += a - MARGIN
        return c[(c[:, 0] >= a) & (c[:, 0] < b)]


# ------------------------------------------------------------------ codas and pairs
def reach():
    with open(wg.CODAS_CSV, newline="") as f:
        return max(abs(float(r["delay_ms"])) for r in csv.DictReader(f))


class Site:
    def __init__(self):
        self.array, self.reach = wg.TowedArray(wg.SHIP_CSV), reach()
        self.codas = wg.load_acd_codas(wg.CODAS_CSV, self.array)
        wg.attach_ipis(self.codas, wg.HERE / "hawaii-within-group-ipis.csv")
        self.heads = {}

    def heading(self, t):
        k = round(t / 2)                                # every 2 s; the ship turns less than 0.2 degrees in that time on a leg
        if k not in self.heads:
            self.heads[k] = self.array.heading_at(k * 2 / 60)
        return self.heads[k]

    def place(self, start, delay):
        """Group, leg and true bearing of a coda by the limits of T-1090, or None."""
        m, angle = start / 60, math.degrees(math.acos(max(-1.0, min(1.0, -delay * wg.SOUND_M_PER_MS / wg.ARM_M))))
        for leg, (lo, hi, side) in wg.LEGS.items():
            if lo <= m <= hi:
                b = (self.heading(start) + side * angle) % 360
                return next(((g, leg, b) for g, legs in wg.GROUPS.items() if leg in legs and legs[leg][0] <= b <= legs[leg][1]), None)
        return None

    def coda(self, start, gaps_ms, delay, level, stray, ipi=None):
        p = self.place(start, delay)
        if p is None or abs(delay) >= self.reach - wg.END_MS or stray > wg.CLEAN_STRAY:
            return None
        times = list(start + np.concatenate([[0.0], np.cumsum(gaps_ms)]) / 1000)
        return dict(start=start, clicks=len(times), delay_ms=delay, level_db=level, gaps_ms=list(gaps_ms), click_times=times,
                    group=p[0], leg=p[1], bearing=p[2], stray=stray, reliable=bool(ipi and ipi[1]), ipi_34=ipi[0] if ipi else None)


def moved(site, c, start):
    """The coda c as it would stand in the table if it began at start."""
    return site.coda(start, c["gaps_ms"], c["delay_ms"], c["level_db"], c["stray"], (c["ipi_34"], c["reliable"]))


def kind_of_pair(a, b):
    """close or wide: two whales of one group by the rule Distinct-Combined. groups: two groups 15 degrees apart or more."""
    if a is None or b is None or a["leg"] != b["leg"] or wg.screen_pair(a, b):
        return None
    d = abs(wg.wrap_deg(a["bearing"] - b["bearing"]))
    if a["group"] != b["group"]:
        return "groups" if d >= 15 else None
    return (("close" if d < SPLIT else "wide") if wg.classify_within_group_pair(a, b)["distinct_combined"] else None)


def ipi(x, x0, times):
    """Pulse spacing of a coda and whether T-1475 would rely on it, from hydrophones 4 and 5."""
    from scipy.signal import lfilter
    rep = {}
    for row in (1, 2):
        got = []
        for t in times:
            k = round((t - x0) * FS)
            if k < 600 or k + 1000 > x.shape[1]:
                continue
            w = x[row, k - 600 : k + 1000].astype(float)
            for b0, b1, b2, a1, a2 in (wg._HP50, wg._LP50):
                for _ in range(2):
                    w = lfilter((b0, b1, b2), (1, a1, a2), w)[::-1]
            e = np.abs(np.fft.irfft(np.abs(np.fft.rfft(w, 4096)) ** 2, 4096)[:600])
            if e[0] > 1e-9:
                got.append(e / e[0])
        rep[row] = got
    if not rep[1] or not rep[2]:
        return None, False
    (i3, z3), (i4, z4) = (wg.peak_ipi_from_rep(list(np.mean(rep[r], 0))) for r in (1, 2))
    i34, z34 = wg.peak_ipi_from_rep(list(np.mean(rep[1] + rep[2], 0)))
    return i34, z34 >= wg.IPI_Z34_MIN and z3 >= wg.IPI_ZCH_MIN and z4 >= wg.IPI_ZCH_MIN and abs(i3 - i4) <= wg.IPI_CH_AGREE_MS


def rows(c):
    """Kept runs of a click list, as T-1090 keeps them."""
    return [r for r in ac.table(c) if r[5] in ("coda", "three") and r[6] <= wg.CLEAN_STRAY]


# ------------------------------------------------------------------ moving a coda
def windows(c, shift_s=0.0):
    """Samples to copy for each click and hydrophone: (row, first, last), seconds as in the table."""
    for t in c["click_times"]:
        for row, late in ((0, c["delay_ms"] / 1000), (1, 0.0), (2, 0.0)):
            a = round((t + late + CUT[0] + shift_s) * FS)
            yield row, a, a + round((CUT[1] - CUT[0]) * FS)


def taper():
    n, e = round((CUT[1] - CUT[0]) * FS), round(EDGE * FS)
    w = np.ones(n)
    w[:e] = 0.5 - 0.5 * np.cos(np.pi * (np.arange(e) + 0.5) / e)
    w[-e:] = w[:e][::-1]
    return w


def insert(run, donor, start, shift_s=0.0):
    """The sound round the new place, with the donor's clicks added. Returns it and the time of its first sample."""
    move = round((start - donor["start"]) * FS)
    last = start + donor["click_times"][-1] - donor["start"]
    a, b = math.floor((start - 3) * 2) / 2, math.ceil((last + 3) * 2) / 2
    a, b = a - (a - run.t0) % 0.5, b
    lo, hi = round((a - MARGIN - run.t0) * FS), round((b + MARGIN - run.t0) * FS)
    if lo < 0 or hi > run.x.shape[1]:
        return None
    y, w, z = run.x[:, lo:hi].astype(np.float32), taper(), round(run.t0 * FS)
    for row, i, j in windows(donor, shift_s):
        i, j = i - z, j - z
        if i < 0 or j > run.x.shape[1]:
            return None
        k = i - round(shift_s * FS) + move - lo
        y[row, k : k + len(w)] += w * run.x[row, i:j]
    return y, run.t0 + lo / FS, a, b


def found(run, y, y0, a, b):
    """Click list of the run with the piece from a to b found anew in the changed sound."""
    new = run.clicks(a, b, y, y0)
    c = np.concatenate([run.c[run.c[:, 0] < a], new, run.c[run.c[:, 0] >= b]])
    return c[(c[:, 0] >= a - 25) & (c[:, 0] < b + 25)]


def match(kept, start, delay, slack):
    return [r for r in kept if abs(r[0] - start) < slack and abs(r[3] - delay) < 0.3]


def result(site, run, y, y0, kept, host, donor):
    """Is the pair still in the table? Returns (host back, donor back, kind of the pair that is found, its lag)."""
    H, D = match(kept, host["start"], host["delay_ms"], 0.5), match(kept, donor["start"], donor["delay_ms"], 1.0)
    best = min(((abs(h[0] - host["start"]) + abs(d[0] - donor["start"]), i, j) for i, h in enumerate(H) for j, d in enumerate(D) if h is not d), default=None)
    if best is None:
        return bool(H), bool(D), None, math.nan
    out = []
    for r in (H[best[1]], D[best[2]]):
        gaps = r[7] * 1000
        times = r[0] + np.concatenate([[0], np.cumsum(r[7])])
        x, x0 = (y, y0) if times[0] - 0.02 > y0 and times[-1] + 0.03 < y0 + y.shape[1] / FS else (run.x, run.t0)
        out.append(site.coda(r[0], gaps, r[3], r[4], r[6], ipi(x, x0, times)))
    return True, True, kind_of_pair(*out), abs(H[best[1]][0] - D[best[2]][0])


# ------------------------------------------------------------------ the pairs to copy
def usable(run, c):
    """Inside the sound that was read, and no click of another direction inside the pieces that are cut out."""
    t = np.array(c["click_times"])
    if t[0] < run.t0 + 5 or t[-1] > run.end - 5:
        return False
    near = run.c[(run.c[:, 0] > t[0] - 0.1) & (run.c[:, 0] < t[-1] + 0.1)]
    other = near[np.abs(near[:, 2] - c["delay_ms"]) > 0.3, 0]
    return not any(((other > u + CUT[0] - 0.001) & (other < u + CUT[1])).any() for u in t)


def room(run, c, start):
    """Nothing else from the donor's direction where it is put: none within 1.5 of its longest gaps, as the finder asks."""
    wide = ac.ALONE * max(c["gaps_ms"]) / 1000 + 0.05
    last = start + c["click_times"][-1] - c["start"]
    q = run.c[(run.c[:, 0] > start - wide) & (run.c[:, 0] < last + wide)]
    return not (np.abs(q[:, 2] - c["delay_ms"]) <= 0.15).any()


def templates(site, runs):
    """(run, host, donor) for every two codas of one leg 10 to 60 s apart. Both orders."""
    out = []
    for run in runs:
        some = [c for c in site.codas if run.t0 <= c["start"] < run.end and usable(run, c)]
        for a in some:
            out += [(run, a, b) for b in some if a is not b and a["leg"] == b["leg"] and FAR_LAG[0] <= abs(a["start"] - b["start"]) <= FAR_LAG[1]]
    return out


def draw(site, rng, run, host, donor, window, want):
    """A new start for the donor in this window round the host, or None."""
    for _ in range(30):
        start = host["start"] + rng.uniform(*window) * rng.choice([-1, 1])
        d = moved(site, donor, start)
        if d and run.t0 + 6 < start < run.end - 9 and kind_of_pair(host, d) == want and room(run, donor, start):
            return d
    return None


# ------------------------------------------------------------------ planting
def quiet_shift(run, c):
    """A shift of the cuts, s, that holds no listed click of any direction on any of the three hydrophones, or None."""
    near = run.c[(run.c[:, 0] > c["start"] - 1) & (run.c[:, 0] < c["click_times"][-1] + 1)]
    heard = np.concatenate([near[:, 0], near[:, 0] + near[:, 2] / 1000])
    for s in (0.03, -0.03, 0.045, -0.045, 0.06, -0.06, 0.08, -0.08, 0.1, -0.1):
        spans = [(i / FS, j / FS) for _, i, j in windows(c, s)]
        if not any(((heard > i - 0.003) & (heard < j)).any() for i, j in spans):
            return s
    return None


def shares(site, t, want):
    """Pairs 3 to 10 s apart that T-1475 (T-1090 for two groups) counted on each leg: so many plants go there."""
    if want == "groups":
        n = {}
        by = {}
        for c in site.codas:
            by.setdefault(c["leg"], []).append(c)
        for leg, some in by.items():
            n[leg] = sum(LOCAL[0] <= abs(a["start"] - b["start"]) < LOCAL[1] and kind_of_pair(a, b) == want for i, a in enumerate(some) for b in some[i + 1 :])
    else:
        n = {}
        for q in wg.collect_within_pairs(site.codas)[0]:
            if q["distinct_combined"] and LOCAL[0] <= q["dt"] < LOCAL[1] and ("close" if q["d_brg"] < SPLIT else "wide") == want:
                n[q["leg"]] = n.get(q["leg"], 0) + 1
    here = {a["leg"] for _, a, _ in t}
    return {k: v for k, v in n.items() if k in here}


FIELDS = "what arm leg block host donor start lag apart host_back donor_back found lag_found kept".split()


def plant(site, runs, each, arms=("near", "local", "background"), seed=SEED):
    """The planned run. One line for each coda that was put into the sound."""
    t = templates(site, runs)
    for q, want in enumerate(each):
        of = {}
        for x in t:
            if kind_of_pair(x[1], moved(site, x[2], x[1]["start"] + 2.0)) == want:
                of.setdefault(x[1]["leg"], []).append(x)
        n = {k: v for k, v in shares(site, t, want).items() if k in of}
        for leg in sorted(n):
            rng = np.random.default_rng((seed, q, list(wg.LEGS).index(leg)))
            for _ in range(round(each[want] * n[leg] / sum(n.values()))):
                for _ in range(50):                         # a pair for which both windows have room
                    run, host, donor = of[leg][rng.integers(len(of[leg]))]
                    put = {w: draw(site, rng, run, host, donor, s, want) for w, s in (("near", NEAR), ("local", LOCAL))}
                    shift = quiet_shift(run, donor) if "background" in arms else 0.0
                    if put["near"] and put["local"] and shift is not None:
                        break
                else:
                    continue
                for arm in arms:
                    d = put["local" if arm == "local" else "near"]
                    new = insert(run, donor, d["start"], shift if arm == "background" else 0.0)
                    if new is None:
                        continue
                    y, y0, a, b = new
                    kept = rows(found(run, y, y0, a, b))
                    if arm == "background":
                        back, other, kind, lag = bool(match(kept, host["start"], host["delay_ms"], 0.5)), False, None, math.nan
                    else:
                        back, other, kind, lag = result(site, run, y, y0, kept, host, d)
                    lo, hi = LOCAL if arm == "local" else NEAR
                    yield dict(what=want, arm=arm, leg=leg, block=int(host["start"] // BLOCK), host=host["row_idx"], donor=donor["row_idx"], start=f"{d['start']:.4f}",
                               lag=f"{d['start'] - host['start']:.4f}", apart=f"{abs(wg.wrap_deg(host['bearing'] - d['bearing'])):.2f}", host_back=int(back), donor_back=int(other),
                               found=kind or "", lag_found=f"{lag:.4f}", kept=int(kind == want and lo <= lag < hi))


def made(runs, n, seed=SEED + 1):
    """The check of T-1090 once more with this program: its own made-up codas, one at a time, against real ones 15 degrees away or more."""
    out = []
    for run in runs:
        rng, real = np.random.default_rng((seed, run.r)), [(r[0], r[3]) for r in rows(run.c)]
        x = run.x[0:3, :].astype(np.float32)
        y = ac.bandpass(x)
        snr = ac.energy(y, WIRE[0])[0]
        peaks, _ = ac.find_peaks(snr, height=100, distance=1000)
        for p in peaks[np.argsort(snr[peaks])[::-1]]:
            if 300 < p < x.shape[1] - 300 and ac.match(y[1, p - 40 : p + 40], y[2, p - 78 : p + 78])[1] > 0.95:
                wave = x[1, p - 60 : p + 100] * np.hanning(160) ** 0.25
                wave = wave - wave.mean()
                break
        del x, y, snr
        angle = lambda d: math.degrees(math.acos(max(-1.0, min(1.0, -d * wg.SOUND_M_PER_MS / wg.ARM_M))))
        for _ in range(round(n * (run.end - run.t0) / sum(r.end - r.t0 for r in runs))):
            t = real[rng.integers(len(real))][0] + rng.uniform(-1.2, 1.2) if rng.random() < 0.5 else rng.uniform(run.t0 + 12, run.end - 15)
            if not run.t0 + 12 < t < run.end - 15:
                continue
            a = run.t0 + math.floor((t - run.t0 - 3) * 2) / 2
            b = a + 10
            lo, hi = round((a - MARGIN - run.t0) * FS), round((b + MARGIN - run.t0) * FS)
            z = run.x[:, lo:hi].astype(np.float32)
            z0 = run.t0 + lo / FS
            begun, _, _, delay, _ = ac.plant(z, WIRE, wave, rng, [t - z0])[0]
            begun += z0
            kept = [(r[0], r[3]) for r in rows(found(run, z, z0, a, b))]
            mine = [u for u, d in kept if abs(d - delay) < 0.3 and abs(u - begun) < 1]
            for u0, d0 in real:
                if abs(u0 - begun) < 10.5 and abs(angle(d0) - angle(delay)) >= 15:
                    still = [u for u, d in kept if abs(d - d0) < 0.3 and abs(u - u0) < 0.5]
                    lag = abs(mine[0] - still[0]) if mine and still else math.inf
                    for w, (lo_, hi_) in enumerate(((0.15, 1.0), LOCAL)):
                        out.append((w, int(begun // BLOCK), lo_ <= abs(begun - u0) < hi_, lo_ <= lag < hi_))
    return out


def sea(site, runs, seed=7):
    """A made-up sea for the rehearsal: the codas of the published table drawn with three clean pulses into white noise."""
    rng = np.random.default_rng(seed)
    with open(wg.CODAS_CSV, newline="") as f:
        table = [r for r in csv.DictReader(f) if r["kind"] in ("coda", "three")]
    spacing = {c["row_idx"]: c["ipi_34"] or 4.0 for c in site.codas}
    with open(wg.CODAS_CSV, newline="") as f:
        number = {(r["start"], r["delay_ms"]): i for i, r in enumerate(csv.DictReader(f))}
    f = np.arange(160) / FS
    one = (np.sin(2 * np.pi * 6000 * f) * np.exp(-(((f - 0.0012) / 0.0002) ** 2))).astype(np.float32)
    for run in runs:
        x = rng.normal(0, 200, run.x.shape).astype(np.float32)
        y = ac.bandpass(x[:, : 20 * FS])
        noise = np.median(ac.uniform_filter1d((y[[1, 2]] ** 2).mean(0), 25))
        pad = np.zeros((3, 4000), np.float32); pad[:, 2000:2160] = one
        unit = ac.uniform_filter1d(ac.bandpass(pad)[1] ** 2, 25).max()
        for r in table:
            t0 = float(r["start"])
            if not run.t0 + 2 < t0 < run.end - 6:
                continue
            size, gap = math.sqrt(noise * 10 ** (float(r["level_db"]) / 10) / unit), spacing.get(number[r["start"], r["delay_ms"]], 4.0)
            for u in t0 + np.concatenate([[0], np.cumsum([float(g) for g in r["gaps_ms"].split()])]) / 1000:
                for row, late in ((0, float(r["delay_ms"])), (1, 0.0), (2, float(r["delay_ms"]) / WIRE[2])):
                    for k, part in enumerate((1.0, 0.6, 0.35)):
                        i = round((u - run.t0 + (late + k * gap) / 1000) * FS) - 60
                        x[row, i : i + 160] += size * part * one
        run.x = np.clip(np.rint(x), -32768, 32767).astype(np.int16)
        run.c = np.concatenate([run.clicks(run.t0 + 60 * i, run.t0 + 60 * (i + 1)) for i in range(round((run.end - run.t0) / 60))])


def limits(whole, logs):
    """A ratio with 95% limits from the logarithms without one block each: Student's t for the blocks less one."""
    from scipy.stats import t
    logs, n = np.array(logs), len(logs)
    se = math.sqrt((n - 1) / n * ((logs - logs.mean()) ** 2).sum())
    w = t.ppf(0.975, n - 1) * se
    return math.exp(whole), math.exp(whole - w), math.exp(whole + w), se, n


def ratio(some, kept="kept", weight=None):
    """Share kept near over share kept 3 to 10 s away. weight: pairs that each class stands for, when classes are joined."""
    def k(rows_):
        out = []
        for arm in ("near", "local"):
            got = {}
            for r in rows_:
                if r["arm"] == arm:
                    got.setdefault(r["what"], []).append(int(r[kept]))
            out.append(sum((weight or {}).get(w, 1) * np.mean(v) for w, v in got.items()) / sum((weight or {}).get(w, 1) for w in got))
        return math.log(max(out[0], 1e-9) / out[1])
    return limits(k(some), [k([r for r in some if r["block"] != b]) for b in sorted({r["block"] for r in some})])


def ratio_made(out):
    def k(some):
        share = [sum(f for w, _, t, f in some if w == i) / sum(t for w, _, t, _ in some if w == i) for i in (0, 1)]
        return math.log(share[0] / share[1])
    return limits(k(out), [k([r for r in out if r[1] != b]) for b in sorted({b for _, b, _, _ in out})])


def reading(k, line):
    """The words of the plan for a ratio (value, lower limit, upper limit, ...) and the line that decides."""
    return "does not hide it" if k[1] > line else "can hide it" if k[2] < line else "undecided"


def power():
    """Made-up studies: blocks, hosts and plants differ by lot. How often is each word said for a true ratio? No data in it."""
    line, tries = published()["line"], 400
    legs = np.repeat([0, 1, 2, 3], (4, 3, 4, 3)); share = np.array([61, 21, 13, 14]) / 109
    print(f"line {line:.3f}. Of {tries} made-up studies, 1,500 plants in each window on 110 hosts in 14 blocks, share that says")
    for spread in (0.5, 1.0):
        for true in (0.45, 0.60, 0.70, 0.75, 0.80, 0.85, 0.90, 0.94):
            said = {}
            rng = np.random.default_rng((8, int(100 * true), int(10 * spread)))
            for _ in range(tries):
                host_leg = rng.choice(4, 110, p=share); block = np.array([rng.choice(np.flatnonzero(legs == g)) for g in host_leg]); own = rng.normal(0, 1, 110)
                loss = np.clip(true * np.exp(rng.normal(0, 0.12 * spread, 14)[block] + rng.normal(0, 0.15, 110)), 0, 1.05)     # blocks and hosts lose unlike shares of near pairs
                local = 1 / (1 + np.exp(-(2.2 + own))); near = np.clip(local * loss, 0, 1)
                h = rng.integers(0, 110, 1500)
                n1, n0 = rng.random(1500) < near[h], rng.random(1500) < local[h]; b = block[h]
                k = lambda q: math.log(max(n1[q].mean(), 1e-9) / n0[q].mean())
                x = limits(k(np.ones(1500, bool)), [k(b != j) for j in np.unique(b)])
                w = reading(x, line); said[w] = said.get(w, 0) + 1
            print(f"  true ratio {true:.2f}, blocks differ by {12 * spread:.0f}%: " + ", ".join(f"{w} {said.get(w, 0) / tries:.0%}" for w in ("does not hide it", "can hide it", "undecided")))


def published():
    """The numbers of T-1475, counted again from its tables by its own program, and the lines that follow from them."""
    site = Site(); pairs = [p for p in wg.collect_within_pairs(site.codas)[0] if p["distinct_combined"]]
    def j(pick, window=wg.NEAR_05): return wg.compute_J_jackknife([(p["dt"], p["blk"]) for p in pairs if pick(p)], window)
    close, wide, both = j(lambda p: p["d_brg"] < SPLIT), j(lambda p: p["d_brg"] >= SPLIT), j(lambda p: True)
    return dict(close=close, wide=wide, both=both, close_late=j(lambda p: p["d_brg"] < SPLIT, wg.NEAR_15), line=close[3] / wg.TAG_BENCHMARK, line_both=both[3] / 1.42, line_late=j(lambda p: p["d_brg"] < SPLIT, wg.NEAR_15)[3])


def rehearse(data):
    """Everything in a made-up sea: does the program work, and what does the finder's logic alone do? No real sound in it."""
    site, runs = load(data)
    sea(site, runs)
    print(f"made-up sea: {sum(len(rows(r.c)) for r in runs)} kept codas")
    got = list(plant(site, runs, {"close": 300, "wide": 200, "groups": 200}, seed=99))
    for want in ("close", "wide", "groups"):
        some = [r for r in got if r["what"] == want]
        near, local, other = ([r for r in some if r["arm"] == a] for a in ("near", "local", "background"))
        k = ratio(some)
        print(f"  {want}: {len(near)} plants, pair kept {np.mean([r['kept'] for r in near]):.3f} near, {np.mean([r['kept'] for r in local]):.3f} local, K {k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f}), {k[4]} blocks; host kept beside background alone {np.mean([r['host_back'] for r in other]):.3f}")


def timing(data):
    """How long a plant takes: the local window only, and nothing but the time is printed."""
    site, runs = load(data); a = time.time(); n = len(list(plant(site, runs, {"close": 40}, arms=("local",), seed=5))); print(f"{n} plants in {time.time() - a:.0f} s")


# ------------------------------------------------------------------ commands
def load(data):
    return Site(), [Run(data, r) for r in range(len(RUNS))]


def rebuild(data):
    site, runs = load(data)
    n = back = same = 0
    close, sure = [], 0
    for run in runs:
        table = rows(run.c)
        for c in site.codas:
            if run.t0 + 12 <= c["start"] < run.end - 5:
                n += 1
                m = match(table, c["start"], c["delay_ms"], 0.02)
                back += bool(m)
                same += any(r[2] == c["clicks"] and abs(r[0] - c["start"]) < 2e-4 and abs(r[3] - c["delay_ms"]) < 2e-3 for r in m)
                i, ok = ipi(run.x, run.t0, c["click_times"])
                sure += ok == c["reliable"]
                if ok and c["reliable"]:
                    close.append(abs(i - c["ipi_34"]))
        print(f"run {run.r + 1}: {run.t0 / 60:.2f} to {run.end / 60:.2f} min, {len(run.c)} clicks, {len(table)} kept codas of all directions")
    print(f"codas of groups A, C, D in this sound: {n}; found again {back}, with the same clicks, time and delay {same}")
    print(f"pulse spacing: relied on or not as published in {sure} of {n}; where both rely on it {np.mean(np.array(close) <= 0.02):.3f} of {len(close)} within .02 ms")


def supply(data):
    site, runs = load(data)
    t, n, hosts, blocks, who = templates(site, runs), {}, {}, {}, {}
    for run, a, b in t:
        k = kind_of_pair(a, moved(site, b, a["start"] + 2.0))
        n[k] = n.get(k, 0) + 1
        hosts.setdefault(k, set()).add(a["row_idx"]); blocks.setdefault(k, set()).add(int(a["start"] // BLOCK))
        who.setdefault(k, {}); who[k][a["leg"]] = who[k].get(a["leg"], 0) + 1
    for k in ("close", "wide", "groups"):
        print(f"{k}: {n[k]} ordered pairs 10 to 60 s apart, {len(hosts[k])} hosts, {len(blocks[k])} blocks of two minutes, by leg {who[k]}")


def selftest():
    rng, n = np.random.default_rng(1), int(20 * FS)
    x = rng.normal(0, 20, (3, n)).astype(np.float32)
    f = np.arange(160) / FS
    wave = (np.sin(2 * np.pi * 6000 * f) * np.exp(-(((f - 0.0012) / 0.0002) ** 2))).astype(np.float32) * 400
    def add(at, delay):
        for u in at:
            for ch, ms in ((1, 0.0), (2, delay / WIRE[2]), (0, delay)):
                k = round((u + ms / 1000) * FS) - 60
                x[ch, k : k + 160] += wave
    five = np.arange(5) * 0.2
    add(8 + five, 5.0); add(8.5 + five, 7.0)                # two callers 2 ms apart: both should stay
    clear = len(rows(ac.clicks(x, WIRE)[0]))
    x = rng.normal(0, 20, (3, n)).astype(np.float32)
    add(8 + five, 5.0); add(8.5 + five, 5.05)               # .05 ms apart: the finder makes one run of them
    tied = len(rows(ac.clicks(x, WIRE)[0]))
    print(f"made-up codas half a second apart: 2 ms between the callers, {clear} of 2 kept; .05 ms, {tied} of 2 kept")
    assert clear == 2 and tied < 2


def planned(data, out):
    """Stage 2. Writes one line for each plant, and one for each made-up coda and real coda of the check."""
    site, runs = load(data)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "made.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("window block put found".split()); w.writerows([a, b, int(c), int(d)] for a, b, c, d in made(runs, MADE) if c or d)
    with open(out / "plants.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n"); w.writeheader()
        for r in plant(site, runs, EACH): w.writerow(r)


def score(out):
    """The planned numbers, from the two tables alone."""
    with open(out / "plants.csv", newline="") as f: p = list(csv.DictReader(f))
    with open(out / "made.csv", newline="") as f: m = [(int(r["window"]), int(r["block"]), int(r["put"]), int(r["found"])) for r in csv.DictReader(f)]
    for r in p: r["kept"], r["any"] = int(r["kept"]), int(r["found"] in ("close", "wide") and (LOCAL[0] if r["arm"] == "local" else NEAR[0]) <= float(r["lag_found"]) < (LOCAL[1] if r["arm"] == "local" else NEAR[1]))
    old, show = published(), lambda k: f"{k[0]:.3f} ({k[1]:.3f} to {k[2]:.3f}), {k[4]} blocks"
    def new(j, k):                                          # T-1475's ratio as counted, divided by the share measured here
        se = math.hypot(j[1], k[3]); return f"{j[0] / k[0]:.3f} ({math.exp(math.log(j[0] / k[0]) - 1.96 * se):.3f} to {math.exp(math.log(j[0] / k[0]) + 1.96 * se):.3f})"
    k1, gap = ratio_made(m), None
    gap = abs(math.log(k1[0] / 0.938)); same = gap <= 1.96 * math.hypot(k1[3], 0.024 / 0.938)
    print(f"CHECK 1, made-up codas 15 degrees away or more, as T-1090 (0.938): {show(k1)}: {'agrees' if same else 'DOES NOT AGREE'}")
    close = [r for r in p if r["what"] == "close"]; n = {a: sum(r["arm"] == a for r in close) for a in ("near", "local", "background")}
    lost = 1 - np.mean([int(r["host_back"]) for r in close if r["arm"] == "background"]); enough = n["near"] >= 1200 and len({r["block"] for r in close}) >= 8 and np.mean([r["kept"] for r in close if r["arm"] == "local"]) >= 0.5
    print(f"CHECK 2, enough: {n['near']} plants near, {n['local']} local: {enough}. CHECK 3, hosts lost beside background alone: {lost:.3f}")
    k = ratio(close); word = reading(k, old["line"]); legs = {g: ratio([r for r in close if r["leg"] != g]) for g in sorted({r["leg"] for r in close})}
    hangs = [g for g, x in legs.items() if (x[0] > old["line"]) != (k[0] > old["line"])]
    print(f"THE RATIO, callers less than 4 degrees apart: {show(k)}. Line {old['line']:.3f}. Without one leg: " + ", ".join(f"{g} {x[0]:.3f}" for g, x in legs.items()))
    if not same or not enough: word = "no reading, a check failed"
    elif hangs: word = f"undecided, it hangs on leg {hangs}"
    elif word == "can hide it" and lost > 0.05: word = "undecided, the added background does part of it"
    print(f"READING: {word}")
    print(f"T-1475 at less than 4 degrees: {old['close'][0]:.3f} as counted, {old['close'][0] / 0.938:.3f} as published, {new(old['close'], k)} with the ratio measured here")
    print("WITHOUT A VOTE")
    wide, both = ratio([r for r in p if r["what"] == "wide"]), ratio([r for r in p if r["what"] in ("close", "wide")], "any", {"close": 117, "wide": 124})
    print(f"  4 degrees or more: {show(wide)}. T-1475 {old['wide'][0] / 0.938:.3f} becomes {new(old['wide'], wide)}")
    print(f"  all whales of one group: {show(both)}, line {old['line_both']:.3f}: {reading(both, old['line_both'])}. T-1475 {old['both'][0] / 0.938:.3f} becomes {new(old['both'], both)}")
    late = ratio([r for r in close if r["arm"] == "local" or abs(float(r["lag"])) >= 0.15]); print(f"  less than 4 degrees, .15 to 1 s: {show(late)}, line {old['line_late']:.3f}. T-1475 {old['close_late'][0] / 0.938:.3f} becomes {new(old['close_late'], late)}")
    print(f"  two groups, 15 degrees or more: {show(ratio([r for r in p if r['what'] == 'groups']))}")
    for name, f in (("less than 1.5 degrees", lambda r: float(r["apart"]) < 1.5), ("1.5 to 4", lambda r: 1.5 <= float(r["apart"]) < 4)): print(f"  {name}: {show(ratio([r for r in close if f(r)]))}")
    for what in ("close", "wide", "groups"):
        for arm in ("near", "local"):
            q = [r for r in p if r["what"] == what and r["arm"] == arm]; print(f"  {what}, {arm}: {len(q)} plants, pair kept {np.mean([r['kept'] for r in q]):.3f}, host back {np.mean([int(r['host_back']) for r in q]):.3f}, donor back {np.mean([int(r['donor_back']) for r in q]):.3f}")


def main():
    if sys.argv[1] in ("score", "power", "selftest"):
        return {"score": lambda: score(pathlib.Path(sys.argv[2])), "power": power, "selftest": selftest}[sys.argv[1]]()
    data, what = pathlib.Path(sys.argv[1]), sys.argv[2]
    {"fetch": fetch, "rebuild": rebuild, "supply": supply, "rehearse": rehearse, "timing": timing, "plant": lambda d: planned(d, pathlib.Path(sys.argv[3]))}[what](data)


if __name__ == "__main__":
    main()
