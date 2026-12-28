#!/usr/bin/env python3
"""Does a hunting whale turn towards a neighbour that has just fallen silent?

  silent.py fetch FOLDER NAME ... [--keep]   download the tables of T-2986, check them and keep the clicks we use
  silent.py gate  FOLDER NAME ... [--late SECONDS]   what the test can find: silences moved in time and planted turns only
  silent.py score FOLDER NAME ... [--weeks FILE]   the planned score (plan.md), and a table by week

A name is one of the 32 recorders in inputs.csv. "tested" stands for the 31 recorders of the test, all but BLE2018-384.
gate never looks at the true moments. Every rule stands in the constants below and in words in plan.md.
"""
import argparse, csv, datetime, gzip, hashlib, io, pathlib, urllib.request
import numpy as np
from scipy.stats import t as student

HERE = pathlib.Path(__file__).parent
DEVELOPMENT = "BLE2018-384"
CLICKS = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"
TABLES = "https://raw.githubusercontent.com/lemonleks/whales2human/ec3e8f423492d92fe9789ec87dec7933ad46bde9/experiments/whale-minutes/"
FIT, ALL = 70, 60                                    # % of loud clicks that fit the array; clicks a whale needs in the recording
FIRST = {"BLE2019-705": "20191115"}                  # first day used: the days before lie next to the development recorder's
QUIET, EARLIER, BUSY, USUAL = 8.0, 14, 20, (30, 10)  # s without a click; clicks before; clicks in the last 60 s; intervals looked at, and needed
ALONE = 4.0                                          # degrees: nobody clicks this close to the silent whale's direction meanwhile
FASTER = 0.9                                         # a speed-up: median of the last four intervals over the usual one is below this
STEP, HALF, FEW, SPAN = 2.0, 10.0, 5, 60.0           # moments on a grid of 2 s; a place is the mean direction within 10 s, 5 clicks or more; 60 s apart
APART, HIGH, MOVED = 15.0, 60.0, 0.5                 # degrees: of bearing between the two; greatest height; least way between two places
RHO = 0.3                                            # the score is the course after less this times the course before
NEAR, BACK = 1000.0, 2                               # m; a distance may be up to two minutes old
SHARES = ((0, 0.01, 0.02, 0.03, 0.04, 0.06, 0.1), (0, 0.02, 0.04, 0.06, 0.1, 0.15, 0.2), (0, 0.04, 0.06, 0.1, 0.15, 0.2, 0.3))  # of listeners that turn, tried for each question
QUESTIONS = ("any silence", "after a speed-up", "within 1,000 m")       # these three are corrected together (Holm). A fourth has no vote: silences without a speed-up


# ---------------------------------------------------------------- tables
def fetch(folder, name, pins, keep):
    import duckdb
    def get(url, key):
        path = folder / key.replace("/", "-")
        if not path.exists(): path.write_bytes(urllib.request.urlopen(url, timeout=300).read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[key]: raise SystemExit(f"{key}: not the file in inputs.csv")
        return path
    rows = lambda path: csv.DictReader(io.StringIO((gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()).decode()))
    fit = {r["recording"] for r in rows(get(TABLES + f"recordings/{name}.csv.gz", f"recordings/{name}.csv.gz")) if r["fit"] and float(r["fit"]) >= FIT}
    kind = {r["day"]: r["kind"] for r in rows(get(TABLES + "days.csv", "days.csv")) if r["recorder"] == name}
    codas = {r["recording"] for r in csv.DictReader(open(HERE / "left-out.csv")) if r["recorder"] == name}
    places = {}
    for r in rows(get(TABLES + f"minutes/{name}.csv.gz", f"minutes/{name}.csv.gz")):
        if r["range"] and r["depth"]: places.setdefault(r["recording"], []).append((int(r["whale"]), int(r["minute"]), float(r["range"]), float(r["depth"])))
    table = get(CLICKS + f"{name}.parquet", f"{name}.parquet")
    d = duckdb.sql(f"select recording, second::double as t, bearing::double as b, height::double as h, coalesce(whale, -1)::int as w from '{table}' where not echo and recording >= '{FIRST.get(name, '0')}' order by recording, second").fetchnumpy()
    r = d["recording"]; cut = np.r_[0, np.flatnonzero(r[1:] != r[:-1]) + 1, len(r)]; out, names, sperm = {}, [], []
    for a, z in zip(cut[:-1], cut[1:]):
        rec = str(r[a]); w = np.asarray(d["w"][a:z])
        if rec not in fit or kind.get(rec[:8]) == "other" or rec in codas or (w >= 0).sum() == 0 or (np.bincount(w[w >= 0]) >= ALL).sum() < 2: continue
        i = len(names); names.append(rec); sperm.append(kind.get(rec[:8]) == "sperm"); out[f"w{i}"] = w.astype("i2"); out[f"p{i}"] = np.array(places.get(rec, []), float).reshape(-1, 4)
        for k, form in (("t", "f8"), ("b", "f4"), ("h", "f4")): out[f"{k}{i}"] = np.asarray(d[k][a:z]).astype(form)
    np.savez_compressed(folder / f"{name}.npz", names=np.array(names), sperm=np.array(sperm, bool), **out); print(f"{name}: {len(names)} recordings with two whales or more", flush=True)
    if not keep: table.unlink()


# ---------------------------------------------------------------- one recording
def unit(bearing, height):
    b, h = np.radians(np.asarray(bearing, float)), np.radians(np.asarray(height, float))
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def silences(t, u, everyone, directions, end):
    """Last click, moment (8 s later), direction, last four intervals over the usual one. Nothing after the moment is used."""
    gaps = np.diff(np.r_[t, np.inf]); out = []
    for i in np.flatnonzero(gaps >= QUIET):
        if t[i] + QUIET > end or i < EARLIER or i + 1 - np.searchsorted(t, t[i] - 60) < BUSY: continue
        usual = gaps[max(0, i - USUAL[0]):i]; usual = usual[(usual > 0.2) & (usual < 3)]
        if len(usual) < USUAL[1]: continue
        d = u[np.searchsorted(t, t[i] - 20):i + 1].sum(0); d /= np.linalg.norm(d); a, z = np.searchsorted(everyone, t[i], "right"), np.searchsorted(everyone, t[i] + QUIET)
        if (directions[a:z] @ d >= np.cos(np.radians(ALONE))).any(): continue
        out.append((t[i], t[i] + QUIET, d, np.median(gaps[i - 4:i]) / np.median(usual)))
    return out


class Recording:
    def __init__(self, recorder, name, sperm, t, u, w, places):
        self.recorder, self.name, self.sperm, self.end, self.grid = recorder, name, sperm, t[-1], np.arange(0, t[-1] + STEP, STEP)
        numbers = [n for n in range(w.max() + 1) if (w == n).sum() >= ALL]; self.clicks = [(t[w == n], u[w == n]) for n in numbers]
        self.place = np.stack([self._places(*c) for c in self.clicks])
        found = [(*s, k) for k, c in enumerate(self.clicks) for s in silences(*c, t, u, self.end)]
        self.x = np.array([s[1] for s in found]); self.d = np.array([s[2] for s in found]).reshape(-1, 3); self.fast = np.array([s[3] < FASTER for s in found], bool); self.own = np.array([s[4] for s in found], int)
        known = {(int(a), int(b)): (r, z) for a, b, r, z in places}; self.near = np.zeros((len(found), len(numbers)), bool)
        def latest(k, x): return next((known[numbers[k], m] for m in range(int(x // 60), int(x // 60) - BACK - 1, -1) if (numbers[k], m) in known), None)
        for j, (c, x, d, _, own) in enumerate(found):
            for k in range(len(numbers)):
                p = self.place[k, min(int(round(x / STEP)), len(self.grid) - 1)]; one, two = latest(own, c), latest(k, x)
                if k == own or one is None or two is None or np.isnan(p[0]): continue
                flat = lambda v, r: r * v[:2] / np.linalg.norm(v[:2]); self.near[j, k] = np.hypot(np.linalg.norm(flat(d, one[0]) - flat(p, two[0])), one[1] - two[1]) <= NEAR

    def _places(self, t, u):
        c = np.vstack([np.zeros(3), np.cumsum(u, 0)]); i, j = np.searchsorted(t, self.grid - HALF), np.searchsorted(t, self.grid + HALF, "right"); v = c[j] - c[i]
        v[j - i < FEW] = np.nan; return v / np.linalg.norm(v, axis=1, keepdims=True)

    def courses(self, x):
        """For moments x (moves by silences): score of each whale, nan where it cannot be told; could be followed; was followed 60 s later."""
        s, G = int(SPAN / STEP), len(self.grid); i = np.round(x / STEP).astype(int); inside = (i - s >= 0) & (i + s < G); i = np.where(inside, i, 0)
        a, p, z = (self.place[:, np.clip(i + k, 0, G - 1)].transpose(1, 2, 0, 3) for k in (-s, 0, s)); d = np.broadcast_to(self.d[None, :, None], p.shape)
        across = lambda v: v - (v * p).sum(-1, keepdims=True) * p
        a, z, c = across(a), across(z), across(d); la, lz, lc = (np.linalg.norm(v, axis=-1) for v in (a, z, c))
        turn = np.degrees(np.arctan2(p[..., 1], p[..., 0]) - np.arctan2(d[..., 1], d[..., 0])); short = np.sin(np.radians(MOVED))
        could = inside[..., None] & (la >= short) & (np.abs((turn + 180) % 360 - 180) >= APART) & (p[..., 2] <= np.sin(np.radians(HIGH))) & (np.arange(len(self.clicks)) != self.own[:, None])
        told = could & (lz >= short)
        with np.errstate(all="ignore"): return np.where(told, (z * c).sum(-1) / lz / lc + RHO * (a * c).sum(-1) / la / lc, np.nan), could, could & np.isfinite(lz)

    def planted(self, k, x, d, late=0.0):
        """The score of whale k if from the moment on it had swum at its own pace straight to the silent whale. Its clicks keep their scatter."""
        t, u = self.clicks[k]; i, j = np.searchsorted(t, (x - SPAN - HALF, x + SPAN + HALF)); t, u = t[i:j] - x, u[i:j]; span = lambda m: np.abs(t - m) <= HALF
        if min(span(m).sum() for m in (-SPAN, 0, SPAN)) < FEW: return np.nan
        p = u[span(0)].mean(0); p /= np.linalg.norm(p); e = d - (d @ p) * p; e /= np.linalg.norm(e); y = np.stack([u @ e, u @ np.cross(p, e)], 1); after = t >= -HALF
        v = np.polyfit(t[after], y[after], 1)[0]; y = y + (np.array([np.linalg.norm(v), 0]) - v) * np.clip(t - late, 0, None)[:, None]
        a, p, z = (y[span(m)].mean(0) for m in (-SPAN, 0, SPAN)); a, z = a - p, z - p; la, lz = np.linalg.norm(a), np.linalg.norm(z)
        return z[0] / lz + RHO * a[0] / la if min(la, lz) >= np.sin(np.radians(MOVED)) else np.nan


def load(folder, names):
    out = []
    for name in names:
        z = np.load(folder / f"{name}.npz")
        for i, rec in enumerate(z["names"]):
            r = Recording(name, str(rec), z["sperm"][i], z[f"t{i}"], unit(z[f"b{i}"], z[f"h{i}"]), z[f"w{i}"], z[f"p{i}"])
            if len(r.x): out.append(r)
    return out


# ---------------------------------------------------------------- all recordings
def pick(r, question):
    """Which silences and listeners belong to a question: silences by whales."""
    every = np.ones((len(r.x), len(r.clicks)), bool); return (every, every & r.fast[:, None], r.near, every & ~r.fast[:, None])[question]


def votes(score, use):
    """One vote for each whale and recording: the mean over the silences for which it can be told."""
    ok = np.isfinite(score) & use; n = ok.sum(-2)
    with np.errstate(all="ignore"): return np.where(n > 0, np.where(ok, score, 0).sum(-2) / n, np.nan)


def weeks(recordings):
    key = [(r.recorder[:3], *datetime.date(int(r.name[:4]), int(r.name[4:6]), int(r.name[6:8])).isocalendar()[:2]) for r in recordings]; number = {k: i for i, k in enumerate(sorted(set(key)))}
    return [number[k] for k in key]


def judge(v, week, base):
    """Mean vote less that of the moves, two-sided p from the moves, 95% interval from leaving out one week at a time, never narrower than the moves give."""
    ok = np.isfinite(v); s, n = np.bincount(week[ok], v[ok]), np.bincount(week[ok]); s, n = s[n > 0], n[n > 0]; e = len(n); effect = s.sum() / n.sum() - base.mean()
    left = ((s.sum() - s) / (n.sum() - n)) if e > 1 else np.zeros(1); half = student.ppf(0.975, max(e - 1, 1)) * max(np.sqrt((e - 1) / e * ((left - left.mean()) ** 2).sum()), base.std())
    return dict(n=int(ok.sum()), weeks=e, effect=effect, low=effect - half, high=effect + half, p=(1 + (np.abs(base - base.mean()) >= abs(effect) - 1e-12).sum()) / (1 + len(base)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", choices=("fetch", "gate", "score")); p.add_argument("folder", type=pathlib.Path); p.add_argument("name", nargs="+"); p.add_argument("--keep", action="store_true"); p.add_argument("--moves", type=int, default=999); p.add_argument("--late", type=float, default=0.0); p.add_argument("--weeks", type=pathlib.Path)
    a = p.parse_args(); pins = {r["file"]: r["sha256"] for r in csv.DictReader(open(HERE / "inputs.csv"))}; every = sorted(k[:-8] for k in pins if k.endswith(".parquet"))
    names = [n for q in a.name for n in ([m for m in every if m != DEVELOPMENT] if q == "tested" else [q])]; a.folder.mkdir(parents=True, exist_ok=True)
    if a.what == "fetch":
        for n in names: fetch(a.folder, n, pins, a.keep)
        return
    data = load(a.folder, names); rng = np.random.default_rng(2986); week = np.concatenate([np.full(len(r.clicks), g) for r, g in zip(data, weeks(data))])
    print(f"{len(data)} recordings with a silence, {sum(len(r.x) for r in data)} silences, {sum(r.fast.sum() for r in data)} of them after a speed-up; {week.max() + 1} weeks; {a.moves} moves")
    shift = [rng.uniform(30, r.end - 30, a.moves) if r.end > 60 else np.zeros(a.moves) for r in data]; moved = [(r.x[None] + s[:, None]) % r.end for r, s in zip(data, shift)]
    null, told, followed = [[], [], [], []], [], np.zeros((2, 2))
    for r, x in zip(data, moved):
        score, could, there = r.courses(x); followed[1] += could.sum(), there.sum(); told.append(np.isfinite(score))
        for q in range(4): null[q].append(votes(score, pick(r, q)).astype("f4"))
    null = [np.hstack(v) for v in null]; base = [np.nanmean(v, 1) for v in null]; one = [0.95 - b.mean() for b in base]
    for q, title in enumerate(QUESTIONS): print(f"{title:17s} moved silences: {np.isfinite(null[q]).sum(1).mean():7.1f} listeners, mean score {base[q].mean():+.3f}, SD {base[q].std():.4f}")
    if a.what == "gate":
        first = np.cumsum([0] + [len(r.clicks) for r in data])
        for q, title in enumerate(QUESTIONS):
            line = []
            for share in SHARES[q]:
                hit = 0
                for _ in range(100):
                    m = rng.integers(a.moves); v = null[q][m].copy()
                    for w in np.flatnonzero(np.isfinite(v) & (rng.random(len(v)) < share)):
                        i = np.searchsorted(first, w, "right") - 1; r, k = data[i], w - first[i]
                        new = [r.planted(k, moved[i][m, j], r.d[j], a.late) for j in np.flatnonzero(told[i][m, :, k] & pick(r, q)[:, k])]; v[w] = np.nanmean(new) if np.isfinite(new).any() else np.nan
                    j = judge(v, week, base[q]); hit += j["p"] <= 0.05 / 3 and j["low"] * j["high"] > 0
                line.append(f"{share:.0%}: {hit}")
            print(f"{title:17s} planted share that turns straight to it{f' {a.late:.0f} s late' if a.late else ''}, found in % of tries:  " + "  ".join(line), flush=True)
        return
    result, now = {}, None
    for lag in (0, -60):
        true = [[], [], [], []]
        for r in data:
            score, could, there = r.courses((r.x + lag)[None]); followed[0] += (could.sum(), there.sum()) if not lag else (0, 0)
            for q in range(4): true[q].append(votes(score, pick(r, q))[0])
        true = [np.concatenate(v) for v in true]; result |= {(lag, q): judge(true[q], week, base[q]) for q in range(4)}; now = now if lag else true
    order = sorted(range(3), key=lambda q: result[0, q]["p"]); worst = 0
    for rank, q in enumerate(order): worst = max(worst, min(1, (3 - rank) * result[0, q]["p"])); result[0, q]["holm"] = worst
    for q, title in enumerate(QUESTIONS):
        j, b = result[0, q], result[-60, q]; toward = "towards" if j["effect"] > 0 else "away"
        reading = "too few to tell" if j["n"] < 100 or j["weeks"] < 8 else "not seen" if j["holm"] > 0.05 or j["low"] * j["high"] <= 0 else f"already under way ({toward})" if b["p"] <= 0.05 and b["effect"] * j["effect"] > 0 else f"TURNS {toward.upper()}"
        print(f"{title:17s} {j['n']} listeners, {j['weeks']} weeks: {j['effect']:+.4f} (95% {j['low']:+.4f} to {j['high']:+.4f}), p {j['p']:.3f}, corrected {j['holm']:.3f}: {reading}. At most {max(0, j['high']) / one[q]:.1%} turned straight to it. A minute earlier {b['effect']:+.4f}, p {b['p']:.3f}")
    # side rows, without a vote
    place = np.concatenate([np.full(len(r.clicks), r.recorder[:3]) for r in data]); old = {(r["recorder"], r["recording"]) for r in csv.DictReader(open(HERE / "seen.csv"))}; seen = np.concatenate([np.full(len(r.clicks), (r.recorder, r.name) in old) for r in data])
    sperm = np.concatenate([np.full(len(r.clicks), r.sperm) for r in data]); told = np.isfinite(now[0]); largest = np.bincount(week[told]).argmax()
    for title, k, q in (("Blake Escarpment", place == "BLE", 0), ("all other places", place != "BLE", 0), ("without the largest week", week != largest, 0), ("days marked as sperm whales", sperm, 0), ("not scored by T-1060 or T-1255", ~seen, 0), ("silences without a speed-up", week >= 0, 3)):
        if (np.isfinite(now[q]) & k).sum() < 20: print(f"side: {title}: fewer than 20 listeners"); continue
        j = judge(np.where(k, now[q], np.nan), week, np.nanmean(null[q][:, k], 1)); print(f"side: {title}: {j['n']} listeners, {j['weeks']} weeks: {j['effect']:+.4f} ({j['low']:+.4f} to {j['high']:+.4f}), p {j['p']:.3f}")
    if a.weeks:
        with open(a.weeks, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(("place", "first_recording", "recordings", "listeners", "score_less_chance"))
            first = np.concatenate([np.full(len(r.clicks), r.name) for r in data]); number = np.concatenate([np.full(len(r.clicks), i) for i, r in enumerate(data)])
            for g in np.unique(week[told]): k = told & (week == g); w.writerow((place[k][0], sorted(first[k])[0], len(np.unique(number[k])), k.sum(), f"{now[0][k].mean() - base[0].mean():+.3f}"))
    print("followed 60 s later: {:.1%} of {:.0f} at the true moments, {:.1%} at moved ones".format(followed[0, 1] / followed[0, 0], followed[0, 0], followed[1, 1] / followed[1, 0]))


if __name__ == "__main__": main()
