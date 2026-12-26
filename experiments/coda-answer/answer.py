#!/usr/bin/env python3
"""When another whale makes a coda, does a hunting sperm whale fall silent, change its pace, turn its head or turn towards the caller?
Every rule is in plan.md.

  answer.py list BLAKE-CODAS.csv CODAS.csv CALLERS.csv.gz BLAKE-CODAS-CLICKS.parquet HourlyPresenceSpreadsheets.zip
                                             make rows.csv from the lists of T-3099 and T-3090 and the hours in which JASCO marked sperm whales
  answer.py fetch FOLDER                     the click tables of @lemonleks, checked against inputs.csv; keeps the recordings with a coda
  answer.py gate FOLDER                      how many cases there are and what can be found: moved moments and planted answers only
  answer.py detector FOLDER                  what a detector would do that hears less while a coda lasts: moved moments only
  answer.py rehearse FOLDER                  the whole score with one of the moves in place of the true moments
  answer.py score FOLDER                     the planned score, once, not before 27 December 2026, 00:00 UTC

gate, detector and rehearse compute nothing within 20 s of a true moment.
"""
import argparse, collections, csv, datetime, gzip, hashlib, io, multiprocessing, os, pathlib, re, urllib.request, zipfile
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
LATER = "blake-codas-clicks"                                # clicks of the recordings that are not in the tables of T-2986
CLOSED, REAL = ("BLE2017-501", "BLE2018-508"), 0.70        # 8,000 samples a second: callers by the place and the hour only, and so many of them are sperm whales
SHEET = {"BLE2017-501": "ADEON1_2017-11", "BLE2018-508": "ADEON2_2018-06", "BLE2018-384": "ADEON3_2018-11", "BLE2019-705": "ADEON4_2019-10"}    # of JASCO's hourly list
TWIN = ("BLE2018-384", "20191028T143956Z")                 # from then on BLE2019-705 heard the same whales
KHZ = 4.6                                                  # centre of a click, below
NARROW, TWICE, APART, STEEP = 3.0, 6.0, 15.0, 70.0         # degrees: a train; no second start; listener from caller; no bearing beyond this height
COS3, COS6 = (np.cos(np.radians(x)) + 1e-9 for x in (NARROW, TWICE))    # exactly 3 degrees apart is not within 3 degrees, whatever the rounding
BEFORE, LEAST, REPEAT = 15.0, 8, 0.12                      # s of history; regular intervals in it; s between two clicks of one whale
PACE, REGULAR = (0.3, 2.0), 0.25                           # s; share of the median of the eleven intervals around
GAP, TIMES, AFTER, LONG = 4.0, 3.0, 4.0, 12.0              # a silence: s, own intervals, begins within s after the coda; a pause is not longer than
WAIT, JUMP, BOUT = 1.0, 0.3, 30.0                          # s to the second window; largest change of log pace; s without a coda before a bout
LOUD, HEARD = 10.0, 4                                      # turning the head: s of each window; clicks in it
REPLY, SAME = 30.0, 10.0                                   # a listener's own row like a coda: within s after the coda; within degrees
STEP, HALF, FEW, SPAN = 2.0, 10.0, 5, 60.0                 # course, as in T-3112: s of the grid; half a place; its clicks; s to the next place
MOVED, HIGH, ALL, RHO = 0.5, 60.0, 60, 0.3                 # degrees between two places; greatest height; clicks of a whale; share of the course before
MOVES, SEED, JOBS, TRIES = 999, 20261226, 6, 200
HIDE = 0, 3, 6, 10, np.inf                                 # detector: dB by which a coda lowers the other clicks of its seconds; all are lost
CRITICS = datetime.datetime(2026, 12, 27, tzinfo=datetime.timezone.utc)    # until then everybody can object to the plan, and nobody scores
AWAY = 20.0                                                # gate, detector and rehearse leave out moved rows within so many s of the true moment of any row
QUESTIONS = dict(silent="falls silent", pace="changes its pace", head="turns its head", course="turns towards the caller")
LIMIT = dict(silent=0.10, pace=0.06, head=0.7, course=0.25)    # what "no change" leaves open: share of listeners; pace; dB; share of whales that turn straight
COLUMNS = {"silent": (1, 0), "pause": (2, 0), "pace": (3, 4), "pace before": (5, 6), "head": (7, 8), "reply": (9, 0), "reply of the silent": (10, 1)}


# ------------------------------------------------------------------------------------------- the list
def unit(bearing, height):
    b, h = np.radians(np.asarray(bearing, float)), np.radians(np.asarray(height, float))
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def marked_hours(path):
    """The beginnings of the hours in which JASCO marked a sperm whale, by program or by hand, for each recorder"""
    out = {}
    with zipfile.ZipFile(path) as z:
        for recorder, season in SHEET.items():
            s = csv.DictReader(io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith(f"{season}_BLE.csv"))), encoding="utf-8", errors="replace")); t = next(c for c in s.fieldnames if c.startswith("Time") and "UTC" in c)
            some = [c for c in s.fieldnames if re.match(r"(Validated|Automated)SpermWhale", c)]; out[recorder] = [datetime.datetime.strptime(r[t], "%Y-%m-%d %H:%M") for r in s if any(r[c] == "1" for c in some)]
    return out


def make_list(blake, runs, scored, later, sheets):
    """All rows like a coda of both lists. marked: did JASCO mark a sperm whale in the hour of the row or in the one before or after? seen: who has looked at listeners at this true moment before. out: why a row is not asked."""
    hours = marked_hours(sheets); others = {(r["recorder"], r["day"]) for r in csv.DictReader(open(HERE.parent / "whale-minutes/days.csv")) if r["kind"] == "other"}
    runs = [r for r in csv.DictReader(open(runs)) if r["way"] == "forward"]; names = (*CLOSED, TWIN[0], "BLE2019-705"); out, seen = [], collections.defaultdict(list)
    seconds = {(n, r["recording"]): r["seconds"] for n in names for r in csv.DictReader(gzip.open(HERE.parent / f"whale-minutes/recordings/{n}.csv.gz", "rt"))}
    import duckdb
    for n, k, x in duckdb.sql(f"select distinct recorder, recording, seconds from '{later}'").fetchall(): seconds.setdefault((n, k), f"{x:g}")
    span = lambda r: (lambda t: (t[0], t[-1], len(t)))([float(x) for x in r["times"].split()]); whole = lambda r: (lambda a, g: (a, a + sum(g) / 1000, len(g) + 1))(float(r["second"]), [float(x) for x in r["gaps_ms"].split()])
    for r in runs:                                         # T-3090 looked at listeners after its rows at BLE2018-384
        if r["recorder"] == TWIN[0] and float(r["height"]) <= HIGH: seen[r["recorder"], r["recording"]].append(("T-3090", *whole(r)[:2], unit(r["bearing"], r["height"])))
    for r in csv.DictReader(gzip.open(scored, "rt")):      # T-3099 scored rows of its own rule. Its bearings are 90 degrees less than those of the tables
        seen[r["recorder"], r["recording"]].append(("T-3099", *span(r)[:2], unit(float(r["bearing"]) + 90, r["height"])))
    def add(r, times, caller, source, why):
        k, (a, z, n), d = (r["recorder"], r["recording"]), times, unit(r["bearing"], r["height"]); begins = datetime.datetime.strptime(k[1], "%Y%m%dT%H%M%SZ") + datetime.timedelta(seconds=a)
        marked = any(-7200 < (t - begins).total_seconds() < 3600 for t in hours[k[0]]); why = why or ("day of other animals" if (k[0], k[1][:8]) in others else "no sperm whale marked" if caller == "the place" and not marked else "" if k in seconds else "no clicks")
        before = "+".join(sorted({w for w, x, y, e in seen[k] if x < z and y > a and d @ e > np.cos(np.radians(SAME))})); out.append((*k, seconds.get(k, ""), f"{a:.3f}", f"{z:.3f}", n, r["bearing"], r["height"], caller, source, "yes" if marked else "no", before, why))
    for r in csv.DictReader(open(blake)):
        twin = r["recorder"] == TWIN[0] and r["recording"] >= TWIN[1]; add(r, span(r), r["shown_by"], r["source"], "not shown" if not r["shown_by"] else "no whale within 2 h" if float(r["hours"]) > 2 else "second recorder" if twin else "")
    for r in runs:
        if r["recorder"] in CLOSED: add(r, whole(r), "the place", "#3090", "")
    out.sort(key=lambda r: (r[0], r[1], float(r[3])))
    with open(HERE / "rows.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("recorder recording seconds first last clicks bearing height caller source marked seen out".split()); w.writerows(out)
    asked, ours = [r for r in out if not r[-1]], [r for r in out if r[9] == "#3170"]
    print(len(out), "rows. Asked:", dict(collections.Counter(r[0] for r in asked)), "| not asked:", dict(collections.Counter(r[-1] for r in out if r[-1])), "| asked and seen before by:", dict(collections.Counter(r[-2] or "nobody" for r in asked)))
    for m, text in (("yes", "with"), ("no", "without")): print(f"Rows of the rule of #3090 at the two later recorders {text} a sperm whale marked by JASCO: {sum(r[10] == m and bool(r[8]) for r in ours)} of {sum(r[10] == m for r in ours)} show pulses")


def read_list():
    out = collections.defaultdict(list)
    for r in csv.DictReader(open(HERE / "rows.csv")): out[r["recorder"], r["recording"]].append(r)
    return {k: v for k, v in out.items() if any(not r["out"] for r in v)}


def fetch(folder):
    """The clicks of a recording come from the first table in inputs.csv that has it: those of T-2986, one for each recorder, then the later one."""
    import duckdb
    folder.mkdir(parents=True, exist_ok=True); rows = read_list(); con = duckdb.connect(); con.sql("set memory_limit='600MB'"); con.sql("set threads=2"); kept = collections.defaultdict(dict)
    for r in csv.DictReader(open(HERE / "inputs.csv")):
        if not r["file"].endswith(".parquet"): continue
        path = folder / r["file"]
        if not path.exists(): urllib.request.urlretrieve(r["from"], path)
        if hashlib.sha256(path.read_bytes()).hexdigest() != r["sha256"]: raise SystemExit(f"{path.name}: not the file in inputs.csv")
        for name in sorted({k[0] for k in rows}):
            want = [k[1] for k in rows if k[0] == name and f"t/{k[1]}" not in kept[name]]; only = f"recorder = '{name}' and " if path.stem == LATER else ""
            if not want or path.stem not in (name, LATER): continue
            q = con.execute(f"""select recording, second::double t, bearing::double b, height::double h, loud::double l, coalesce(whale, -1)::int w from '{path}'
                where {only}khz < {KHZ} and not echo and recording in ({','.join('?' * len(want))}) order by recording, second""", want).fetchnumpy(); at = np.asarray(q["recording"])
            for stamp in np.unique(at): kept[name].update({f"{c}/{stamp}": np.asarray(q[c])[at == stamp] for c in "tbhlw"})
            print(f"{path.name}: {len(np.unique(at))} of the {len(want)} recordings still wanted at {name}")
    for name, out in kept.items(): np.savez_compressed(folder / f"{name}.npz", **out)


# ------------------------------------------------------------------------------------------- one recording
def regular(x):
    """Intervals within a quarter of the median of the eleven around them, fewer at the ends, that median between 0.3 and 2 s."""
    n = len(x)
    if not n: return np.zeros(0, bool)
    i, edge = np.arange(n), np.full(5, np.inf); w = np.sort(np.lib.stride_tricks.sliding_window_view(np.concatenate([edge, x, edge]), 11), 1)
    k = np.minimum(i, 5) + np.minimum(n - 1 - i, 5) + 1; m = (w[i, (k - 1) // 2] + w[i, k // 2]) / 2
    return (PACE[0] < m) & (m < PACE[1]) & (np.abs(x / m - 1) < REGULAR)


class Recording:
    def __init__(self, recorder, name, z, rows):
        self.recorder, self.name, self.rows, self.end = recorder, name, [r for r in rows if not r["out"]], float(rows[0]["seconds"]); col = lambda k, r: np.array([float(x[k]) for x in r])
        t, v, w = z[f"t/{name}"], unit(z[f"b/{name}"], z[f"h/{name}"]), z[f"w/{name}"]; self.clicks = t, v, z[f"l/{name}"]
        self.first, self.last, self.b = (col(k, self.rows) for k in ("first", "last", "bearing")); self.long, self.d = self.last - self.first, unit(self.b, col("height", self.rows))
        self.steep = np.abs(col("height", self.rows)) >= STEEP; self.every = col("first", rows), unit(col("bearing", rows), col("height", rows)); self.ends = col("last", rows)    # every row like a coda, asked or not
        self.bout = np.array([not ((self.every[0] < a) & (self.every[0] >= a - BOUT)).any() for a in self.first]); self.real = REAL if recorder in CLOSED else 1.0; self.sealed = True
        self.grid = np.arange(0, self.end + STEP, STEP); self.of = [(t[w == n], v[w == n]) for n in range(int(w.max()) + 1) if (w == n).sum() >= ALL]    # course: the whales of the table
        self.place = np.stack([self.places(*c) for c in self.of]) if self.of else np.zeros((0, len(self.grid), 3))

    def far(self, a):
        """While the true moments are sealed: is this moment far from all of them?"""
        return np.abs(np.asarray(a)[..., None] - self.every[0]).min(-1) >= AWAY if self.sealed else np.ones(np.shape(a), bool)

    def places(self, t, u):
        """Where a whale is every 2 s: the mean of its clicks from 10 s before to 10 s after, of five or more."""
        c = np.vstack([np.zeros(3), np.cumsum(u, 0)]); i, j = np.searchsorted(t, self.grid - HALF), np.searchsorted(t, self.grid + HALF, "right"); v = c[j] - c[i]; v[j - i < FEW] = np.nan
        with np.errstate(all="ignore"): return v / np.linalg.norm(v, axis=1, keepdims=True)

    def own(self, clicks, g, lo, hi):
        """Which clicks from lo to hi lie within 3 degrees of g, without those that follow another one of them within 120 ms."""
        t, v, _ = clicks; i, j = np.searchsorted(t, (lo, hi)); k = i + np.flatnonzero(v[i:j] @ g > COS3); return k[np.diff(t[k], prepend=-9.0) > REPEAT]

    def hunters(self, clicks, a):
        """Whales that click steadily in the 15 s before a, from these clicks alone: direction and pace."""
        t, v, _ = clicks; i, j = np.searchsorted(t, (a - BEFORE, a)); out = []
        if j - i <= LEAST: return out
        w = v[i:j]; near = w @ w.T > COS3; count, left = near.sum(1), np.ones(len(w), bool)
        while True:
            n = np.where(left, count, 0); k = int(n.argmax())
            if n[k] <= LEAST: return out
            g = np.median(w[near[k]], 0); g /= np.linalg.norm(g); q = t[self.own(clicks, g, a - BEFORE, a)]; x = np.diff(q); ok = regular(x)
            if ok.sum() >= LEAST:
                m = np.median(x[ok])
                if max(x.max(), q[0] - a + BEFORE) < max(GAP, TIMES * m) and a - q[-1] <= 2 * m: out.append((g, m))
            left &= w @ g <= COS6; left[k] = False

    def listeners(self, clicks, a, row):
        taken, out = [self.b[row]], []
        for g, m in self.hunters(clicks, a):
            b = np.degrees(np.arctan2(g[1], g[0])); clear = all(abs((b - c + 180) % 360 - 180) >= APART - 1e-6 for c in taken)
            if clear and abs(np.degrees(np.arcsin(g[2]))) < STEEP and g @ self.d[row] <= np.cos(np.radians(APART)) + 1e-9: taken.append(b); out.append((g, m))
        return out

    def silence(self, clicks, g, m, a, z):
        """Length of the first long silence that begins between the last click before a and 4 s after z. 0: none."""
        q = clicks[0][self.own(clicks, g, a - BEFORE, z + AFTER + LONG + 1)]; k = max(np.searchsorted(q, a) - 1, 0); x = np.diff(np.r_[q[k:], np.inf])
        hit = np.flatnonzero((x >= max(GAP, TIMES * m)) & (q[k:] <= z + AFTER)); return x[hit[0]] if len(hit) else 0.0

    def tempo(self, clicks, g, lo):
        x = np.diff(clicks[0][self.own(clicks, g, lo, lo + BEFORE)]); x = x[regular(x)]; return np.log(np.median(x)) if len(x) >= LEAST else np.nan

    def level(self, clicks, g, lo):
        k = self.own(clicks, g, lo, lo + LOUD); return np.median(clicks[2][k]) if len(k) >= HEARD else np.nan

    def replies(self, g, a):
        """Does a row like a coda from the listener's own direction begin within 30 s after a?"""
        t, v = self.every; return ((t > a) & (t <= a + REPLY) & (v @ g > np.cos(np.radians(SAME)))).any()

    def starts(self, move, early):
        a = (self.first + move) % self.end - early * (self.long + AFTER + LONG); return a, ~self.steep & self.far(a) & (a >= BEFORE) & (a + (1 + early) * (self.long + AFTER + LONG) <= self.end)

    def planted(self, move, kind, share, size, rng):
        """The clicks as they would be if so many listeners fell silent for 4 to 30 s (silent) or became louder or fainter by so many dB for 30 s (head). A click fainter than every one in the table is lost."""
        t, v, l = self.clicks; floor = l.min(); a, fits = self.starts(move, False)
        for i in sorted(np.flatnonzero(fits), key=lambda i: a[i]):
            if rng.random() >= self.real: continue
            for g, m in self.listeners((t, v, l), a[i], i):
                if rng.random() >= share: continue
                on = a[i] + 3 * rng.random(); off = on + (np.exp(rng.uniform(np.log(4), np.log(30))) if kind == "silent" else 30); hit = (t >= on) & (t <= off) & (v @ g > COS3)
                if kind == "head": l = l + hit * size * rng.choice([-1, 1])
                stay = ~hit if kind == "silent" else l >= floor; t, v, l = t[stay], v[stay], l[stay]
        return t, v, l

    def deafened(self, move, db):
        """The clicks as a detector would give them that hears less while a coda lasts. Every row like a coda, asked or not, moves with the rest. In each whole second that it touches, all clicks 6 degrees or more from its direction are so many dB fainter. What sinks below the faintest click of the table is lost."""
        t, v, l = self.clicks; hit = np.zeros(len(t), bool); second = np.floor(t)
        for a, z, d in zip(self.every[0], self.ends, self.every[1]): b = (a + move) % self.end; hit |= (second >= np.floor(b)) & (second <= np.floor(b + z - a)) & (v @ d <= COS6)
        stay = np.where(hit, l - db, l) >= l.min(); return t[stay], v[stay], np.where(hit, l - (db if np.isfinite(db) else 0), l)[stay]

    def look(self, move, early=False, clicks=None):
        """Every listener at every row: row, its beginning, direction, pace, silence, change of loudness, change of pace and the one before, own row like a coda.
        early: as if the coda had ended 16 s before it began, so that nothing after its beginning enters."""
        clicks = clicks or self.clicks; start, fits = self.starts(move, early)
        for i in np.flatnonzero(fits):
            a, z = start[i], start[i] + self.long[i]
            for g, m in self.listeners(clicks, a, i):
                loud = self.level(clicks, g, z + WAIT) - self.level(clicks, g, a - LOUD); now = old = np.nan
                if self.bout[i] and not early:
                    p = self.tempo(clicks, g, a - BEFORE); now = self.tempo(clicks, g, z + WAIT) - p
                    if a >= 2 * BEFORE + WAIT: old = p - self.tempo(clicks, g, a - 2 * BEFORE - WAIT)
                yield i, a, g, m, self.silence(clicks, g, m, a, z), loud, now, old, self.replies(g, a)

    def steady(self, move, early=False, clicks=None):
        """Rows by COLUMNS. The listeners of one row are averaged for the pace."""
        out = np.zeros((len(self.rows), 11)); n = np.zeros((len(self.rows), 2))
        for i, _, _, _, s, loud, now, old, own in self.look(move, early, clicks):
            out[i, :3] += 1, s > 0, 0 < s <= LONG; out[i, 9:] += own, own and s > 0
            if np.isfinite(loud): out[i, 7:9] += abs(loud), 1
            for k, x in enumerate((now, old)):
                if abs(x) <= JUMP: out[i, 3 + 2 * k] += x; n[i, k] += 1
        out[:, 4], out[:, 6] = n[:, 0] > 0, n[:, 1] > 0; out[:, 3] /= np.maximum(n[:, 0], 1); out[:, 5] /= np.maximum(n[:, 1], 1); return out

    def courses(self, x):
        """x: moves by rows, the moments. Score of each whale of the table, nan where it cannot be told: moves by rows by whales."""
        s, n = int(SPAN / STEP), len(self.grid); i = np.round(x / STEP).astype(int); inside = (i - s >= 0) & (i + s < n) & self.far(x - self.long); i = np.where(inside, i, 0)
        if not self.of: return np.zeros((*x.shape, 0))
        a, p, z = (self.place[:, np.clip(i + k, 0, n - 1)].transpose(1, 2, 0, 3) for k in (-s, 0, s)); d = np.broadcast_to(self.d[None, :, None], p.shape); flat = lambda v: v - (v * p).sum(-1, keepdims=True) * p
        a, z, c = flat(a), flat(z), flat(d); la, lz, lc = (np.linalg.norm(v, axis=-1) for v in (a, z, c)); apart = np.degrees(np.arctan2(p[..., 1], p[..., 0])) - self.b[None, :, None]; short = np.sin(np.radians(MOVED))
        with np.errstate(all="ignore"):
            told = inside[..., None] & ~self.steep[None, :, None] & (la >= short) & (lz >= short) & (np.abs((apart + 180) % 360 - 180) >= APART) & (p[..., 2] <= np.sin(np.radians(HIGH)))
            return np.where(told, (z * c).sum(-1) / lz / lc + RHO * (a * c).sum(-1) / la / lc, np.nan)

    def straight(self, k, x, d):
        """The score of whale k if from moment x on it had swum at its own pace straight to d. Its clicks keep their scatter."""
        t, u = self.of[k]; i, j = np.searchsorted(t, (x - SPAN - HALF, x + SPAN + HALF)); t, u = t[i:j] - x, u[i:j]; span = lambda m: np.abs(t - m) <= HALF
        if min(span(m).sum() for m in (-SPAN, 0, SPAN)) < FEW: return np.nan
        p = u[span(0)].mean(0); p /= np.linalg.norm(p); e = d - (d @ p) * p; e /= np.linalg.norm(e); y = np.stack([u @ e, u @ np.cross(p, e)], 1); after = t >= -HALF
        v = np.polyfit(t[after], y[after], 1)[0]; y = y + (np.array([np.linalg.norm(v), 0]) - v) * np.clip(t, 0, None)[:, None]
        a, p, z = (y[span(m)].mean(0) for m in (-SPAN, 0, SPAN)); a, z = a - p, z - p; la, lz = np.linalg.norm(a), np.linalg.norm(z)
        return z[0] / lz + RHO * a[0] / la if min(la, lz) >= np.sin(np.radians(MOVED)) else np.nan


def votes(score):
    """Course: one vote for each whale and recording, the mean over the rows for which it can be told."""
    ok = np.isfinite(score); n = ok.sum(-2)
    with np.errstate(all="ignore"): return np.where(n > 0, np.where(ok, score, 0).sum(-2) / n, np.nan)


# ------------------------------------------------------------------------------------------- all recordings
def load(folder):
    rows, out = read_list(), []
    for name in sorted({k[0] for k in rows}):
        z = np.load(folder / f"{name}.npz"); out += [Recording(*k, z, r) for k, r in rows.items() if k[0] == name and f"t/{k[1]}" in z.files]
    return sorted(out, key=lambda r: r.name)


def encounters(data):
    """Recordings whose dates are at most two apart are one encounter: all recorders stood within a few kilometres of each other."""
    day = [datetime.datetime.strptime(r.name[:8], "%Y%m%d").toordinal() for r in data]; return np.cumsum([0] + [b - a > 2 for a, b in zip(day, day[1:])])


def measure(job):
    """One recording at its moves: what steady counts, and the course of every whale of the table."""
    r, moves, early = job; return np.stack([r.steady(m, early) for m in moves]), r.courses((r.last[None] + moves[:, None]) % r.end - early * SPAN)


def plant(job):
    r, moves, kind, share, size, seed = job; return np.stack([r.steady(m, clicks=r.planted(m, kind, share, size, np.random.default_rng((seed, k)))) for k, m in enumerate(moves)])


def deafen(job):
    r, moves = job; return np.stack([[r.steady(m, clicks=r.deafened(m, db)).sum(0) for m in moves] for db in HIDE])


def table(got, group, question, rows=None):
    """Moves by encounters by (sum, number). rows: which rows count, one mask for each recording."""
    out = np.zeros((len(got[0][0]), max(group) + 1, 2))
    for k, ((s, c), e) in enumerate(zip(got, group)):
        use = np.ones(s.shape[1], bool) if rows is None else rows[k]
        if question == "course": v = votes(c[:, use]) if use.any() else np.zeros((len(s), 0)); out[:, e] += np.stack([np.nansum(v, 1), np.isfinite(v).sum(1)], 1)
        else: out[:, e] += s[:, use][:, :, COLUMNS[question]].sum(1)
    return out


def judge(real, null, without=None):
    """What is seen less the usual value of each encounter under the moves. p from the moves, two-sided. 95% interval: one encounter left out at a time, never narrower than the moves give."""
    from scipy.stats import t as student
    if without is not None: real, null = np.delete(real, without, 0), np.delete(null, without, 1)
    n = null[..., 1].sum(0); usual = np.where(n > 0, null[..., 0].sum(0) / np.maximum(n, 1), null[..., 0].sum() / max(n.sum(), 1)); part = lambda q: q[..., 0] - q[..., 1] * usual; cases = max(real[:, 1].sum(), 1)
    x, chance = part(real).sum() / cases, part(null).sum(1) / np.maximum(null[..., 1].sum(1), 1); used = np.flatnonzero(real[:, 1]); e = len(used)
    left = np.array([(part(real).sum() - part(real)[j]) / max(real[:, 1].sum() - real[j, 1], 1) for j in used]); knife = np.sqrt((e - 1) / e * ((left - left.mean()) ** 2).sum()) if e > 1 else np.inf
    half = student.ppf(0.975, max(e - 1, 1)) * max(knife, chance.std())
    return dict(n=real[:, 1].sum(), e=e, x=x, low=x - half, high=x + half, p=(1 + (np.abs(chance) >= abs(x) - 1e-12).sum()) / (1 + len(null)), usual=(real[:, 1] * usual).sum() / cases, sd=chance.std())


def draw(data, sealed=False):
    """The moves: any point of the circle of each recording. sealed: another set, of moves that bring no row within 20 s of a true moment, where there are enough of them."""
    rng, out = np.random.default_rng(SEED + sealed), []
    for r in data:
        m = rng.uniform(0, r.end, MOVES * (12 if sealed else 1))
        if sealed: clear = m[r.far((r.first + m[:, None]) % r.end).all(1)]; m = clear if len(clear) >= MOVES else m
        out.append(m[:MOVES])
    return out


def limits(null):
    """One turn straight to the caller scores 0.95 (T-3112); the usual score is taken off."""
    one = 0.95 - null["course"][..., 0].sum() / null["course"][..., 1].sum(); return LIMIT | dict(course=LIMIT["course"] * one)


def holm(p):
    """The p of the four questions, corrected together."""
    out, worst = {}, 0
    for rank, q in enumerate(sorted(p, key=p.get)): worst = max(worst, min(1, (len(p) - rank) * p[q])); out[q] = worst
    return out


def half(other, main): return other["x"] * main["x"] > 0 and abs(other["x"]) >= abs(main["x"]) / 2


def gate(data, group, pool):
    """What can be found, at moved moments: with all callers, and with those alone whose pulses were seen."""
    moves = draw(data, True); got = pool.map(measure, [(r, m, False) for r, m in zip(data, moves)], chunksize=1); sets = None, [np.full(len(r.rows), r.recorder not in CLOSED) for r in data]
    null = [{q: table(got, group, q, rows) for q in (*QUESTIONS, "pause")} for rows in sets]; limit = limits(null[0]); first = [next(r.name[:8] for r, g in zip(data, group) if g == e) for e in range(max(group) + 1)]
    print(f"Moved moments only. {len(data)} recordings, {sum(len(r.rows) for r in data)} rows, {len(first)} encounters", flush=True)
    for q, v in null[0].items():
        n = v[..., 1].mean(0); print(f"{q:7s}{n.sum():6.1f} cases in {(n >= 0.5).sum()} encounters, 20 or more in {(n >= 20).sum()}; largest " + ", ".join(f"{first[i]} {n[i]:.0f}" for i in np.argsort(-n)[:4]) + f"; after callers with pulses {null[1][q][..., 1].mean(0).sum():.0f}; usual {v[..., 0].sum() / v[..., 1].sum():+.3f}, SD of the moves {judge(v[0], v[1:])['sd']:.4f}" + (f"; limit {limit[q]:.3f}" if q in limit else ""))
    alone = {q: [judge(null[0][q][k], np.delete(null[0][q], k, 0))["p"] for k in range(MOVES)] for q in QUESTIONS}; wrong = np.mean([min(holm({q: alone[q][k] for q in QUESTIONS}).values()) <= 0.05 for k in range(MOVES)])
    print(f"If nothing happens, one of the four corrected p is .05 or less at {wrong:.1%} of {MOVES} moves")
    print(f"\nPlanted answers, {TRIES} tries each, p counted four times. Callers known by the place and the hour are real in {REAL:.0%}\n{'':54s}on average | a change is read | and its interval leaves out 0 | no change larger than the limit | a change, callers with pulses alone")

    def tries(q, words, make):
        c, size, real = np.zeros((2, 3)), [], [make(rows, null[s][q]) for s, rows in enumerate(sets)]
        for k in range(TRIES):
            others = [np.delete(null[s][q], k, 0) for s in (0, 1)]; seen = [judge(real[s][k], others[s]) for s in (0, 1)]; size.append(seen[0]["x"])
            for s, j in enumerate(seen):
                found = 4 * j["p"] <= 0.05 and half(judge(real[s][k], others[s], int(np.argmax(real[s][k][:, 1]))), j) and half(seen[1], j)
                c[s] += found, found and j["low"] * j["high"] > 0, j["p"] > 0.05 and max(-j["low"], j["high"]) <= limit[q]
        print(f"  {q:7s}{words:45s}{np.mean(size):+10.3f} | " + " | ".join(f"{x / TRIES:4.0%}" for x in (*c[0], c[1, 0])), flush=True)
    def clicks(kind, share, size):
        x = [(s, None) for s in pool.map(plant, [(r, m[:TRIES], kind, share, size, 1000 + k) for k, (r, m) in enumerate(zip(data, moves))], chunksize=1)]; return lambda rows, _: table(x, group, kind, rows)
    nothing = lambda rows, usual: usual[:TRIES]; real_share = np.array([next(r.real for r, g in zip(data, group) if g == e) for e in range(len(first))])
    for share in (0, 0.05, 0.10, 0.15): tries("silent", f"{share:.0%} of listeners fall silent for 4 to 30 s", clicks("silent", share, 0) if share else nothing)
    for share, size in ((0, 0), (0.05, 10), (0.10, 10), (0.10, 6), (0.20, 6)): tries("head", f"{share:.0%} of listeners {size} dB louder or fainter", clicks("head", share, size) if share else nothing)

    def slower(size):
        def make(rows, usual): out = usual[:TRIES].copy(); out[..., 0] += np.log(1 + size) * np.random.default_rng(SEED + 9).binomial(out[..., 1].astype(int), real_share); return out
        return make
    for size in (0, 0.03, 0.04, 0.05, 0.06, 0.08): tries("pace", f"all listeners {size:.0%} slower", slower(size))

    def straight(share):
        def make(rows, usual):
            rng, out = np.random.default_rng(SEED + 9), np.zeros((TRIES, len(first), 2))
            for i, (r, m, (_, c), e) in enumerate(zip(data, moves, got, group)):
                for k in range(TRIES if rows is None or rows[i].any() else 0):
                    v = votes(c[k])
                    for w in np.flatnonzero(np.isfinite(v) & (rng.random(len(v)) < share * r.real)):
                        new = [r.straight(w, (r.last[j] + m[k]) % r.end, r.d[j]) for j in np.flatnonzero(np.isfinite(c[k][:, w]))]; v[w] = np.nanmean(new) if np.isfinite(new).any() else np.nan
                    out[k, e] += np.nansum(v), np.isfinite(v).sum()
            return out
        return make
    for share in (0, 0.10, 0.20, 0.25, 0.30): tries("course", f"{share:.0%} of whales turn straight to the caller", straight(share))


def listing(data, moves, what):
    """What is found, listener by listener and whale by whale, so that a second program written from the plan can be compared."""
    say = lambda x, n=3: "" if not np.isfinite(x) else f"{x:.{n}f}"; angle = lambda g: (say(np.degrees(np.arctan2(g[1], g[0])), 1), say(np.degrees(np.arcsin(g[2])), 1)); one, two = [], []
    for r, (m,) in zip(data, moves):
        one += [(r.recorder, r.name, r.rows[i]["first"], say(a), *angle(g), say(p), f"{s:.3f}", say(loud, 2), say(now, 4), say(old, 4)) for i, a, g, p, s, loud, now, old, _ in r.look(m)]
        c = r.courses((r.last[None] + m) % r.end)[0]; at = np.round((r.last + m) % r.end / STEP).astype(int)
        two += [(r.recorder, r.name, r.rows[i]["first"], say((r.last[i] + m) % r.end), *angle(r.place[w, at[i]]), say(c[i, w], 4)) for i, w in zip(*np.nonzero(np.isfinite(c)))]
    for name, head, rows in (("listeners", "recorder recording first start bearing height pace silence loudness pace_change pace_change_before", one), ("courses", "recorder recording first end bearing height score", two)):
        with open(HERE / f"{what}-{name}.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head.split()); w.writerows(rows)


def aside(r):
    """Does a missing beat of a whale come from another side? Whales of the table, 20 s or more from every row like a coda. The three intervals before are within 10% of the median m of the eleven around, the next is 1.75 m or longer. The beat is due in its middle, or m after the last click if it is 2.25 m or longer. Clicks within 4% of m of that moment, and of the moments half a beat before and after.
    Regular intervals, beats missing, and how often a click from 15 degrees or more away came: when due, before, after."""
    t, v, _ = r.clicks; n = np.zeros(5)
    for q, u in r.of:
        x = np.diff(q)
        for i in range(5, len(x) - 5):
            m = np.median(x[i - 5:i + 6])
            if not PACE[0] <= m <= PACE[1] or np.abs(q[i] - r.every[0]).min() < AWAY: continue
            n[0] += abs(x[i] / m - 1) <= REGULAR
            if x[i] < 1.75 * m or (np.abs(x[i - 3:i] / m - 1) > 0.1).any(): continue
            beat = x[i] / 2 if x[i] < 2.25 * m else m; n[1] += 1
            for k, at in enumerate((q[i] + beat, q[i] + beat / 2, q[i] + beat * 1.5)): a, b = np.searchsorted(t, (at - 0.04 * m, at + 0.04 * m)); n[2 + k] += any(w @ u[i] <= np.cos(np.radians(APART)) for w in v[a:b])
    return n


def detector(data, pool):
    """If each coda made the detector deaf to the others for its seconds, how far would the usual values shift?"""
    got = sum(pool.map(deafen, [(r, m[:TRIES]) for r, m in zip(data, draw(data, True))], chunksize=1)); print(f"Moved moments only, {TRIES} moves. Every row like a coda, asked or not, lowers the other clicks of its seconds\n{'':8s}" + "".join(f"{'all lost' if db == np.inf else f'by {db} dB' if db else 'usual':>20s}" for db in HIDE))
    for q in ("silent", "pace", "head"):
        a, b = COLUMNS[q]; x = got[:, :, a].sum(1) / got[:, :, b].sum(1); print(f"{q:8s}" + "".join(f"{f'{v:+.4f}' if k == 0 else f'{v - x[0]:+.4f}':>10s}{f'({n:.0f})':>10s}" for k, (v, n) in enumerate(zip(x, got[:, :, b].mean(1)))))
    print("The first column is the usual value, the others what is added to it. In brackets the cases left.")
    beats, missing, due, before, after = sum(map(aside, data)); print(f"\nWrong directions: a caller heard from another side would pass for a listener that falls silent at its own coda.\n{beats:.0f} regular intervals of the whales of the tables, {missing:.0f} beats missing after steady ones. A click from {APART:.0f} degrees or more away comes when the beat is due {due:.0f} times, half a beat before {before:.0f} times, half a beat after {after:.0f} times")


def reading(q, j, b, w, c, corrected, limit):
    """The first line of the table in plan.md that applies. j: the score; b: before the coda; w: without the largest encounter; c: after callers with pulses"""
    more = dict(silent=("falls silent more often", "falls silent less often"), pace=("clicks more slowly", "clicks faster"), head=("its loudness changes more", "its loudness changes less"), course=("turns towards the caller", "turns away from the caller"))
    if corrected > 0.05: return f"no change larger than the limit of {limit:.3f}" if j["p"] > 0.05 and max(-j["low"], j["high"]) <= limit else "cannot tell"
    if b["p"] <= 0.05 and half(b, j): return "already under way before the coda"
    if not half(w, j): return "a change in the largest encounter only"
    if not half(c, j): return "a change only after callers known by the place and the hour"
    return f"A CHANGE: {more[q][int(j['x'] < 0)]}" + ("" if j["low"] * j["high"] > 0 else ", in these encounters; it need not hold in others")


def score(data, group, pool, rehearsal=False):
    for r in data: r.sealed = rehearsal
    moves = draw(data, rehearsal); true, rest = [np.zeros(1) for _ in moves], moves
    if rehearsal: true, rest = [m[:1] for m in moves], [m[1:] for m in moves]
    listing(data, true, "rehearsal" if rehearsal else "score")
    run = lambda m, early: pool.map(measure, [(r, x, early) for r, x in zip(data, m)], chunksize=1); got, real, got2, real2 = run(rest, False), run(true, False), run(rest, True), run(true, True)
    both = lambda q, rows=None: (table(real, group, q, rows)[0], table(got, group, q, rows)); old = lambda q: both("pace before") if q == "pace" else (table(real2, group, q)[0], table(got2, group, q))
    mask = lambda f: [np.array([f(r, i) for i in range(len(r.rows))], bool) for r in data]; pulses = lambda r, i: r.recorder not in CLOSED
    main = {q: both(q) for q in QUESTIONS}; result = {q: judge(*main[q]) for q in QUESTIONS}; before = {q: judge(*old(q)) for q in QUESTIONS}; limit = limits({q: main[q][1] for q in QUESTIONS}); corrected = holm({q: result[q]["p"] for q in QUESTIONS})
    show = lambda j: f"{j['n']:.0f} cases, {j['e']} encounters: {j['x']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f}) beside the usual {j['usual']:+.4f}, p {j['p']:.3f}"
    print("REHEARSAL: one of the moves in place of the true moments. Nothing here is about codas, and a change below is a false alarm\n" if rehearsal else "The true moments\n")
    for q in QUESTIONS:
        j, b, w, c = result[q], before[q], judge(*main[q], without=int(np.argmax(main[q][0][:, 1]))), judge(*both(q, mask(pulses)))
        print(f"{q} ({QUESTIONS[q]}): {show(j)}, corrected {corrected[q]:.3f}\n  READING: {reading(q, j, b, w, c, corrected[q], limit[q])}\n  before the coda: {show(b)}\n  without the largest encounter: {show(w)}\n  after callers with pulses: {show(c)}")
    line = lambda name, q, rows=None: print(f"  {name}: {show(judge(*both(q, rows)))}" if both(q, rows)[0][:, 1].sum() >= 10 else f"  {name}: fewer than 10 cases")
    print("\nNo vote"); line("a pause of T-2256, not longer than 12 s", "pause"); line("the listener makes a row like a coda within 30 s", "reply"); line("the same, of those that fall silent", "reply of the silent")
    for name, f in {"callers by the place": lambda r, i: not pulses(r, i), "first coda of a bout": lambda r, i: r.bout[i], "moments never looked at before": lambda r, i: not r.rows[i]["seen"]}.items():
        for q in QUESTIONS:
            if (name, q) != ("first coda of a bout", "pace"): line(f"{name}, {q}", q, mask(f))
    print("\nEncounter by encounter: cases and what is seen less the usual"); first = [next(r.name[:8] for r, g in zip(data, group) if g == e) for e in range(max(group) + 1)]
    for e, name in enumerate(first):
        one = lambda q: judge(main[q][0][[e]], main[q][1][:, [e]]); print(f"  {name} " + ", ".join(f"{q} {main[q][0][e, 1]:.0f} {one(q)['x']:+.3f}" if main[q][0][e, 1] else f"{q} 0" for q in QUESTIONS))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("step", choices=("list", "fetch", "gate", "detector", "rehearse", "score")); p.add_argument("path", nargs="+", type=pathlib.Path); a = p.parse_args()
    if a.step == "list": return make_list(*a.path)
    if a.step == "fetch": return fetch(a.path[0])
    if a.step == "score" and datetime.datetime.now(datetime.timezone.utc) < CRITICS: raise SystemExit(f"Not before {CRITICS:%d %B %Y, %H:%M} UTC: see plan.md")
    data = load(a.path[0]); group = encounters(data)
    with multiprocessing.Pool(JOBS) as pool: gate(data, group, pool) if a.step == "gate" else detector(data, pool) if a.step == "detector" else score(data, group, pool, a.step == "rehearse")


if __name__ == "__main__": main()
