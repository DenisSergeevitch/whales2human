"""A follower's share that does not ask the rows to be free of one. See plan.md.

    python3 -I -B share.py check
    python3 -I -B share.py trial
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "near-follower"))
import near  # noqa: E402

ASKED = (0.1, 0.2, 0.4)
NOMINAL = (0.57, 0.81)
DRAWN = (0.68, 0.57, 0.81)
SHARES = (0.0, 0.1, 0.2, 0.4)
PHIS = (0.99, 0.95, 0.90)
OUTCOMES = ("y", "own", "another")


def drop_outcomes(layout):
    """The real future and the real past are not inputs of this estimate."""
    for key in OUTCOMES:
        layout.pop(key, None)
    for block in layout["blocks"]:
        for row in block["rows"]:
            for key in OUTCOMES:
                row.pop(key, None)
    return layout


def test_rows(loaded):
    rows, catalogue = [], {}
    for name, file_rows, cat in loaded:
        if name == near.DEV_FILE:
            continue
        catalogue.update(cat)
        rows.extend(file_rows)
    return rows, catalogue


def build_layouts(loaded):
    layouts = {}
    for copies in near.LAYOUTS:
        for cut in (1200.0, 1000.0):
            rows, catalogue = near.select(loaded, cut)
            layouts[(copies, cut)] = drop_outcomes(near.make_layout(rows, catalogue, copies))
    rows, catalogue = test_rows(loaded)
    layouts[(1, 0.0)] = drop_outcomes(near.make_layout(rows, catalogue, 1))
    return layouts


def row_lines(layouts):
    """Day totals from the plan. Copy lines also require the rows to scale with the copies."""
    specs = (
        ("rows cut 1200 forecasts 539 days 22", (1, 1200.0), 539, 22),
        ("rows cut 1000 forecasts 341 days 21", (1, 1000.0), 341, 21),
        ("rows cut 0 forecasts 3353 days 36", (1, 0.0), 3353, 36),
        ("rows copies 2 cut 1200 days 44", (2, 1200.0), 539 * 2, 44),
        ("rows copies 4 cut 1200 days 88", (4, 1200.0), 539 * 4, 88),
        ("rows copies 2 cut 1000 days 42", (2, 1000.0), 341 * 2, 42),
        ("rows copies 4 cut 1000 days 84", (4, 1000.0), 341 * 4, 84),
    )
    lines = []
    for label, key, n_rows, n_days in specs:
        layout = layouts[key]
        ok = layout["rows"] == n_rows and layout["n_days"] == n_days
        lines.append(f"{label} {'PASS' if ok else 'FAIL'}")
    return lines


def expected_sums(layout, wrong):
    """The six expected sums, copied from near.expected_parts. That function returns only the skill."""
    sa, sb, se = near.WHALE, near.SHARED, near.MINUTE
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
    vx, vo = near.nominal_variance(layout, wrong)
    return np.array([yy, yo, yx, oo, xx, xo], float), float(vx), float(vo)


def share_of(yx, xo, xx, vx):
    """The point estimate. A denominator that is not positive comes back missing."""
    denom = np.asarray(xx, float) - np.asarray(vx, float) - np.asarray(xo, float)
    out = np.full(np.shape(denom), np.nan)
    ok = denom > 0
    np.divide(np.asarray(yx, float) - np.asarray(xo, float), denom, out=out, where=ok)
    if out.shape == ():
        return float(out), float(denom)
    return out, denom


def check1_lines(layout):
    lines = []
    for wrong in DRAWN:
        sums, vx, vo = expected_sums(layout, wrong)
        for share in SHARES:
            adjusted = near.adjust(sums, share, vx, vo)
            got, denom = share_of(adjusted[2], adjusted[5], adjusted[4], vx)
            ok = bool(denom > 0 and abs(got - share) < 1e-9)
            shown = got if np.isfinite(got) else float("nan")
            lines.append(
                f"check 1 error {wrong} share {share:.1f} s_hat {shown:.12f} {'PASS' if ok else 'FAIL'}"
            )
    return lines


def check2_lines(layout):
    """The first cell of T-5622, through near.run_cell, on made-up speeds."""
    counts, truth, cover = near.run_cell(layout, 0.68, 0.0, np.random.default_rng(20270102))
    known = {0.1: (2, 2, 396), 0.2: (88, 45, 267), 0.4: (345, 24, 31)}
    lines = []
    for share, (still, cannot, hidden) in known.items():
        got = counts[share]
        ok = (
            got["STILL EXCLUDED"] == still
            and got["CANNOT TELL"] == cannot
            and got["COULD HAVE HIDDEN"] == hidden
        )
        lines.append(
            f"check 2 share {share:.1f} still {got['STILL EXCLUDED']}/{near.STUDIES} "
            f"cannot {got['CANNOT TELL']}/{near.STUDIES} "
            f"hidden {got['COULD HAVE HIDDEN']}/{near.STUDIES} "
            f"{'PASS' if ok else 'FAIL'}"
        )
    truth_s = f"{truth:.4f}"
    ok = truth_s == "0.4875" and int(cover) == 359
    lines.append(f"check 2 truth {truth_s} cover {int(cover)}/{near.STUDIES} {'PASS' if ok else 'FAIL'}")
    return lines


def collect_checks():
    layouts = build_layouts(near.load_seasons())
    lines = row_lines(layouts) + check1_lines(layouts[(1, 1200.0)]) + check2_lines(layouts[(1, 1200.0)])
    return lines, layouts


def checks_pass(lines):
    return all(line.endswith("PASS") for line in lines)


def stationary_series(z, phi, variance):
    """AR(1) over the last axis. z is standard normal. Variance is exact at every index."""
    z = np.asarray(z, float)
    series = np.empty(z.shape)
    series[..., 0] = z[..., 0]
    step = np.sqrt(1.0 - phi * phi)
    for m in range(1, z.shape[-1]):
        series[..., m] = phi * series[..., m - 1] + step * z[..., m]
    return np.sqrt(variance) * series


def fill_fading(layout, wrong, rng, n_studies, phi):
    """near._fill_course, with the recording level replaced by a series over minutes 0..29.

    Draw order for each study and each copy: day factors, track factors, whale courses,
    the series innovations (minute index fastest), minute noise, then the raw t draws.
    """
    speed = np.zeros((n_studies, layout["n_whales"], 30))
    err = np.zeros((n_studies, layout["n_whales"], 30))
    for s in range(n_studies):
        for b in layout["blocks"]:
            z_day = rng.normal(scale=near.DAY_SD, size=len(b["days"]))
            z_track = rng.normal(scale=near.TRACK_SD, size=len(b["whales"]))
            course = rng.normal(scale=np.sqrt(near.WHALE), size=len(b["whales"]))
            z = rng.standard_normal(size=(len(b["recs"]), 30))
            shared = stationary_series(z, phi, near.SHARED)
            eps = rng.normal(scale=np.sqrt(near.MINUTE), size=len(b["minutes"]))
            raw_t = rng.standard_t(5, size=len(b["minutes"]))
            whale_local = np.array([b["windex"][(orig, wid)] for orig, wid, _m, _r in b["minutes"]])
            rec_local = np.array([b["rindex"][orig] for orig, _wid, _m, _r in b["minutes"]])
            day_local = np.empty(len(b["minutes"]), int)
            whale_day = {}
            for r in b["rows"]:
                whale_day[(r["orig_rec"], r["whale"])] = b["dindex"][r["day"]]
                whale_day[(r["orig_rec"], r["comp"])] = b["dindex"][r["day"]]
            for i, (orig, wid, _m, _r) in enumerate(b["minutes"]):
                day_local[i] = whale_day[(orig, wid)]
            global_w = b["offset"] + whale_local
            minutes = np.array([m for _o, _w, m, _r in b["minutes"]])
            ranges = np.array([rng_m for _o, _w, _m, rng_m in b["minutes"]], float)
            level = course[whale_local] + shared[rec_local, minutes] + eps
            speed[s, global_w, minutes] = level
            size = np.exp(z_day[day_local] + z_track[whale_local] - near.SIZE_SHIFT)
            err[s, global_w, minutes] = near.minute_error(wrong, ranges, size, raw_t)
    return speed, err


def vx_by_day(layout):
    """Row contributions to vx, before the (e/2)² scale, totaled on each day."""
    factor = layout["w"] * layout["cos"] ** 2 * layout["r2_comp"] / layout["n_comp"] ** 2
    return np.bincount(layout["g"], factor, minlength=layout["n_days"])


def day_products(y, o, x, w, g, n_days):
    packed = np.stack([y * y, y * o, y * x, o * o, x * x, o * x], axis=-1)
    out = np.zeros((y.shape[0], n_days, 6))
    for s in range(y.shape[0]):
        for k in range(6):
            out[s, :, k] = np.bincount(g, w * packed[s, :, k], minlength=n_days)
    return out


def intervals_of(y, o, x, layout, errors):
    """Point estimates at `errors`, and percentile intervals at 0.57 and 0.81.

    One bad draw, a denominator that is not positive, drops that nominal error's interval.
    """
    n_studies = y.shape[0]
    n_days = layout["n_days"]
    days = day_products(y, o, x, layout["w"], layout["g"], n_days)
    vx_day = vx_by_day(layout)
    idx = np.random.default_rng(0).integers(n_days, size=(near.REPS, n_days))
    total = days.sum(axis=1)
    vx_drawn = vx_day[idx].sum(axis=1)
    vx_full = float(vx_day.sum())
    drawn = np.empty((n_studies, near.REPS, 6))
    for s in range(n_studies):
        drawn[s] = days[s, idx, :].sum(axis=1)
    points = {}
    for e in errors:
        points[e], _denom = share_of(total[:, 2], total[:, 5], total[:, 4], (e / 2.0) ** 2 * vx_full)
    limits = {}
    for e in NOMINAL:
        scale = (e / 2.0) ** 2
        denom = drawn[:, :, 4] - scale * vx_drawn - drawn[:, :, 5]
        good = np.all(denom > 0, axis=1)
        low = np.full(n_studies, np.nan)
        high = np.full(n_studies, np.nan)
        if np.any(good):
            ratio = (drawn[good, :, 2] - drawn[good, :, 5]) / denom[good]
            pct = np.percentile(ratio, [2.5, 97.5], axis=1)
            low[good] = pct[0]
            high[good] = pct[1]
        limits[e] = (low, high)
    return points, limits


def verdict_of(low_lo, high_lo, low_hi, high_hi, asked):
    """Borders: an upper limit equal to the asked share is not still excluded."""
    del low_lo, low_hi
    if not (np.isfinite(high_lo) and np.isfinite(high_hi)):
        return "CANNOT TELL"
    if high_lo < asked and high_hi < asked:
        return "STILL EXCLUDED"
    if high_lo >= asked and high_hi >= asked:
        return "COULD HAVE HIDDEN"
    return "CANNOT TELL"


def is_found(low_lo, high_lo, low_hi, high_hi):
    """Both lower limits strictly above zero, and both intervals defined."""
    return bool(
        np.isfinite(low_lo) and np.isfinite(high_lo)
        and np.isfinite(low_hi) and np.isfinite(high_hi)
        and low_lo > 0 and low_hi > 0
    )


def summarize(limits):
    low_lo, high_lo = limits[0.57]
    low_hi, high_hi = limits[0.81]
    defined = np.isfinite(low_lo) & np.isfinite(high_lo) & np.isfinite(low_hi) & np.isfinite(high_hi)
    found = int(np.sum(defined & (low_lo > 0) & (low_hi > 0)))
    verdicts = {}
    for asked in ASKED:
        still = defined & (high_lo < asked) & (high_hi < asked)
        hidden = defined & (high_lo >= asked) & (high_hi >= asked)
        cannot = ~(still | hidden)
        verdicts[asked] = (int(still.sum()), int(cannot.sum()), int(hidden.sum()))
    return int(np.sum(~defined)), found, verdicts


def fmt_mean(value, digits):
    if not np.isfinite(value):
        return "nan"
    return f"{value:+.{digits}f}"


def run_studies(layout, wrong, share, rng, phi):
    if phi is None:
        speed, err = near._fill_course(layout, wrong, rng, near.STUDIES)
    else:
        speed, err = fill_fading(layout, wrong, rng, near.STUDIES, phi)
    y, o, x, _y0 = near._measured(layout, speed, err, share)
    errors = tuple(dict.fromkeys((wrong, *NOMINAL)))
    points, limits = intervals_of(y, o, x, layout, errors)
    undefined, found, verdicts = summarize(limits)
    means = {}
    missing = {}
    for e, est in points.items():
        ok = np.isfinite(est)
        missing[e] = int(np.sum(~ok))
        means[e] = float(np.mean(est[ok])) if np.any(ok) else float("nan")
    return {
        "undefined": undefined,
        "points_missing": missing[wrong],
        "found": found,
        "verdicts": verdicts,
        "means": means,
        "point_drawn": points[wrong],
        "days": layout["n_days"],
    }


def cell_text(prefix, wrong, share, cell):
    n = near.STUDIES
    head = (
        f"{prefix} days {cell['days']} error {wrong} world {share:.1f} "
        f"undefined {cell['undefined']}/{n} points_missing {cell['points_missing']}/{n} "
        f"found {cell['found']}/{n} mean_drawn {fmt_mean(cell['means'][wrong], 4)} "
        f"mean_0.57 {fmt_mean(cell['means'][0.57], 4)} mean_0.81 {fmt_mean(cell['means'][0.81], 4)}"
    )
    lines = [head]
    for asked in ASKED:
        still, cannot, hidden = cell["verdicts"][asked]
        lines.append(f"share {asked:.1f} still {still}/{n} cannot {cannot}/{n} hidden {hidden}/{n}")
    return lines


def check3_lines(stored):
    lines = []
    n = near.STUDIES
    for share in SHARES:
        est = stored[(1, 1200.0, 0.68, share, None)]["point_drawn"]
        missing = int(np.sum(~np.isfinite(est)))
        if missing or len(est) != n:
            lines.append(
                f"check 3 world {share:.1f} mean nan sd nan se nan off nan FAIL"
            )
            continue
        mean = float(np.mean(est))
        sd = float(np.std(est, ddof=1))
        se = sd / np.sqrt(n)
        off = abs(mean - share)
        ok = off <= 3.0 * se
        lines.append(
            f"check 3 world {share:.1f} mean {mean:+.6f} sd {sd:.6f} "
            f"se {se:.6f} off {off:.6f} {'PASS' if ok else 'FAIL'}"
        )
    return lines


def _still_found(cell):
    return cell["verdicts"][0.2][0], cell["found"]


def gate_lines(stored):
    n = near.STUDIES
    null = stored[(1, 1200.0, 0.68, 0.0, None)]
    follower = stored[(1, 1200.0, 0.68, 0.2, None)]
    null_still, null_found = _still_found(null)
    follower_still, _found = _still_found(follower)
    open_gate = null_still >= 320 and follower_still <= 40 and null_found <= 20
    lines = [
        (
            f"GATE cut 1200 copies 1 error 0.68 null fifth still {null_still}/{n} "
            f"follower fifth still {follower_still}/{n} null found {null_found}/{n}"
        ),
        "GATE open yes" if open_gate else "GATE open no",
    ]
    for copies, days in ((2, 44), (4, 88)):
        a, c = _still_found(stored[(copies, 1200.0, 0.68, 0.0, None)])
        b, _f = _still_found(stored[(copies, 1200.0, 0.68, 0.2, None)])
        lines.append(
            f"DAYS copies {copies} days {days} error 0.68 null fifth still {a}/{n} "
            f"follower fifth still {b}/{n} null found {c}/{n} decides nothing"
        )
    full_null = stored[(1, 0.0, 0.68, 0.0, None)]
    full_follower = stored[(1, 0.0, 0.68, 0.2, None)]
    a, c = _still_found(full_null)
    b, _f = _still_found(full_follower)
    lines.append(
        f"DAYS cut 0 days {full_null['days']} error 0.68 null fifth still {a}/{n} "
        f"follower fifth still {b}/{n} null found {c}/{n} decides nothing"
    )
    for copies, days in ((1, 22), (4, 88)):
        for phi in PHIS:
            quiet = stored[(copies, 1200.0, 0.68, 0.0, phi)]
            fifth = stored[(copies, 1200.0, 0.68, 0.2, phi)]
            a, c = _still_found(quiet)
            b, _f = _still_found(fifth)
            lines.append(
                f"FADE phi {phi:.2f} days {days} null fifth still {a}/{n} "
                f"follower fifth still {b}/{n} null found {c}/{n} "
                f"mean_null {fmt_mean(quiet['means'][0.68], 4)} "
                f"mean_fifth {fmt_mean(fifth['means'][0.68], 4)}"
            )
    return lines


def write_checks(out_dir, lines):
    text = "\n".join(lines) + "\n"
    (Path(out_dir) / "check.txt").write_text(text)
    sys.stdout.write(text)
    return text


def cmd_check():
    lines, _layouts = collect_checks()
    write_checks(HERE, lines)
    return 0 if checks_pass(lines) else 1


def cmd_trial(out_dir=None):
    out_dir = HERE if out_dir is None else Path(out_dir)
    lines, layouts = collect_checks()
    write_checks(out_dir, lines)
    if not checks_pass(lines):
        sys.stdout.write("trial refused: a check fails\n")
        return 1
    rng = np.random.default_rng(20270102)
    stored = {}
    body = [
        "follower-share trial",
        f"studies {near.STUDIES}",
        "seed 20270102",
        "bootstrap seed 0 reps 4000",
        "order copies cut wrong share, then cut 0, then fade phi copies share",
    ]
    for copies in near.LAYOUTS:
        for cut in (1200.0, 1000.0):
            layout = layouts[(copies, cut)]
            for wrong in DRAWN:
                for share in SHARES:
                    prefix = f"cut {cut:.0f} copies {copies}"
                    sys.stderr.write(f"{prefix} error {wrong} world {share}\n")
                    sys.stderr.flush()
                    cell = run_studies(layout, wrong, share, rng, None)
                    stored[(copies, cut, wrong, share, None)] = cell
                    body.extend(cell_text(prefix, wrong, share, cell))
    layout = layouts[(1, 0.0)]
    for wrong in DRAWN:
        for share in SHARES:
            prefix = "cut 0 copies 1"
            sys.stderr.write(f"{prefix} error {wrong} world {share}\n")
            sys.stderr.flush()
            cell = run_studies(layout, wrong, share, rng, None)
            stored[(1, 0.0, wrong, share, None)] = cell
            body.extend(cell_text(prefix, wrong, share, cell))
    for copies in (1, 4):
        layout = layouts[(copies, 1200.0)]
        for phi in PHIS:
            for share in (0.0, 0.2):
                prefix = f"fade phi {phi:.2f} cut 1200 copies {copies}"
                sys.stderr.write(f"{prefix} error 0.68 world {share}\n")
                sys.stderr.flush()
                cell = run_studies(layout, 0.68, share, rng, phi)
                stored[(copies, 1200.0, 0.68, share, phi)] = cell
                body.extend(cell_text(prefix, 0.68, share, cell))
    body.extend(check3_lines(stored))
    body.extend(gate_lines(stored))
    text = "\n".join(body) + "\n"
    (out_dir / "trial.txt").write_text(text)
    sys.stdout.write(text)
    return 0


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "check":
        return cmd_check()
    if cmd == "trial":
        return cmd_trial()
    sys.stdout.write("usage: share.py check|trial\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
