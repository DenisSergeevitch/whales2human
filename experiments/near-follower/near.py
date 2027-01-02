"""Could the forecast test exclude a follower nearer than 1.2 km? See plan.md.

    python3 -I -B near.py count
    python3 -I -B near.py check
    python3 -I -B near.py trial
    python3 -I -B near.py score
"""
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "forecast"))
sys.path.insert(0, str(ROOT / "true-gap"))
import forecast as F  # noqa: E402
import score as gap  # noqa: E402

OWN = 0.45247611806980753
BOTH_OWN = 0.4211574683253358
BOTH_OTHER = 0.19498945890572242
WHALE = 0.136914
SHARED = 0.239072
MINUTE = 0.612632
WRONGS = (0.68, 0.57, 0.81)
SHARES = (0.0, 0.1, 0.2, 0.4)
LAYOUTS = (1, 2, 4)
STUDIES = 400
REPS = 4000
FOUND_SIDE = 3.9
DAY_SD = 0.25
TRACK_SD = 0.35
SIZE_SHIFT = DAY_SD ** 2 + TRACK_SD ** 2
T_SCALE = float(np.sqrt(5 / 3))
TEST_FILES = ("2017-2018", "2019-2020")
DEV_FILE = "2018-2019"


def past_mean_near(ranges, cut):
    """Metres of the companion's past minutes that have a speed. A missing range is not near."""
    r = np.asarray(ranges, float)
    if r.size == 0 or not np.isfinite(r).all():
        return False
    return bool(float(r.mean()) < cut)


def turn_cos(companion_past_bearing, target_future_bearing):
    """Cosine of the bearing turn, as forecast.py does for sideways speed."""
    return float(np.cos(np.radians(companion_past_bearing - target_future_bearing)))


def minute_error(wrong, range_m, size, t):
    """Error of one minute, m/s. `t` is a raw Student-t draw, `size` the day and track factor."""
    return (wrong / 2.0) * (np.asarray(range_m, float) / 1000.0) * size * np.asarray(t, float) / T_SCALE


def follow(y, x, o, s):
    """Shift the future window by a share of the true gap. The past is left as it is."""
    return np.asarray(y, float) + s * (np.asarray(x, float) - np.asarray(o, float))


def recording_weights(share, rec):
    """Every remaining recording sums to 1. `share` is the share from the full forecast, before the cut."""
    g = np.unique(np.asarray(rec), return_inverse=True)[1]
    return np.asarray(share, float) / np.bincount(g, np.asarray(share, float))[g]


def skills_of(parts):
    """What the companion adds, in percent. The last axis is yy, yo, yx, oo, xx, xo."""
    yy, yo, yx, oo, xx, xo = np.moveaxis(np.asarray(parts, float), -1, 0)
    own = yy - 2 * OWN * yo + OWN ** 2 * oo
    both = (
        yy - 2 * BOTH_OWN * yo - 2 * BOTH_OTHER * yx + BOTH_OWN ** 2 * oo
        + BOTH_OTHER ** 2 * xx + 2 * BOTH_OWN * BOTH_OTHER * xo
    )
    return 100.0 * (own - both) / yy


def adjust(parts, s, vx, vo):
    """Product adjustment from T-5544. `parts` are the unfollowed measured sums."""
    yy, yo, yx, oo, xx, xo = np.moveaxis(np.asarray(parts, float), -1, 0)
    yx2 = yx + s * (xx - vx - xo)
    yo2 = yo + s * (xo - oo + vo)
    yy2 = yy + (s * s) * (xx - vx + oo - vo - 2 * xo) + (2 * s) * (yx - yo)
    return np.stack([yy2, yo2, yx2, oo, xx, xo], axis=-1)


def verdict(g_low, g_high, upper):
    """`g_high` is the planted gain at 0.81 m/s, `g_low` at 0.57 m/s, `upper` is F."""
    if not (np.isfinite(g_low) and np.isfinite(g_high) and np.isfinite(upper)):
        return "CANNOT TELL"
    if g_high > upper:
        return "STILL EXCLUDED"
    if g_low <= upper:
        return "COULD HAVE HIDDEN"
    return "CANNOT TELL"


def gate_is_open(text):
    """Open only when the one gate line of the trial says yes. Two gate lines, or none, are a damaged file."""
    gate = [line for line in str(text).splitlines() if line.startswith("GATE open")]
    return gate == ["GATE open yes"]


def gate_passes(null_fifth, follower_fifth):
    return int(null_fifth) >= 320 and int(follower_fifth) <= 40


def parts_of(y, o, x, w):
    """Weighted sums. `y` is (rows,) or (studies, rows)."""
    y, o, x, w = (np.asarray(a, float) for a in (y, o, x, w))
    cols = (y * y, y * o, y * x, o * o, x * x, o * x)
    if y.ndim == 1:
        return np.array([np.sum(w * c) for c in cols])
    return np.stack([np.sum(w * c, axis=1) for c in cols], axis=1)


class RefitGain:
    """Week-by-week planted gain, copied from experiments/true-gap/score.py."""

    def __init__(self, c):
        self.fill(c)

    def fill(self, c):
        w = F.weights(c)
        week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
        self.week, g = np.unique(week, return_inverse=True)
        binc = lambda v: np.bincount(g, w * v)
        x, o, y = c["another"], c["own"], c["y"]
        self.xx, self.oo, self.xo = binc(x * x), binc(o * o), binc(x * o)
        self.yx, self.yo, self.yy = binc(y * x), binc(y * o), binc(y * y)
        self.err = dict(even=(binc(c["ex"]), binc(c["eo"])), far=(binc(c["rx"]), binc(c["ro"])))

    def most(self, how):
        return min(self.xx.sum() / self.err[how][0].sum(), self.oo.sum() / self.err[how][1].sum())

    def __call__(self, share, V=0.0, how="even"):
        V = min(float(V), self.most(how))
        s = share
        vx, vo = (V * q for q in self.err[how])
        yx = self.yx + s * (self.xx - vx - self.xo)
        yo = self.yo + s * (self.xo - self.oo + vo)
        yy = self.yy + s * s * (self.xx - vx + self.oo - vo - 2 * self.xo) + 2 * s * (self.yx - self.yo)
        gain = 0.0
        for u in range(len(self.week)):
            k = np.arange(len(self.week)) != u
            oo, xo, xx, a, b = (q[k].sum() for q in (self.oo, self.xo, self.xx, yo, yx))
            p = a / oo
            q, r = np.linalg.solve([[oo, xo], [xo, xx]], [a, b])
            gain += (
                -2 * p * yo[u] + p * p * self.oo[u] + 2 * q * yo[u] + 2 * r * yx[u]
                - q * q * self.oo[u] - r * r * self.xx[u] - 2 * q * r * self.xo[u]
            )
        return 100 * gain / yy.sum()

    def critical(self, found, how, share=0.2):
        lo, hi = 0.0, self.most(how)
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if self(share, mid, how) > found else (lo, mid)
        return lo


def _ranges_for(name, n_whales):
    rows = list(csv.DictReader(gzip.open(ROOT / "forecast" / f"{name}.csv.gz", "rt")))
    key = {}
    for x in rows:
        key.setdefault((x["recording"], x["whale"]), len(key))
    if len(key) != n_whales:
        raise RuntimeError(f"{name}: range table has {len(key)} whales, forecast table {n_whales}")
    far = np.full((n_whales, 30), np.nan)
    whale = [None] * n_whales
    for (recording, w), i in key.items():
        whale[i] = int(w)
    for x in rows:
        m = int(x["minute"])
        if m < 30 and x["range"] != "":
            far[key[(x["recording"], x["whale"])], m] = float(x["range"])
    return whale, far


def _present(finite, i, m, offs):
    out = []
    for off in offs:
        k = int(m) + off
        if 0 <= k < finite.shape[1] and finite[i, k]:
            out.append(k)
    return out


def forecasts_of(name):
    """Sideways forecasts of one file, in forecast.py order, and the minute catalogue."""
    v, b, _e, rec, site = F.table("side", name)
    whale, far = _ranges_for(name, len(rec))
    with np.errstate(all="ignore"):
        import warnings
        warnings.simplefilter("ignore")
        past, nxt = F.window(v, -2, -1), F.window(v, 1, 2)
        bp, bn = F.window(b, -2, -1), F.window(b, 1, 2)
        whole = np.nanmean(v, 1)
        mid = np.nanmedian(b, 1)
    finite = np.isfinite(v)
    catalogue = {}
    for i in range(len(rec)):
        for m in range(v.shape[1]):
            if finite[i, m]:
                catalogue[(rec[i], whale[i], m)] = float(far[i, m])
    rows = []
    for s in np.unique(site):
        S = np.flatnonzero((site == s) & np.isfinite(whole))
        for i in S:
            here = S[(rec[S] == rec[i]) & (S != i) & (np.abs(F.turn(mid[S] - mid[i])) >= F.APART)]
            M = np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i]))
            if not len(here) or not len(M):
                continue
            for m in M:
                J = here[np.isfinite(past[here, m])]
                if not len(J):
                    continue
                share = 1.0 / len(J)
                own_past = _present(finite, i, m, (-2, -1))
                own_fut = _present(finite, i, m, (1, 2))
                for j in J:
                    comp_past = _present(finite, j, m, (-2, -1))
                    cos = turn_cos(bp[j, m], bn[i, m])
                    rows.append(dict(
                        rec=rec[i], day=site[i] + rec[i].split(".")[1][:8],
                        whale=whale[i], comp=whale[j], minute=int(m), share=share,
                        y=float(nxt[i, m]), own=float(past[i, m]), another=float(past[j, m] * cos),
                        cos=cos, own_past=own_past, comp_past=comp_past, own_fut=own_fut,
                    ))
    return rows, catalogue


def rows_match(rows, name):
    c = F.cases("side", (name,))
    if len(rows) != len(c["y"]):
        return False
    return bool(
        np.allclose([r["y"] for r in rows], c["y"].astype(float))
        and np.allclose([r["own"] for r in rows], c["own"].astype(float))
        and np.allclose([r["another"] for r in rows], c["another"].astype(float))
        and np.allclose([r["share"] for r in rows], c["share"].astype(float))
    )


def comp_ranges(row, catalogue):
    return [catalogue[(row["rec"], row["comp"], m)] for m in row["comp_past"]]


def tally(rows, catalogue, cut):
    keep = [r for r in rows if past_mean_near(comp_ranges(r, catalogue), cut)]
    targets = {(r["rec"], r["whale"]) for r in keep}
    comps = {(r["rec"], r["comp"]) for r in keep}
    return dict(
        forecasts=len(keep), days=len({r["day"] for r in keep}),
        recordings=len({r["rec"] for r in keep}), targets=len(targets),
        companions=len(comps), whales=len(targets | comps),
        target_minutes=len({(r["rec"], r["whale"], r["minute"]) for r in keep}),
    )


def _sqkm(catalogue, rec, whale, minutes):
    total = 0.0
    for m in minutes:
        total += (catalogue[(rec, whale, m)] / 1000.0) ** 2
    return total


def make_layout(rows, catalogue, copies):
    """Rows of one cut, repeated `copies` times. Draw order is copy by copy, then the sorted ids of the plan."""
    base = []
    for r in rows:
        base.append(dict(r))
    blocks = []
    all_rows = []
    for c in range(copies):
        suffix = "" if c == 0 else f"#{c}"
        block_rows = []
        for r in base:
            rr = dict(r)
            rr["orig_rec"] = r["rec"]
            rr["rec"] = r["rec"] + suffix
            rr["day"] = r["day"] + suffix
            block_rows.append(rr)
        whales = sorted({(r["orig_rec"], r["whale"]) for r in block_rows} | {(r["orig_rec"], r["comp"]) for r in block_rows})
        windex = {k: n for n, k in enumerate(whales)}
        recs = sorted({k[0] for k in whales})
        days = sorted({r["day"] for r in block_rows})
        rindex = {k: n for n, k in enumerate(recs)}
        dindex = {k: n for n, k in enumerate(days)}
        minutes = []
        for orig, wid in whales:
            for (rec0, w0, m), rng in catalogue.items():
                if rec0 == orig and w0 == wid:
                    minutes.append((orig, wid, m, rng))
        minutes.sort()
        offset = sum(b["n_whales"] for b in blocks)
        blocks.append(dict(
            rows=block_rows, whales=whales, windex=windex, recs=recs, days=days,
            rindex=rindex, dindex=dindex, minutes=minutes, offset=offset, n_whales=len(whales),
        ))
        all_rows.extend(block_rows)
    n = len(all_rows)
    cos = np.array([r["cos"] for r in all_rows])
    share = np.array([r["share"] for r in all_rows])
    rec = np.array([r["rec"] for r in all_rows])
    day = np.array([r["day"] for r in all_rows])
    y = np.array([r["y"] for r in all_rows])
    own = np.array([r["own"] for r in all_rows])
    another = np.array([r["another"] for r in all_rows])
    ti = np.empty(n, int)
    ci = np.empty(n, int)
    own_m = np.full((n, 2), -1, int)
    comp_m = np.full((n, 2), -1, int)
    fut_m = np.full((n, 2), -1, int)
    n_own = np.zeros(n, int)
    n_comp = np.zeros(n, int)
    n_fut = np.zeros(n, int)
    r2_own = np.zeros(n)
    r2_comp = np.zeros(n)
    r2_fut = np.zeros(n)
    cursor = 0
    for b in blocks:
        for r in b["rows"]:
            ti[cursor] = b["offset"] + b["windex"][(r["orig_rec"], r["whale"])]
            ci[cursor] = b["offset"] + b["windex"][(r["orig_rec"], r["comp"])]
            for arr, mins, count, r2, who in (
                (own_m, r["own_past"], n_own, r2_own, r["whale"]),
                (comp_m, r["comp_past"], n_comp, r2_comp, r["comp"]),
                (fut_m, r["own_fut"], n_fut, r2_fut, r["whale"]),
            ):
                count[cursor] = len(mins)
                r2[cursor] = _sqkm(catalogue, r["orig_rec"], who, mins)
                for k, m in enumerate(mins):
                    arr[cursor, k] = m
            cursor += 1
    if np.any(n_own < 1) or np.any(n_comp < 1) or np.any(n_fut < 1):
        raise RuntimeError("a forecast window has no minute")
    return dict(
        copies=copies, blocks=blocks, rows=n, cos=cos, share=share, rec=rec, day=day,
        y=y, own=own, another=another, ti=ti, ci=ci,
        own_m=own_m, comp_m=comp_m, fut_m=fut_m,
        n_own=n_own, n_comp=n_comp, n_fut=n_fut,
        r2_own=r2_own, r2_comp=r2_comp, r2_fut=r2_fut,
        w=recording_weights(share, rec),
        g=np.unique(day, return_inverse=True)[1],
        n_days=len(np.unique(day)), n_whales=sum(b["n_whales"] for b in blocks),
    )


def _window(values, whale, minutes):
    """Mean over the minutes that are present. values: (studies, whales, 30)."""
    acc = np.zeros((values.shape[0], len(whale)))
    for k in range(2):
        m = minutes[:, k]
        ok = m >= 0
        acc[:, ok] += values[:, whale[ok], m[ok]]
    count = (minutes >= 0).sum(1)
    return acc / count


def nominal_variance(layout, wrong):
    """Weighted sums of the nominal measurement variances of the turned companion and of the own past."""
    scale = (wrong / 2.0) ** 2
    w = layout["w"]
    vx = scale * np.sum(w * layout["cos"] ** 2 * layout["r2_comp"] / layout["n_comp"] ** 2)
    vo = scale * np.sum(w * layout["r2_own"] / layout["n_own"] ** 2)
    return float(vx), float(vo)


def expected_parts(layout, wrong, share, nominal=None):
    """Truth: added skill from the expected products of this layout, in percent.

    `wrong` is the error drawn into the minutes. `nominal` is the error the adjustment subtracts; left out, it is `wrong`.
    """
    sa, sb, se = WHALE, SHARED, MINUTE
    scale = (wrong / 2.0) ** 2
    cos = layout["cos"]
    v_own = scale * layout["r2_own"] / layout["n_own"] ** 2
    v_comp = scale * layout["r2_comp"] / layout["n_comp"] ** 2
    v_y = scale * layout["r2_fut"] / layout["n_fut"] ** 2
    w = layout["w"]
    yy = np.sum(w * (sa + sb + se / layout["n_fut"] + v_y))
    yo = np.sum(w * (sa + sb))
    yx = np.sum(w * (cos * sb))
    oo = np.sum(w * (sa + sb + se / layout["n_own"] + v_own))
    xx = np.sum(w * (cos ** 2 * (sa + sb + se / layout["n_comp"]) + cos ** 2 * v_comp))
    xo = np.sum(w * (cos * sb))
    vx, vo = nominal_variance(layout, wrong if nominal is None else nominal)
    return float(skills_of(adjust([yy, yo, yx, oo, xx, xo], share, vx, vo)))


def _fill_course(layout, wrong, rng, n_studies):
    """Draw courses and minute errors. Studies are filled one by one so the seed order matches the plan."""
    n_whales = layout["n_whales"]
    speed = np.zeros((n_studies, n_whales, 30))
    err = np.zeros((n_studies, n_whales, 30))
    for s in range(n_studies):
        for b in layout["blocks"]:
            z_day = rng.normal(scale=DAY_SD, size=len(b["days"]))
            z_track = rng.normal(scale=TRACK_SD, size=len(b["whales"]))
            course = rng.normal(scale=np.sqrt(WHALE), size=len(b["whales"]))
            shared = rng.normal(scale=np.sqrt(SHARED), size=len(b["recs"]))
            eps = rng.normal(scale=np.sqrt(MINUTE), size=len(b["minutes"]))
            raw_t = rng.standard_t(5, size=len(b["minutes"]))
            whale_local = np.array([b["windex"][(orig, wid)] for orig, wid, _m, _r in b["minutes"]])
            rec_local = np.array([b["rindex"][orig] for orig, _wid, _m, _r in b["minutes"]])
            # day of the whale: the day label of any row is on the suffixed recording, one day per whale's recording
            day_local = np.empty(len(b["minutes"]), int)
            whale_day = {}
            for r in b["rows"]:
                whale_day[(r["orig_rec"], r["whale"])] = b["dindex"][r["day"]]
                whale_day[(r["orig_rec"], r["comp"])] = b["dindex"][r["day"]]
            for i, (orig, wid, _m, _r) in enumerate(b["minutes"]):
                day_local[i] = whale_day[(orig, wid)]
            global_w = b["offset"] + whale_local
            minutes = np.array([m for _o, _w, m, _r in b["minutes"]])
            ranges = np.array([r for _o, _w, _m, r in b["minutes"]], float)
            level = course[whale_local] + shared[rec_local] + eps
            speed[s, global_w, minutes] = level
            size = np.exp(z_day[day_local] + z_track[whale_local] - SIZE_SHIFT)
            err[s, global_w, minutes] = minute_error(wrong, ranges, size, raw_t)
    return speed, err


def _measured(layout, speed, err, share):
    o_true = _window(speed, layout["ti"], layout["own_m"])
    p_true = _window(speed, layout["ci"], layout["comp_m"])
    y_true = _window(speed, layout["ti"], layout["fut_m"])
    x_true = p_true * layout["cos"]
    o = _window(speed + err, layout["ti"], layout["own_m"])
    x = _window(speed + err, layout["ci"], layout["comp_m"]) * layout["cos"]
    y0 = _window(speed + err, layout["ti"], layout["fut_m"])
    y = follow(y0, x_true, o_true, share)
    return y, o, x, y0


def _intervals(y, o, x, w, g, n_days):
    """Point, low, high for each study. y is (studies, rows). Bootstrap seed is 0, as forecast.py."""
    n_studies = y.shape[0]
    packed = np.stack([y * y, y * o, y * x, o * o, x * x, o * x], axis=-1)
    days = np.zeros((n_studies, n_days, 6))
    for s in range(n_studies):
        for k in range(6):
            days[s, :, k] = np.bincount(g, w * packed[s, :, k], minlength=n_days)
    idx = np.random.default_rng(0).integers(n_days, size=(REPS, n_days))
    point = np.empty(n_studies)
    low = np.empty(n_studies)
    high = np.empty(n_studies)
    for s in range(n_studies):
        total = days[s].sum(0)
        point[s] = skills_of(total)
        draw = days[s, idx, :].sum(1)
        sk = skills_of(draw)
        finite = sk[np.isfinite(sk)]
        if len(finite) < REPS:
            low[s], high[s] = np.nan, np.nan
        else:
            low[s], high[s] = np.percentile(sk, [2.5, 97.5])
    return point, low, high


def run_cell(layout, wrong, share, rng):
    speed, err = _fill_course(layout, wrong, rng, STUDIES)
    y, o, x, y0 = _measured(layout, speed, err, share)
    _point, low, high = _intervals(y, o, x, layout["w"], layout["g"], layout["n_days"])
    raw = parts_of(y0, o, x, layout["w"])
    out = {}
    for asked in (0.1, 0.2, 0.4):
        counts = {"STILL EXCLUDED": 0, "CANNOT TELL": 0, "COULD HAVE HIDDEN": 0}
        for s in range(STUDIES):
            gains = {}
            for wr in (0.57, 0.81):
                vx, vo = nominal_variance(layout, wr)
                gains[wr] = float(skills_of(adjust(raw[s], asked, vx, vo)))
            counts[verdict(gains[0.57], gains[0.81], high[s])] += 1
        out[asked] = counts
    truth = expected_parts(layout, wrong, share)
    cover = int(np.sum((low <= truth) & (truth <= high)))
    return out, truth, cover


def _fmt_counts(counts):
    return (
        f"still {counts['STILL EXCLUDED']}/{STUDIES} "
        f"cannot {counts['CANNOT TELL']}/{STUDIES} "
        f"hidden {counts['COULD HAVE HIDDEN']}/{STUDIES}"
    )


def count_report(loaded):
    lines = ["near-follower count", "rule: mean of the companion past-minute ranges, in metres, strict"]
    pools = {"test": [], "development": []}
    cats = {"test": {}, "development": {}}
    for name, rows, catalogue in loaded:
        ok = "yes" if rows_match(rows, name) else "no"
        lines.append(f"file {name} forecasts {len(rows)} matches_forecast_py {ok}")
        key = "development" if name == DEV_FILE else "test"
        pools[key].extend(rows)
        cats[key].update(catalogue)
    for label in ("test", "development"):
        lines.append(f"pool {label} forecasts {len(pools[label])}")
        for cut in (1200.0, 1000.0):
            s = tally(pools[label], cats[label], cut)
            lines.append(
                f"pool {label} cut {cut:.0f} forecasts {s['forecasts']} days {s['days']} "
                f"recordings {s['recordings']} targets {s['targets']} companions {s['companions']} "
                f"whales {s['whales']} target_minutes {s['target_minutes']}"
            )
    text = "\n".join(lines) + "\n"
    bad = []
    if "pool test forecasts 3353" not in text:
        bad.append("test total")
    if "pool development forecasts 1565" not in text:
        bad.append("development total")
    if "pool test cut 1200 forecasts 539 days 22 " not in text:
        bad.append("539")
    if "pool test cut 1000 forecasts 341 " not in text:
        bad.append("341")
    if any("matches_forecast_py no" in line for line in lines):
        bad.append("row match")
    return text, bad


def load_seasons():
    loaded = []
    for name in (*TEST_FILES, DEV_FILE):
        rows, catalogue = forecasts_of(name)
        loaded.append((name, rows, catalogue))
    return loaded


def select(loaded, cut):
    rows, catalogue = [], {}
    for name, file_rows, cat in loaded:
        if name == DEV_FILE:
            continue
        catalogue.update(cat)
        rows.extend(r for r in file_rows if past_mean_near(comp_ranges(r, cat), cut))
    return rows, catalogue


def cmd_count():
    text, bad = count_report(load_seasons())
    (HERE / "count.txt").write_text(text)
    sys.stdout.write(text)
    if bad:
        sys.stdout.write("STOP " + " ".join(bad) + "\n")
        return 1
    return 0


def _one_line(label, ok):
    return f"{label} {'PASS' if ok else 'FAIL'}"


def check_lines():
    lines = []
    dev_rows, _cat = forecasts_of(DEV_FILE)
    lines.append(_one_line("rows development match forecast.py", rows_match(dev_rows, DEV_FILE)))
    test_rows = []
    for name in TEST_FILES:
        rows, _c = forecasts_of(name)
        test_rows.append(rows_match(rows, name))
    lines.append(_one_line("rows test match forecast.py", all(test_rows)))
    cdev = F.cases("side", (DEV_FILE,))
    w = F.weights(cdev)
    own = F.fit(cdev, "its own", w)
    both = F.fit(cdev, "its own and another's", w)
    coef_ok = abs(own[0] - OWN) < 1e-12 and abs(both[0] - BOTH_OWN) < 1e-12 and abs(both[1] - BOTH_OTHER) < 1e-12
    lines.append(_one_line(
        f"coefficients {own[0]:.17f} {both[0]:.17f} {both[1]:.17f}", coef_ok))
    c = gap.cases("side")
    gain = RefitGain(c)
    zero = {0.2: gain(0.2, 0.0, "far"), 0.1: gain(0.1, 0.0, "far")}
    V = (0.679 / 2.0) ** 2
    true = {0.2: gain(0.2, V, "far"), 0.1: gain(0.1, V, "far")}
    zero_ok = f"{zero[0.2]:.1f}" == "9.0" and f"{zero[0.1]:.1f}" == "4.9"
    true_ok = f"{true[0.2]:.1f}" == "3.0" and f"{true[0.1]:.1f}" == "2.5"
    lines.append(_one_line(f"check 1 zero-error fifth {zero[0.2]:.4f} tenth {zero[0.1]:.4f}", zero_ok))
    lines.append(_one_line(f"check 1 true-gap 0.679 fifth {true[0.2]:.4f} tenth {true[0.1]:.4f}", true_ok))
    how = "far"
    ex, eo = c["rx"], c["ro"]
    sx = float(np.sqrt(np.average(c["another"] ** 2, weights=F.weights(c))))
    verr = 0.5 * gain.critical(FOUND_SIDE, how)
    rng = np.random.default_rng(3)
    got = []
    n = len(ex)
    for _ in range(200):
        X = sx * 0.8 * rng.normal(size=n)
        O = 0.3 * X + sx * 0.8 * rng.normal(size=n)
        y = 0.4 * O + 0.1 * X + sx * 0.8 * rng.normal(size=n)
        x = X + np.sqrt(verr * ex) * rng.normal(size=n)
        o = O + np.sqrt(verr * eo) * rng.normal(size=n)
        full, short = RefitGain.__new__(RefitGain), RefitGain.__new__(RefitGain)
        for q, z in ((full, y + 0.2 * (X - O)), (short, y)):
            q.fill(dict(c, another=x, own=o, y=z))
        got.append((full(0.0), short(0.2, verr, how)))
    means = np.mean(got, axis=0)
    world_ok = abs(means[0] - 5.58) <= 0.05 and abs(means[1] - 5.55) <= 0.05
    lines.append(_one_line(f"check 2 world full {means[0]:.4f} short {means[1]:.4f}", world_ok))
    rng = np.random.default_rng(11)
    ww = F.weights(c)
    measured_m, formula_m = [], []
    for _ in range(200):
        X = sx * 0.8 * rng.normal(size=n)
        O = 0.3 * X + sx * 0.8 * rng.normal(size=n)
        y = 0.4 * O + 0.1 * X + sx * 0.8 * rng.normal(size=n)
        measured = float(skills_of(parts_of(follow(y, X, O, 0.2), O, X, ww)))
        formula = float(skills_of(adjust(parts_of(y, O, X, ww), 0.2, 0.0, 0.0)))
        measured_m.append(measured)
        formula_m.append(formula)
    diff = abs(float(np.mean(measured_m)) - float(np.mean(formula_m)))
    none_ok = diff <= 0.20
    lines.append(_one_line(
        f"check 2 no-error measured {np.mean(measured_m):.4f} formula {np.mean(formula_m):.4f} diff {diff:.4f}",
        none_ok))
    return lines


def cmd_check():
    lines = check_lines()
    text = "\n".join(lines) + "\n"
    (HERE / "check.txt").write_text(text)
    sys.stdout.write(text)
    return 0 if all(line.endswith("PASS") for line in lines) else 1


def refusal(loaded):
    """The plan stops the trial and the score when the count or a check with a known answer fails."""
    bad = count_report(loaded)[1]
    if bad:
        return "the count fails: " + " ".join(bad)
    failed = [line for line in check_lines() if not line.endswith("PASS")]
    if failed:
        return "a check fails: " + failed[0]
    return ""


def cmd_trial():
    loaded = load_seasons()
    why = refusal(loaded)
    if why:
        sys.stdout.write(f"trial refused: {why}\n")
        return 1
    layouts = {}
    for copies in LAYOUTS:
        for cut in (1200.0, 1000.0):
            rows, catalogue = select(loaded, cut)
            layouts[(copies, cut)] = make_layout(rows, catalogue, copies)
            got_days = layouts[(copies, cut)]["n_days"]
            expect = tally(rows, catalogue, cut)["days"] * copies
            if got_days != expect:
                raise RuntimeError(f"days {got_days} != {expect} at cut {cut} copies {copies}")
    rng = np.random.default_rng(20270102)
    cells = {}
    lines = [
        "near-follower trial",
        f"studies {STUDIES}",
        "seed 20270102",
        "bootstrap seed 0 reps 4000",
        "order layout cut wrong share study",
    ]
    for copies in LAYOUTS:
        for cut in (1200.0, 1000.0):
            layout = layouts[(copies, cut)]
            for wrong in WRONGS:
                for share in SHARES:
                    sys.stderr.write(f"cell layout {copies} cut {cut:.0f} error {wrong} world {share}\n")
                    counts, truth, cover = run_cell(layout, wrong, share, rng)
                    cells[(copies, cut, wrong, share)] = counts
                    lines.append(
                        f"cut {cut:.0f} layout {copies} days {layout['n_days']} error {wrong} world {share} "
                        f"truth {truth:.4f} cover {cover}/{STUDIES}"
                    )
                    for asked in (0.1, 0.2, 0.4):
                        lines.append(f"share {asked} {_fmt_counts(counts[asked])}")
    null = cells[(1, 1200.0, 0.68, 0.0)][0.2]["STILL EXCLUDED"]
    follower = cells[(1, 1200.0, 0.68, 0.2)][0.2]["STILL EXCLUDED"]
    lines.append(f"GATE cut 1200 layout 1 error 0.68 null fifth still {null}/{STUDIES}")
    lines.append(f"GATE cut 1200 layout 1 error 0.68 follower fifth still {follower}/{STUDIES}")
    lines.append("GATE open yes" if gate_passes(null, follower) else "GATE open no")
    for copies in (2, 4):
        a = cells[(copies, 1200.0, 0.68, 0.0)][0.2]["STILL EXCLUDED"]
        b = cells[(copies, 1200.0, 0.68, 0.2)][0.2]["STILL EXCLUDED"]
        meets = "yes" if gate_passes(a, b) else "no"
        days = layouts[(copies, 1200.0)]["n_days"]
        lines.append(f"DAYS layout {copies} days {days} null fifth still {a}/{STUDIES} follower fifth still {b}/{STUDIES} meets {meets}")
    text = "\n".join(lines) + "\n"
    (HERE / "trial.txt").write_text(text)
    sys.stdout.write(text)
    return 0


def _real_block(layout, cut, decides):
    point, low, high = _intervals(
        layout["y"][None], layout["own"][None], layout["another"][None],
        layout["w"], layout["g"], layout["n_days"])
    lines = [
        f"cut {cut:.0f} decides {'yes' if decides else 'no'} forecasts {layout['rows']} days {layout['n_days']}",
        f"added {point[0]:+.4f} interval {low[0]:+.4f} to {high[0]:+.4f} upper {high[0]:+.4f}",
    ]
    raw = parts_of(layout["y"], layout["own"], layout["another"], layout["w"])
    for asked, word in ((0.2, "fifth"), (0.1, "tenth")):
        gains = {}
        for wr in WRONGS:
            vx, vo = nominal_variance(layout, wr)
            gains[wr] = float(skills_of(adjust(raw, asked, vx, vo)))
        word_v = verdict(gains[0.57], gains[0.81], high[0])
        lines.append(
            f"{word} gain_0.57 {gains[0.57]:.4f} gain_0.68 {gains[0.68]:.4f} gain_0.81 {gains[0.81]:.4f} {word_v}"
        )
    return lines


def cmd_score():
    path = HERE / "trial.txt"
    text = path.read_text() if path.exists() else ""
    if not gate_is_open(text):
        sys.stdout.write("score refused: the gate is shut\n")
        return 2
    loaded = load_seasons()
    why = refusal(loaded)
    if why:
        sys.stdout.write(f"score refused: {why}\n")
        return 1
    lines = ["near-follower score", "coefficients fixed from the development season", "1 km decides nothing"]
    for cut, decides in ((1200.0, True), (1000.0, False)):
        rows, catalogue = select(loaded, cut)
        layout = make_layout(rows, catalogue, 1)
        lines.extend(_real_block(layout, cut, decides))
    out = "\n".join(lines) + "\n"
    (HERE / "score.txt").write_text(out)
    sys.stdout.write(out)
    return 0


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "count":
        return cmd_count()
    if cmd == "check":
        return cmd_check()
    if cmd == "trial":
        return cmd_trial()
    if cmd == "score":
        return cmd_score()
    sys.stdout.write("usage: near.py count|check|trial|score\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
