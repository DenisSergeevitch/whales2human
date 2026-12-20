"""Independent waveform reconstruction. The analyst had only shuffled primary packets and timing limits."""

import csv
import io
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256

import numpy as np
from scipy import ndimage, signal
from signals import HERE, verify
from tetra import slices

FS, MS, PAD = 100000, 100, 400
SOS = signal.butter(4, [3500, 20000], btype="bandpass", fs=FS, output="sos")
SHIFTS = (0, 731100, -731100, 1707300, -1707300, 2991700, -2991700)


def packets(out):
    # Recover the exact, shuffled challenge, without committing any pressure values.
    verify(HERE / "blind-plan.md", "fa71bc0a27aee9ab1d82fd1d138145886b160f25519fea75f43ad2cb9e8f9e49")
    order = list(map(int, (HERE / "case-order.txt").read_text().split()))
    with (out / "test-buoy-40-cases.csv").open() as f:
        raw = [(r["file"], r["b"], r["a"], r["next"]) for r in csv.DictReader(f) if r["status"] == "scored"]
    if sorted(order) != list(range(len(raw))):
        raise ValueError("Unexpected test sample")
    table = io.StringIO()
    w = csv.writer(table, lineterminator="\n")
    w.writerow(["recording", "B_history", "A_history", "B_target"])
    groups = defaultdict(list)
    for i, k in enumerate(order, 1):
        w.writerow(raw[k])
        key, b, a, end = raw[k]
        ta = tuple(map(int, a.split()))
        tb = tuple(map(int, b.split())) + (int(end),)
        assert len(ta) == 4 and len(tb) == 5 and min(np.diff(ta)) > 25000 and min(np.diff(tb)) > 25000
        groups[key].append((i, ta, tb))
    if (
        sha256(table.getvalue().encode()).hexdigest()
        != "1a3d0111c794c6d3ca904c0b763a4e0f7ec4f5d8f2eb179944a7cc0aa2c38c2f"
    ):
        raise ValueError("Different primary challenge")
    return groups


def source(path):
    x = np.memmap(path, mode="r", dtype="<f4").reshape(4, -1)
    assert len(x[0]) % 50000 == 0
    return x


def bp(x):
    return signal.sosfiltfilt(SOS, x, axis=-1)


def power(x):
    return ndimage.uniform_filter1d(x * x, 25, axis=-1)


def find_peaks(top):
    n = len(top)
    # Chunks have 4 ms extra real data at each end, far above filter settling time.
    e = np.empty(n, np.float32)
    for i in range(0, n, 500000):
        a = max(0, i - PAD)
        b = min(n, i + 500000)
        y = bp(top[a : b + PAD].astype("f8"))
        if not np.isfinite(y).all():
            raise RuntimeError("invalid pressure")
        e[i:b] = np.maximum(0, power(y)[i - a : b - a])
    # Height before distance selection to avoid retaining all local maxima.
    blocks = e.reshape(-1, 50000)
    med = np.median(np.sqrt(blocks), axis=1)
    assert np.min(med) > 0
    peaks = []
    for i, row in enumerate(blocks):
        lo, hi = i * 50000, (i + 1) * 50000
        sl = max(0, lo - 1)
        v = signal.find_peaks(e[sl : hi + 1], height=(3 * med[i]) ** 2)[0] + sl
        peaks.append(v[(v >= lo) & (v < hi)])
    idx = np.concatenate(peaks)
    idx = idx[(idx >= PAD) & (idx < n - PAD)]
    if not len(idx):
        return idx
    # resolve peaks closer than 1.20 ms in favour of greater RMS
    sel = np.ones(len(idx), bool)
    for k in np.argsort(-e[idx], kind="stable"):
        if sel[k]:
            i, j = k - 1, k + 1
            while i >= 0 and idx[k] - idx[i] < 120:
                sel[i] = False
                i -= 1
            while j < len(idx) and idx[j] - idx[k] < 120:
                sel[j] = False
                j += 1
    return idx[sel]


def ncc(template, search, absmax=False):
    """Uncentered cosine for zero-bandpassed signals. One or many templates."""
    w = template.shape[-1]
    windows = np.lib.stride_tricks.sliding_window_view(search, w, axis=-1)
    out = np.einsum("...j,...ij->...i", template, windows, optimize=False)
    num = np.einsum("...j,...j->...", template, template, optimize=False)
    e = np.cumsum(np.square(search), axis=-1)
    den = np.subtract(e[..., w - 1 :], np.pad(e[..., :-w], [(0, 0)] * (e.ndim - 1) + [(1, 0)]))
    out /= np.sqrt(np.maximum(num[..., None] * den, 1e-40))
    loc = (np.abs(out) if absmax else out).argmax(axis=-1)
    coeff = np.take_along_axis(out, loc[..., None], axis=-1)[..., 0]
    return loc - (search.shape[-1] - w) // 2, coeff


def waveforms(x, ticks, primary):
    """Return recentered pulse times, 176-sample Top window, local TDOAs."""
    times = ticks.copy()
    wave = np.empty((len(ticks), 176), dtype="f8")
    delays = np.empty((len(ticks), 3), dtype="f8")
    for i in range(0, len(ticks), 384):
        sl = slice(i, i + 384)
        t = ticks[sl]
        win = bp(x[:, t[:, None] + np.arange(-PAD, PAD)].astype("f8"))
        if primary:
            adjust = power(win[0])[:, PAD - 90 : PAD + 91].argmax(axis=1) - 90
            times[sl] += adjust
        else:
            adjust = np.zeros(len(t), int)
        idx = np.arange(len(t))[:, None], (PAD + adjust)[:, None] + np.arange(-88, 88)
        wave[sl] = win[0][idx]
        for k in range(3):
            lag, rho = ncc(wave[sl, 38:138], win[1 + k][idx][:, 2:174])
            delays[sl, k] = np.where(rho >= 0.55, lag, np.nan)
    return times, wave, delays


def model(x, y, rate, resid):
    dx = x - x.mean()
    mid = np.mean(y, axis=-1)
    slope = np.sum(y * dx, axis=-1) / np.dot(dx, dx)
    err = np.max(np.abs(y - (mid[..., None] + slope[..., None] * dx)), axis=-1)
    return mid, slope, err, (np.abs(slope) <= rate + 1e-9) & (err <= resid + 1e-9)


def direction(x, y):
    """Return valid axes as fitted lag at x=0 and derivative."""
    mid, slope, _err, ok = model(x, y.T, 12, 5)
    return np.where(ok, mid - slope * x.mean(), np.nan), np.where(ok, slope, np.nan)


def valid(v):
    return np.isfinite(v[0]).sum() >= 2


def dsep(f, g, u):
    vals = (f[0] + f[1] * u) - (g[0] + g[1] * u)
    if not np.isfinite(vals).any():
        return None
    return float(np.nanmax(abs(vals)))


@dataclass
class Route:
    times: tuple
    score: float
    rmin: float
    slope: float
    err: float
    strong: bool
    d: tuple

    def distinct(self, b):
        return max(abs(x - y) for x, y in zip(self.times, b.times)) > 100

    def short(self):
        return {
            "times": self.times,
            "med": round(self.score, 5),
            "least": round(self.rmin, 5),
            "slope": round(self.slope, 5),
            "err": round(self.err, 5),
            "strong": self.strong,
        }


@dataclass
class Options:
    reason: str
    primary: tuple = None
    routes: tuple = ()

    def sorted(self):
        self.routes = tuple(
            sorted(self.routes, key=lambda r: (r.strong, r.score, r.rmin, -r.err), reverse=True)
        )
        return self

    @property
    def best(self):
        return self.routes[0] if len(self.routes) else None

    @property
    def other(self):
        if self.best is not None:
            return next((r for r in self.routes if r.distinct(self.best)), None)

    @property
    def strong(self):
        return self.best is not None and self.best.strong

    @property
    def unique(self):
        return self.strong and self.other is None


class Find:
    def __init__(self, reference, companion, events, limit):
        self.n = reference.shape[1]
        assert reference.shape == companion.shape
        self.limit = limit
        self.events = np.array(sorted(events), dtype=int)
        assert min(events) > PAD and max(events) + PAD < self.n
        self.idx = {int(v): k for k, v in enumerate(self.events)}
        self.ref, self.rw, self.rd = waveforms(reference, self.events, True)
        p = find_peaks(companion[0])
        self.pp, self.cw, self.cd = waveforms(companion, p, False)
        ok = np.isfinite(self.cd).sum(axis=1) >= 2
        self.pp = self.pp[ok]
        self.cw = self.cw[ok]
        self.cd = self.cd[ok]
        self.near = lru_cache(maxsize=None)(self.near)
        self.paths = lru_cache(maxsize=None)(self.paths)
        self.counts = (len(self.events), len(p), len(self.pp))

    def near(self, t, shift):
        # Refined ticks sorted by time (peak distance >=120, refinement at most 28).
        j = self.idx[t]
        a, b = self.pp.searchsorted((t + shift - self.limit - 28, t + shift + self.limit + 29))
        if a == b:
            return (np.zeros(0, dtype=int),) * 3
        lag, rho = ncc(self.rw[j, 28:148], self.cw[a:b], True)
        times = self.pp[a:b] + lag
        ok = (abs(times - t - shift) <= self.limit) & (abs(rho) >= 0.35)
        return times[ok], abs(rho[ok]), np.flatnonzero(ok) + a

    def paths(self, times, shift):
        j = np.array([self.idx[t] for t in times])
        x = self.ref[j] / FS
        prim = direction(x, self.rd[j])
        if not valid(prim):
            return Options("primary_direction")
        r = [self.near(t, shift) for t in times]
        if any(not len(a[0]) for a in r):
            return Options("no_candidate", prim)
        lags = [a[0] - self.ref[k] - shift for k, a in zip(j, r)]
        N = len(j)
        # Prune only by pairwise bounds necessary for the full drift and residual test.
        paths = []

        def search(ind, lo, hi):
            i = len(ind)
            if i == N:
                paths.append(ind)
                return
            first, last = lags[i].searchsorted((lo - 1e-7, hi + 1e-7))
            for k in range(first, last):
                if len(paths) > 100000:
                    return
                t = lags[i][k]
                lower = max(
                    [t - 300 - (x[min(i + 1, N - 1)] - x[i]) * 1200, lo - 1200 * (x[min(i + 1, N - 1)] - x[i])]
                )
                upper = min(
                    [t + 300 + (x[min(i + 1, N - 1)] - x[i]) * 1200, hi + 1200 * (x[min(i + 1, N - 1)] - x[i])]
                )
                search(ind + (k,), lower, upper)

        search((), -1e12, 1e12)
        if len(paths) > 100000:
            return Options("crowded", prim)
        if not paths:
            return Options("no_timing", prim)
        ix = np.asarray(paths).T
        matched = np.column_stack([a[0][k] for a, k in zip(r, ix)])
        lag = matched - self.ref[j] - shift
        _, rates, errs, good = model(x, lag, 1200, 150)
        if not np.any(good):
            return Options("delay_incoherent", prim)
        scores = np.column_stack([a[1][k] for a, k in zip(r, ix)])
        med = np.median(scores, axis=-1)
        rmin = scores.min(axis=-1)
        good &= med >= 0.45
        if not np.any(good):
            return Options("weak_median", prim)
        good_ix = np.flatnonzero(good)
        strong = (rmin >= 0.42) & (med >= 0.55) & (abs(rates) <= 1000 + 1e-9) & (errs <= 100 + 1e-9)
        found = []
        for i in good_ix:
            cand = np.array([a[2][k] for a, k in zip(r, paths[i])])
            dd = direction(matched[i] / FS, self.cd[cand])
            if not valid(dd):
                continue
            found.append(
                Route(
                    tuple(map(int, matched[i])),
                    float(med[i]),
                    float(rmin[i]),
                    float(rates[i]) / MS,
                    float(errs[i]) / MS,
                    bool(strong[i]),
                    dd,
                )
            )
        if not found:
            return Options("companion_direction", prim)
        reason = "unique"
        options = Options(reason, prim, found).sorted()
        if not options.strong:
            options.reason = "broad_only"
        elif options.other:
            options.reason = "rival"
        return options

    def evaluate(self, row_id, recording, ta, tb, shift):
        out = {
            "case": row_id,
            "recording": recording,
            "shift_s": shift / FS,
            "A_cue": ta[-1],
            "B_target": tb[-1],
            "status": "missing",
            "reason": "",
            "A_broad": "",
            "A_strong": "",
            "A_reason": "",
            "B4_broad": "",
            "B4_strong": "",
            "B4_reason": "",
            "B5_broad": "",
            "B5_strong": "",
            "B5_reason": "",
            "A_last_tick": "",
            "B_target_tick": "",
            "lag_ms": "",
            "sign": "",
            "lag_min_broad_ms": "",
            "lag_max_broad_ms": "",
            "d_primary_ticks": "",
            "d_companion_ticks": "",
            "dual_direction": "",
            "A_best": "",
            "B4_best": "",
            "B5_best": "",
            "A_alternate": "",
            "B4_alternate": "",
            "B5_alternate": "",
        }
        if (
            min(ta + tb) + shift - self.limit - 28 < PAD
            or max(ta + tb) + shift + self.limit + 28 >= self.n - PAD
        ):
            out.update(status="edge", reason="incomplete search")
            return out
        a, h, b = self.paths(ta, shift), self.paths(tb[:-1], shift), self.paths(tb, shift)
        for tag, options in [("A", a), ("B4", h), ("B5", b)]:
            out[tag + "_broad"] = len(options.routes)
            out[tag + "_strong"] = sum(r.strong for r in options.routes)
            out[tag + "_reason"] = options.reason
            if options.best:
                out[tag + "_best"] = json.dumps(options.best.short(), separators=(",", ":"))
            if options.other:
                out[tag + "_alternate"] = json.dumps(options.other.short(), separators=(",", ":"))
        if "crowded" in (a.reason, h.reason, b.reason):
            out.update(status="ambiguous", reason="crowded")
            return out
        if a.primary is not None and b.primary is not None:
            u = (ta[-1] + tb[-1]) / (2 * FS)
            out["d_primary_ticks"] = round(dsep(a.primary, b.primary, u), 3)
        if not a.best or not b.best:
            out["reason"] = ";".join(k + ":" + v.reason for k, v in [("A", a), ("B5", b)] if not v.best)
            return out
        aa = a.best.times
        bb = b.best.times
        lag = bb[-1] - aa[-1]
        out.update(
            A_last_tick=aa[-1],
            B_target_tick=bb[-1],
            lag_ms=lag / MS,
            sign="unresolved" if abs(lag) <= 200 else ("positive" if lag > 0 else "negative"),
        )
        # Bounds include all combinations, even reusing the same pulse.
        out["lag_min_broad_ms"] = (min(z.times[-1] for z in b.routes) - max(z.times[-1] for z in a.routes)) / MS
        out["lag_max_broad_ms"] = (max(z.times[-1] for z in b.routes) - min(z.times[-1] for z in a.routes)) / MS
        v = (aa[-1] + bb[-1]) / (2 * FS)
        ds = dsep(a.best.d, b.best.d, v)
        out["d_companion_ticks"] = round(ds, 3)
        out["dual_direction"] = int(ds >= 6 and dsep(a.primary, b.primary, u) >= 6)
        if not a.strong or not b.strong:
            out.update(
                status="broad_only",
                reason=";".join(k + ":weak" for k, w in [("A", a), ("B5", b)] if not w.strong),
            )
            return out
        reason = []
        if not a.unique:
            reason.append("A:rival")
        if not h.unique:
            reason.append("B4:" + h.reason)
        if not b.unique:
            reason.append("B5:rival")
        if h.best and h.best.distinct(b.best):
            reason.append("B4:changed")
        if min(abs(i - j) for i in aa for j in bb) <= 100:
            reason.append("shared arrival")
        if reason:
            out.update(status="ambiguous", reason=";".join(reason))
        else:
            out.update(status="unique", reason="all three resolve")
        return out

    def clear(self):
        self.paths.cache_clear()
        self.near.cache_clear()


def label(row):
    if row["reason"] == "crowded":
        return "crowded"
    if row["status"] not in ("ambiguous", "unique"):
        return row["status"]
    if row["lag_max_broad_ms"] < -2:
        return "negative"
    return "positive" if row["lag_min_broad_ms"] > 2 else "uncertain"


def compare(out, rows):
    by_case = {(r["recording"], r["B_target"]): r for r in rows if not r["shift_s"]}
    for name, group in (("real", list(by_case.values())), ("shifted", [r for r in rows if r["shift_s"]])):
        print(
            name,
            len(group),
            Counter(label(r) for r in group),
            "unique",
            sum(r["status"] == "unique" for r in group),
        )
        print("  negative by date", Counter(r["recording"][:10] for r in group if label(r) == "negative"))
    with (out / "test-paired-40.csv").open() as f:
        primary = list(csv.DictReader(f))
    assert len(by_case) == len(primary) == 424
    groups = defaultdict(Counter)
    for p in primary:
        r = by_case[p["file"], int(p["target"])]
        assert r["A_cue"] == int(p["a"])
        key = "unpaired" if not p["other_b"] else "reversed" if float(p["other_lag_ms"]) < -10 else "paired"
        groups[key][label(r)] += 1
        if key == "reversed":
            print(r["case"], p["b"], label(r), r["lag_min_broad_ms"], r["lag_max_broad_ms"])
    for k, v in groups.items():
        print(k, dict(v))


def fourth(left, right, case, bound):
    """Post-hoc on selected case 78. The fourth station had failed the original assignment."""
    i, ta, tb = case
    assert i == 78 and tb[-2] == 8053015
    model = Find(source(left), source(right), set(ta + tb), bound)
    for shift in SHIFTS:
        row = model.evaluate(i, left.name, ta, tb, shift)
        print(
            right.name[-5],
            shift,
            row["status"],
            row["reason"],
            row["lag_min_broad_ms"],
            row["lag_max_broad_ms"],
        )
        for name, history, mid, lo, hi in [
            ("A", ta, 318, 180, 355),
            ("B4", tb[:4], -195, -340, -115),
            ("B5", tb, -195, -340, -115),
        ]:
            opt = model.paths(history, shift)
            if not opt.best:
                continue
            delays = (np.array([r.times for r in opt.routes]) - np.array(history) - shift) / MS
            strong = np.array([r.strong for r in opt.routes])
            print("  ", name, len(delays), sum(strong), delays.min(), delays.max())
            if right.name.endswith("_D.f32"):
                tight = np.max(abs(delays - mid), axis=1) <= 20
                wide = (delays.min(axis=1) >= lo) & (delays.max(axis=1) <= hi)
                print(
                    "  predicted (strong/all)", sum(strong & tight), sum(tight), sum(strong & wide), sum(wide)
                )
    model.clear()


def run(folder, out):
    import pathlib

    groups = packets(out)
    files = {p.name: p for second in (True, False) for p, _, _ in slices(folder, "test", second)}
    limits = {k: int(t) * MS for k, t in map(str.split, (HERE / "limits.txt").read_text().splitlines())}
    rows = []
    for key, cases in sorted(groups.items()):
        second = key[:-5] + ("A" if key.startswith("2023-12-01") else "C") + ".f32"
        events = {t for i, ta, tb in cases for t in ta + tb}
        model = Find(source(files[key]), source(files[second]), events, limits[key[:-6]])
        rows.extend(model.evaluate(i, key, a, b, s) for i, a, b in cases for s in SHIFTS)
        model.clear()
    with (out / "independent_matches.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    compare(out, rows)
    hashes = {
        pathlib.Path(name).name: d
        for d, name in map(str.split, (HERE / "witness.sha256").read_text().splitlines())
    }
    name, case = next((k, v) for k, cases in groups.items() for v in cases if v[0] == 78)
    for window, pair, t in map(str.split, (HERE / "witness-limits.txt").read_text().splitlines()):
        if window == name[:-6] and "B" in pair:
            right = folder / (window + "_" + pair.replace("B", "") + ".f32")
            if right.name in hashes:
                verify(right, hashes[right.name])
            elif right.name not in files:
                raise ValueError("Unverified input")
            fourth(files[name], right, case, int(t) * MS)
