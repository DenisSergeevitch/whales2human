"""Second scorer, written from plan.md alone by an agent that had not seen size_pace.py.
One line, marked in row(), was changed by the plan's author after "as printed" became "unrounded".
Limits are whole numbers: times in microseconds, estimates in 0.01 ms, sizes in 0.0025 ms.
CHOICE n marks a place where the words left a choice. recount_score.py runs it on the real pace;
run by itself (workbook, output folder) it does the rehearsal with false pace.
"""
import collections, csv, datetime, itertools, os, sys
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
import numpy as np, openpyxl

SAMPLE = {'sys': 'systematic recordings', '1st': '1st clicks'}   # plan Rule: the two sample labels
SEED = 2026
TOL = 1e-12
GAP_LO, GAP_HI = 300000, 2000000               # 0.3 to 2 s; "outside belongs to no train" makes both ends in
CASES = [('within date', None, False), ('within date 2.7 ms and up', 2.7, False), ('within recording', None, True)]


def _num(v):
    """Exact decimal of a cell, or None if empty, NA, not a number or infinite. CHOICE 3: numeric text is a number."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        s = repr(v)
    elif isinstance(v, str):
        s = v.strip()
    else:
        return None
    try:
        d = Decimal(s)
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def _scaled(v, factor):
    d = _num(v)
    return None if d is None else int((d * factor).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _date(v):
    # CHOICE 2: layout A sheet name = unit, B sample, C date, D recording, E time in s, F-H estimates in ms
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    raise ValueError(f'date cell is not a date: {v!r}')


def load(path, kind):
    """Return {(unit, date, recording): [(time_us, [est_hund or None x3]), ...]} for one sample."""
    raw = []
    wb = openpyxl.load_workbook(path, read_only=True)
    for ws in wb:
        it = ws.iter_rows(values_only=True)
        next(it)
        for r in it:
            t = _scaled(r[4], 1000000)               # a time that is not a number is not read (CHOICE 7)
            if t is None:
                continue
            name = str(r[3]).strip() if r[3] is not None else ''
            if not name:
                raise ValueError(f'{ws.title}: row with a time has no recording name')
            raw.append((str(r[1]).strip().lower(), ws.title, _date(r[2]), name, t,
                        [_scaled(v, 100) for v in r[5:8]]))
    use = [x[1:] for x in raw if x[0] == SAMPLE[kind]]
    if not use:
        raise SystemExit(f'sample {kind}: label {SAMPLE[kind]!r} not found')
    where = collections.defaultdict(set)
    for unit, date, name, t, e in use:
        where[name].add((unit, date))
    rec = collections.defaultdict(list)
    for unit, date, name, t, e in use:
        if len(where[name]) == 1:                    # a name under two units or dates is dropped
            rec[(unit, date, name)].append((t, e))
    print(f'sample {kind}: label {SAMPLE[kind]!r}, rows {len(use)}, recordings {len(rec)}')
    return rec


def click_q(ests):
    """Size of one click in quarter hundredths, or None (plan step 3)."""
    e = sorted(v for v in ests if v is not None)
    if len(e) < 2:
        return None
    if len(e) == 2:
        d, q = e[1] - e[0], 2 * (e[0] + e[1])
    else:
        a, b, c = e
        if b - a < c - b:
            d, q = b - a, 2 * (a + b)
        elif c - b < b - a:
            d, q = c - b, 2 * (b + c)
        else:
            d, q = b - a, 4 * b                      # CHOICE 5: equally close pairs -> the shared middle estimate
    if d > 10 or not 720 <= q <= 2000:               # at most 0.10 ms apart; size 1.8 to 5 ms
        return None
    return q


def ratio_ok(g, h):
    return 4 * max(g, h) <= 5 * min(g, h)            # longer <= 1.25 x shorter, exactly


def runs_of(t):
    """Runs of clicks (first, last index) (plan step 4). A breaking gap starts the next run;
    a gap outside 0.3 to 2 s belongs to no run and the next run starts at the click after it."""
    out, start, prev = [], 0, None
    for i in range(1, len(t)):
        g = t[i] - t[i - 1]
        if not GAP_LO <= g <= GAP_HI:
            out.append((start, i - 1))
            start, prev = i, None
        elif prev is None or ratio_ok(g, prev):
            prev = g
        else:
            out.append((start, i - 1))
            start, prev = i - 1, g
    out.append((start, len(t) - 1))
    return [(s, e) for s, e in out if e - s + 1 >= 10]


def trains(rec):
    """List of (unit, date, recording, first_click_us, clicks, size_ms, log_pace), sorted by unit, date, recording, time."""
    out = []
    for (unit, date, name), rows in sorted(rec.items()):
        rows = sorted(rows, key=lambda r: r[0])      # stable: equal times keep sheet order
        kept, prev_raw = [], None
        for t, e in rows:
            if prev_raw is None or t - prev_raw > 20000:   # 20 ms or less after the raw click before: dropped
                kept.append((t, click_q(e)))
            prev_raw = t
        ts = [t for t, _ in kept]
        qs = [q for _, q in kept]
        for s, e in runs_of(ts):
            sized = sorted(q for q in qs[s:e + 1] if q is not None)
            n = len(sized)
            if n < 8:
                continue
            med = sized[n // 2] if n % 2 else (sized[n // 2 - 1] + sized[n // 2]) // 2   # all q are even
            if 10 * sum(abs(q - med) <= 60 for q in sized) < 7 * n:
                continue
            gaps = sorted(ts[i + 1] - ts[i] for i in range(s, e))
            m = len(gaps)
            gm = gaps[m // 2] if m % 2 else (gaps[m // 2 - 1] + gaps[m // 2]) / 2   # CHOICE 14: even median in us
            out.append((unit, date, name, ts[s], e - s + 1, med / 400, float(np.log(gm / 1e6))))
    return out


def score(tr, pace, lo=None, inside=False):
    """pace: one value per train of tr, shuffled (never the real pace). lo: keep trains of size >= lo ms.
    inside: within recording, so unit-date means unit, date and recording, also in the cells."""
    lo_q = None if lo is None else round(lo * 400)
    cells = collections.defaultdict(list)
    n_tr = 0
    for r, y in zip(tr, pace):
        q = round(r[5] * 400)
        if lo_q is not None and q < lo_q:
            continue
        n_tr += 1
        cells[(r[0], r[1], r[2] if inside else '', (q + 20) // 40)].append(y)   # bin n = centre n/10 ms
    groups = collections.defaultdict(list)
    for (u, d, rec, b), ys in cells.items():
        groups[(u, d, rec)].append((b / 10, float(np.mean(ys))))
    U = sorted({r[0] for r in tr})                   # all units of the sample take part in the flips
    num = dict.fromkeys(U, 0.0)
    den = dict.fromkeys(U, 0.0)
    g2 = c2 = 0
    for (u, d, rec), cs in groups.items():
        if len(cs) < 2:
            continue
        g2 += 1
        c2 += len(cs)
        x = np.array(cs)
        dx = x[:, 0] - x[:, 0].mean()
        dy = x[:, 1] - x[:, 1].mean()
        num[u] += float(dx @ dy) / len(cs)
        den[u] += float(dx @ dx) / len(cs)
    a = np.array([num[u] for u in U])
    b = np.array([den[u] for u in U])
    A, B = a.sum(), b.sum()
    signs = np.array(list(itertools.product((1, -1), repeat=len(U))), dtype=float)   # 2^units ways
    S = signs @ a
    ap = a - 0.10 * b                                # "below +0.10": offset per unit before the flips
    Sp, Ap = signs @ ap, ap.sum()
    loo = {u: ((A - a[i]) / (B - b[i]) if B - b[i] != 0 else float('nan')) for i, u in enumerate(U)}
    return dict(slope=float(A / B) if B else float('nan'), loo=loo,
                p_slower=float(np.mean(S >= A - TOL)), p_faster=float(np.mean(S <= A + TOL)),
                p_below=float(np.mean(Sp <= Ap + TOL)), p_above=float(np.mean(Sp >= Ap - TOL)),
                n_trains=n_tr, groups2=g2, cells2=c2, units=len(U))


def row(score_all_sizes, score_from_2_7):
    """Reading table row (1 to 5) for the systematic sample; first matching row counts.
    Both arguments are what score() returns. Row 1 uses the slope as printed (3 decimals), no test against 0.10."""
    a, b = score_all_sizes, score_from_2_7
    printed = b['slope']                             # plan now says unrounded; line changed by the plan's author
    if a['p_slower'] <= .05 and printed >= 0.10 and b['p_slower'] <= .05:
        return 1
    if a['p_slower'] <= .05:
        return 2
    if a['p_faster'] <= .05:
        return 3
    if a['p_below'] <= .05:
        return 4
    return 5


def main(xlsx, outdir):
    os.makedirs(outdir, exist_ok=True)
    rng = np.random.default_rng(SEED)
    lines, res = [], {}
    for kind, csv_name in (('sys', 'trains_sys_v3.csv'), ('1st', 'trains_1st_v3.csv')):
        T = trains(load(xlsx, kind))
        with open(os.path.join(outdir, csv_name), 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['unit', 'date', 'recording', 'first_click_us', 'clicks', 'size_ms'])
            w.writerows(r[:6] for r in T)
        pace = np.array([r[6] for r in T])           # the real pace is only ever passed in shuffled
        units = len({r[0] for r in T})
        lines.append(f'{kind}: trains {len(T)}, units {units}, sign flips {2 ** units}')
        for label, lo, inside in CASES:
            s = score(T, rng.permutation(pace), lo, inside)   # one permutation per printed case
            res[(kind, label)] = s
            unit_word = 'recordings' if inside else 'unit-dates'
            lines.append(f'{kind} | {label} | trains {s["n_trains"]} | {unit_word} with 2+ sizes {s["groups2"]}, '
                         f'cells in them {s["cells2"]} | slope {s["slope"]:+.3f} | slower {s["p_slower"]:.4f} '
                         f'faster {s["p_faster"]:.4f} below+0.10 {s["p_below"]:.4f} above+0.10 {s["p_above"]:.4f}')
            lines.append('   leave one unit out: ' + ' '.join(f'{u} {v:+.3f}' for u, v in s['loo'].items()))
    r = row(res[('sys', CASES[0][0])], res[('sys', CASES[1][0])])
    lines.insert(0, 'REHEARSAL, NOT A RESULT: pace shuffled across the whole sample, seed 2026, one permutation per case.')
    lines.append(f'systematic sample, reading-table row from the rehearsal values: {r}')
    text = '\n'.join(lines) + '\n'
    with open(os.path.join(outdir, 'rehearsal_v3.txt'), 'w') as f:
        f.write(text)
    print(text, end='')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
