"""How far the bouts, the listener score and H2 of T-2038 move when the bearing grid starts somewhere else.

The method is experiments/slow-bout-grid/plan.md. This program calls bouts, listeners,
beginnings, exposures, answers and interval in experiments/slow-listeners/slow.py.
It does not reimplement them. The H2 function is the one in the program of T-5613
(https://github.com/DenisSergeevitch/whales2human/pull/5613): Line, Table and p_flipped,
with begins rounded to 0.01 s before the onset step.

    python3 -I -B experiments/slow-bout-grid/test_grid.py
    python3 -I -B experiments/slow-bout-grid/grid.py DATA experiments/slow-bout-grid/output.txt experiments/slow-bout-grid/starts.csv

DATA is the folder of 2022.parquet, 2023.parquet and 2024.parquet. One process.
"""
import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments" / p) for p in ("slow-listeners", "whale-minutes", "adeon")]
import slow

STARTS = tuple(k / 4 for k in range(16))
# Two readings the plan did not name. The run of the plan is "admit" and "full". readings.py counts the others.
# TIES: the release stores loud to 0.1 and low and alike to 0.01. "admit" lets a value stored on a gate pass,
# "reject" makes it fail. BEGIN: the beginning of a bout as bouts() returns it, or "rounded" to 0.01 s as
# slow.table writes it, before the score.
TIES = "admit"
BEGIN = "full"
PAIRS = (("2022+2024", ("2022", "2024")), ("2023", ("2023",)))
YEARS = ("2022", "2023", "2024")
PREFIX = {"2022": "AMAR511", "2023": "AMAR700", "2024": "AMAR370"}
RECORDINGS = {"2022": 3654, "2023": 3030, "2024": 2695}

PARQUET = {
    "2022": "cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc",
    "2023": "ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03",
    "2024": "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625",
}
FILES = {
    "experiments/slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
    "experiments/whale-minutes/recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "experiments/whale-minutes/recordings/2022.csv.gz": "2babd9ff9420d8ef5a14a3d12b902ef641f4056e6a796b81c2409477056c14bf",
    "experiments/whale-minutes/recordings/2023.csv.gz": "fa271377246c60fa783e0fdff4b2eb4ec8f455230626383ccce8c1311fa7c201",
    "experiments/whale-minutes/recordings/2024.csv.gz": "6d7df56c72851186bca5cb494dd69f4b5d56803f8bf1ebefbb9841840e2dbbd8",
    "experiments/slow-listeners/2022-bouts.csv": "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
    "experiments/slow-listeners/2022-listeners.csv": "01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4",
    "experiments/slow-listeners/2022-recordings.csv": "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
    "experiments/slow-listeners/2023-bouts.csv": "173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b",
    "experiments/slow-listeners/2023-listeners.csv": "43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919",
    "experiments/slow-listeners/2023-recordings.csv": "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
    "experiments/slow-listeners/2024-bouts.csv": "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
    "experiments/slow-listeners/2024-listeners.csv": "9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40",
    "experiments/slow-listeners/2024-recordings.csv": "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
}
# Counts, mean to six decimals, H2 points and p to four decimals. T-5613 recount.txt and onset.txt.
KNOWN = {
    ("earlier", "2022+2024"): (755, 528, 1078, "-0.010745", "-0.7293", "0.1451"),
    ("earlier", "2023"): (344, 235, 574, "-0.015244", "-1.1047", "0.1083"),
    ("corrected", "2022+2024"): (750, 523, 1065, "-0.015180", "-0.8690", "0.0877"),
    ("corrected", "2023"): (356, 237, 580, "-0.022701", "-1.5218", "0.0267"),
}
PUBLISHED_H2 = {
    "2022+2024": ("-0.6622", "0.2029"),
    "2023": ("-0.8463", "0.1827"),
}
HUNTING = "THEY GO ON HUNTING, no change of more than 0.04"
NOT_ANSWERED = "NOT ANSWERED, at most half as often again"
CSV_FIELDS = (
    "array", "seasons", "start", "bouts", "beginnings", "cases", "bouts_matched_to_0",
    "mean_change", "interval_low", "interval_high", "band_low", "band_high", "verdict_1",
    "answers", "answers_low", "answers_high", "near", "verdict_2", "h2_points", "h2_p",
)


def turn(x):
    """Same map as slow.turn: onto [-180, 180), with +180 and -180 both landing on -180."""
    return (x + 180) % 360 - 180


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_files():
    bad = []
    for rel, want in FILES.items():
        got = sha256(ROOT / rel)
        if got != want:
            bad.append(rel)
    return bad


def median(values):
    xs = sorted(values)
    n = len(xs)
    if n == 0:
        return None
    if n % 2:
        return xs[n // 2]
    return 0.5 * (xs[n // 2 - 1] + xs[n // 2])


def shift_fails(unmatched, total):
    """More than 1% unmatched. One percent exactly does not fail."""
    if total <= 0:
        return True
    return unmatched / total > 0.01


def known_fails(bouts, beginnings, cases, mean, points, p, key):
    """True when the printed figures are not the figures of T-5613."""
    want = KNOWN[key]
    got = (bouts, beginnings, cases, f"{mean:+.6f}", f"{points:.4f}", f"{p:.4f}")
    return got != want


def published_h2_fails(points, p, seasons):
    want = PUBLISHED_H2[seasons]
    return (f"{points:.4f}", f"{p:.4f}") != want


def match_turned(b0, b4):
    """One-to-one on the same begin. A pair matches when the bearing is turn(b + 4) within 1e-9.

    Returns the unmatched bouts of c = 0 as (recording, begin).
    """
    pool = {}
    for name, rows in b4.items():
        pool[name] = list(rows)
    unmatched = []
    for name, rows in b0.items():
        used = set()
        for v in rows:
            hit = None
            for j, q in enumerate(pool.get(name, [])):
                if j in used or q["begin"] != v["begin"]:
                    continue
                if abs(float(turn(q["bearing"] - turn(v["bearing"] + 4)))) <= 1e-9:
                    hit = j
                    break
            if hit is None:
                unmatched.append((name, v["begin"]))
            else:
                used.add(hit)
    return unmatched


def partners(source, target, tol=0.5):
    """Bouts of source that have some bout of target within tol seconds in the same recording.

    Not one to one. Returns (matched, unmatched as (recording, begin)).
    """
    index = {name: np.array([r["begin"] for r in rows]) for name, rows in target.items()}
    matched, unmatched = 0, []
    for name, rows in source.items():
        peers = index.get(name)
        for r in rows:
            if peers is not None and peers.size and np.any(np.abs(peers - r["begin"]) <= tol):
                matched += 1
            else:
                unmatched.append((name, r["begin"]))
    return matched, unmatched


def stable_keys(b0, others, tol=0.5):
    """Bouts of c = 0 that have a bout within tol at every other start. Not one to one."""
    indexes = [{name: np.array([r["begin"] for r in rows]) for name, rows in b.items()} for b in others]
    kept, total = [], 0
    for name, rows in b0.items():
        for r in rows:
            total += 1
            if all(_near(idx.get(name), r["begin"], tol) for idx in indexes):
                kept.append((name, r["begin"]))
    return kept, total


def _near(peers, begin, tol):
    return peers is not None and peers.size and bool(np.any(np.abs(peers - begin) <= tol))


def restricted_bouts(R, B, stable, tol=0.5):
    """Beginnings of the full set whose own begin lies within tol of a stable bout.

    beginnings runs on all of B first. The returned table holds only the kept beginnings,
    which stays inside the 90 s rule because those beginnings are already more than 90 s apart.
    """
    by_name = {}
    for name, begin in stable:
        by_name.setdefault(name, []).append(begin)
    by_name = {name: np.array(v) for name, v in by_name.items()}
    kept = {}
    for name, v in slow.beginnings(R, B, slow.WINDOW):
        if _near(by_name.get(name), v["begin"], tol):
            kept.setdefault(name, []).append(v)
    return kept


def verdict_1(low, high, score, band_low, band_high):
    """The branch order in slow.score. Hunting is tried first."""
    if low > -slow.MARGIN and high < slow.MARGIN:
        return HUNTING
    if (low > 0 or high < 0) and not (band_low <= score <= band_high):
        return "A REACTION"
    return "open"


def verdict_2(low, high, near):
    if low > 0:
        return "ANSWERED"
    if high < near / 2:
        return NOT_ANSWERED
    return "open"


def criterion_1(R, B, L):
    x = slow.exposures(R, B, L)
    if len(x) == 0 or x.ndim != 2:
        return None
    score, (low, high), weeks = slow.interval(x[:, 0], x[:, 2] - x[:, 1])
    rng = np.random.default_rng(1)
    null = np.array([
        np.subtract(*slow.exposures(R, B, L, chance=rng)[:, [2, 1]].mean(0))
        for _ in range(200)
    ])
    band_low, band_high = (float(v) for v in np.percentile(null, [2.5, 97.5]))
    return {
        "mean": float(score), "low": float(low), "high": float(high), "weeks": int(weeks),
        "cases": int(len(x)), "band_low": band_low, "band_high": band_high,
        "verdict": verdict_1(low, high, score, band_low, band_high),
    }


def criterion_1_mean(R, B, L):
    """The mean and its interval, without the random-moment band. Used on the restricted set."""
    x = slow.exposures(R, B, L)
    if len(x) == 0 or x.ndim != 2:
        return None
    score, (low, high), weeks = slow.interval(x[:, 0], x[:, 2] - x[:, 1])
    return {"mean": float(score), "low": float(low), "high": float(high), "weeks": int(weeks), "cases": int(len(x))}


def criterion_2(R, B):
    a = slow.answers(R, B)
    if len(a) == 0 or a.ndim != 2:
        return None

    def f(k):
        return a[k, 1].sum() / len(a[k]) - a[k, 2].sum() / a[k, 3].sum()

    u = np.unique(a[:, 0])
    idx = [np.flatnonzero(a[:, 0] == v) for v in u]
    rng = np.random.default_rng(0)
    draws = [f(np.concatenate([idx[i] for i in rng.integers(0, len(u), len(u))])) for _ in range(4000)]
    low, high = (float(v) for v in np.percentile(draws, [2.5, 97.5]))
    near = float(a[:, 2].sum() / a[:, 3].sum())
    score = float(f(np.arange(len(a))))
    return {
        "score": score, "low": low, "high": high, "near": near, "weeks": int(len(u)),
        "bouts": int(len(a)), "verdict": verdict_2(low, high, near),
    }


def h2_modules():
    for folder in ("onset-lean", "onset-flip"):
        path = str(ROOT / "experiments" / folder)
        if path not in sys.path:
            sys.path.insert(0, path)
    tools = str(ROOT / "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    import lean
    import onset_bench as ob
    import flip
    return lean, ob, flip


def h2_from_beginnings(records):
    """records: (week, residual, cases) for each beginning that has a listener."""
    if not records or sum(r[2] for r in records) == 0:
        return None
    _, ob, flip = h2_modules()
    num, cases = ob.by_weeks(None, records)
    return {
        "points": 100.0 * sum(num) / sum(cases) / ob.MINUTE,
        "p": flip.p_flipped(num),
        "cases": int(sum(cases)),
        "beginnings": len(records),
        "weeks": len(num),
    }


def beginning_residuals(R, B, L):
    """One row per beginning in a recording that has a listener. Full-precision begin is kept for the match."""
    lean, ob, flip = h2_modules()
    del flip
    out = []
    for name, seconds in R.items():
        listeners = L.get(name)
        bouts = B.get(name)
        if not listeners or not bouts:
            continue
        begins = [v for _, v in slow.beginnings({name: seconds}, {name: bouts}, slow.WINDOW)]
        if not begins:
            continue
        if ob.week(name) != slow.minute(name) // 10080:
            raise SystemExit(f"week mismatch {name}")
        steps = [row[2] for row in listeners]
        table = ob.Table(steps, seconds)
        line = lean.Line(table)
        for v in begins:
            begin = round(float(v["begin"]), 2)
            residual = line.residuals(round(begin / ob.BIN))[1]
            out.append({
                "name": name, "begin": float(v["begin"]), "week": ob.week(name),
                "residual": residual, "cases": table.cases,
            })
    return out


def h2_of_rows(rows):
    return h2_from_beginnings([(r["week"], r["residual"], r["cases"]) for r in rows])


def count_beginnings(R, B):
    return sum(1 for _ in slow.beginnings(R, B, slow.WINDOW))


def n_bouts(B):
    return sum(map(len, B.values()))


def merge(frames):
    R, B, L = {}, {}, {}
    for r, b, l in frames:
        R.update(r)
        B.update(b)
        L.update(l)
    return R, B, L


def listener_bins(times, seconds):
    edges = np.arange(0, seconds + slow.BIN, slow.BIN)
    return np.minimum(np.histogram(times, edges)[0], 35)


def build(pack, c):
    if BEGIN not in ("full", "rounded"):
        raise SystemExit(f"BEGIN is {BEGIN!r}")
    R = dict(pack["R"])
    B, L = {}, {}
    for name, (t, az, loud, low) in pack["clicks"].items():
        if len(t) < 5:
            continue
        azc = turn(az + c)
        rows = slow.bouts(t, azc, loud, low)
        if not rows:
            continue
        begin = (lambda x: round(float(x), 2)) if BEGIN == "rounded" else float
        B[name] = [dict(begin=begin(q[0]), end=float(q[1]), bearing=float(q[5]), snr=float(q[6])) for q in rows]
        L[name] = [
            ("listener", float(centre), listener_bins(times, R[name]), np.zeros(0, int))
            for centre, times in slow.listeners(t, azc, [q[5] for q in rows])
        ]
    return R, B, L


def load_year(data, year):
    import pyarrow.parquet as pq
    import lander
    import listen

    path = Path(data) / f"{year}.parquet"
    digest = sha256(path)
    if digest != PARQUET[year]:
        raise SystemExit(f"{year}.parquet hash {digest} is not the hash in the plan")
    old = {k: np.array(v) for k, v in json.loads((ROOT / "experiments/slow-listeners/array.json").read_text())[year].items()}
    new = listen.arrays()[year]
    table = pq.read_table(path, columns=["recording", "second", "loud", "low", "alike", "x", "y", "up"])
    rec = np.array(table.column("recording").to_pylist())
    col = {c: table.column(c).to_numpy(zero_copy_only=False).astype(float) for c in ("second", "loud", "low", "alike", "x", "y", "up")}
    if TIES == "reject":
        col["loud"], col["low"], col["alike"] = np.round(col["loud"], 1), np.round(col["low"], 2), np.round(col["alike"], 2)
    elif TIES != "admit":
        raise SystemExit(f"TIES is {TIES!r}")
    v_c = np.column_stack([col["x"], col["y"], col["up"]])
    v_e = v_c @ np.linalg.inv(new["T"]).T @ old["T"].T
    with gzip.open(ROOT / f"experiments/whale-minutes/recordings/{year}.csv.gz", "rt") as f:
        seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(f)}
    if len(seconds) != RECORDINGS[year]:
        raise SystemExit(f"{year} has {len(seconds)} recordings, the plan has {RECORDINGS[year]}")
    missing = set(rec.tolist()) - set(seconds)
    if missing:
        raise SystemExit(f"{year} has {len(missing)} release stamps that are not in the recording table")
    names = {stamp: f"{PREFIX[year]}.{stamp}" for stamp in seconds}
    out = {}
    for which, v, up in (("earlier", v_e, old["up"]), ("corrected", v_c, new["up"])):
        n = np.linalg.norm(v, axis=1)
        ok = (np.abs(n - 1) < 0.12) & (col["loud"] > 11.8) & (col["alike"] > 0.4)
        az = lander.azel(v[ok] / n[ok, None], np.array(up, float))[0]
        rname = np.array([names[s] for s in rec[ok]])
        sec, loud, low = col["second"][ok], col["loud"][ok], col["low"][ok]
        order = np.lexsort((sec, rname))
        rname, sec, loud, low, az = rname[order], sec[order], loud[order], low[order], az[order]
        cuts = np.flatnonzero(rname[1:] != rname[:-1]) + 1
        clicks = {}
        for i in np.split(np.arange(len(rname)), cuts):
            if len(i) < 5:
                continue
            clicks[rname[i[0]]] = (sec[i], az[i], loud[i], low[i])
        out[which] = {"R": {names[s]: seconds[s] for s in seconds}, "clicks": clicks}
    return out


def published_frames(years):
    """The published bouts and listener strings, for the H2 check only."""
    results = []
    for year in years:
        seconds = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{year}-recordings.csv"))}
        bouts, heard = {}, {}
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{year}-bouts.csv")):
            bouts.setdefault(r["recording"], []).append(dict(begin=float(r["begin"]), end=float(r["end"]), bearing=float(r["bearing"]), snr=0.0))
        for r in csv.DictReader(open(ROOT / f"experiments/slow-listeners/{year}-listeners.csv")):
            if r["who"] == "listener":
                bins = np.array([int(ch, 36) for ch in r["clicks_in_5s"]])
                heard.setdefault(r["recording"], []).append(("listener", float(r["bearing"]), bins, np.zeros(0, int)))
        results.append((seconds, bouts, heard))
    return merge(results)


def score_frame(R, B, L):
    c1 = criterion_1(R, B, L)
    c2 = criterion_2(R, B)
    rows = beginning_residuals(R, B, L)
    h2 = h2_of_rows(rows)
    return {
        "bouts": n_bouts(B),
        "beginnings": count_beginnings(R, B),
        "cases": 0 if c1 is None else c1["cases"],
        "c1": c1, "c2": c2, "h2": h2, "residuals": rows, "R": R, "B": B, "L": L,
    }


def fmt_h2(h2):
    if h2 is None:
        return "h2 none p none"
    return f"h2 {h2['points']:.4f} p {h2['p']:.4f} h2_cases {h2['cases']} h2_beginnings {h2['beginnings']} h2_weeks {h2['weeks']}"


def line_start(array, seasons, c, got, matched):
    c1, c2, h2 = got["c1"], got["c2"], got["h2"]
    return " ".join([
        f"start {array} {seasons} c={c:.2f}",
        f"bouts {got['bouts']} beginnings {got['beginnings']} cases {got['cases']}",
        f"matched {matched} unmatched {got['bouts'] - matched}",
        "mean none" if c1 is None else f"mean {c1['mean']:+.6f} interval {c1['low']:+.6f} {c1['high']:+.6f} band {c1['band_low']:+.6f} {c1['band_high']:+.6f} verdict {c1['verdict']}",
        "answers none" if c2 is None else f"answers {c2['score']:+.6f} interval {c2['low']:+.6f} {c2['high']:+.6f} near {c2['near']:.6f} verdict {c2['verdict']}",
        fmt_h2(h2),
    ])


def csv_row(array, seasons, c, got, matched):
    c1, c2, h2 = got["c1"], got["c2"], got["h2"]
    return {
        "array": array, "seasons": seasons, "start": f"{c:.2f}",
        "bouts": got["bouts"], "beginnings": got["beginnings"], "cases": got["cases"],
        "bouts_matched_to_0": matched,
        "mean_change": "" if c1 is None else f"{c1['mean']:.10f}",
        "interval_low": "" if c1 is None else f"{c1['low']:.10f}",
        "interval_high": "" if c1 is None else f"{c1['high']:.10f}",
        "band_low": "" if c1 is None else f"{c1['band_low']:.10f}",
        "band_high": "" if c1 is None else f"{c1['band_high']:.10f}",
        "verdict_1": "" if c1 is None else c1["verdict"],
        "answers": "" if c2 is None else f"{c2['score']:.10f}",
        "answers_low": "" if c2 is None else f"{c2['low']:.10f}",
        "answers_high": "" if c2 is None else f"{c2['high']:.10f}",
        "near": "" if c2 is None else f"{c2['near']:.10f}",
        "verdict_2": "" if c2 is None else c2["verdict"],
        "h2_points": "" if h2 is None else f"{h2['points']:.10f}",
        "h2_p": "" if h2 is None else f"{h2['p']:.10f}",
    }


def triplet(values):
    return f"smallest {min(values)} median {median(values)} largest {max(values)}"


def triplet_f(values, digits):
    return f"smallest {min(values):.{digits}f} median {median(values):.{digits}f} largest {max(values):.{digits}f}"


def inside(value, values):
    return min(values) <= value <= max(values)


def reading_size(e_inside, c_inside, share_ok):
    if e_inside and c_inside and share_ok:
        return "of the size of a grid accident"
    if not e_inside and not c_inside:
        return "larger than a grid accident"
    return "mixed"


def reading_spread(span):
    if span > 0.02:
        return "wider than 0.02"
    if span < 0.02:
        return "under 0.02"
    return "equal to 0.02"


def restrict_summary(got, stable):
    kept = restricted_bouts(got["R"], got["B"], stable)
    c1 = criterion_1_mean(got["R"], kept, got["L"])
    kept_begins = {(name, v["begin"]) for name, rows in kept.items() for v in rows}
    rows = [r for r in got["residuals"] if (r["name"], r["begin"]) in kept_begins]
    # The residual row keeps the full-precision begin. A restricted beginning is that same object.
    h2 = h2_of_rows(rows)
    return c1, h2


def write_output(path, lines):
    Path(path).write_text("\n".join(lines) + "\n")


def main(data, out_path, csv_path):
    lines = []
    bad = check_files()
    if bad:
        lines.append("hash check FAIL " + " ".join(bad))
        lines.append("STOP")
        write_output(out_path, lines)
        return 2
    lines.append("hash check PASS")

    published = {}
    for label, years in PAIRS:
        frame = published_frames(years)
        h2 = h2_of_rows(beginning_residuals(frame[0], frame[1], frame[2]))
        published[label] = h2
        ok = h2 is not None and not published_h2_fails(h2["points"], h2["p"], label)
        lines.append(f"check1 published {label} {fmt_h2(h2)} {'PASS' if ok else 'FAIL'}")
        if not ok:
            lines.append("STOP")
            write_output(out_path, lines)
            return 2

    print("loading the three seasons", file=sys.stderr, flush=True)
    loaded = {year: load_year(data, year) for year in YEARS}
    built = {}
    for array in ("earlier", "corrected"):
        for c in (0.0, 4.0):
            print(f"build {array} c={c}", file=sys.stderr, flush=True)
            seasons = {year: build(loaded[year][array], c) for year in YEARS}
            built[(array, c)] = seasons

    failed = False
    for array in ("earlier", "corrected"):
        seasons = built[(array, 0.0)]
        for label, years in PAIRS:
            got = score_frame(*merge(seasons[y] for y in years))
            built[(array, 0.0, label)] = got
            h2, c1 = got["h2"], got["c1"]
            ok = (
                h2 is not None and c1 is not None
                and not known_fails(got["bouts"], got["beginnings"], got["cases"], c1["mean"], h2["points"], h2["p"], (array, label))
            )
            mean = "none" if c1 is None else f"{c1['mean']:+.6f}"
            lines.append(
                f"check1 {array} {label} bouts {got['bouts']} beginnings {got['beginnings']} cases {got['cases']} "
                f"mean {mean} {fmt_h2(h2)} {'PASS' if ok else 'FAIL'}"
            )
            failed = failed or not ok
    if failed:
        lines.append("STOP")
        write_output(out_path, lines)
        return 2

    stop = False
    for array in ("earlier", "corrected"):
        base = built[(array, 0.0)]
        moved = built[(array, 4.0)]
        for year in YEARS:
            unmatched = match_turned(base[year][1], moved[year][1])
            total = n_bouts(base[year][1])
            fails = shift_fails(len(unmatched), total)
            stop = stop or fails
            b4 = n_bouts(moved[year][1])
            lines.append(f"check2 {array} {year} matched {total - len(unmatched)} of {total} bouts_at_4 {b4} {'FAIL' if fails else 'PASS'}")
            for name, begin in unmatched:
                lines.append(f"unmatched {array} {year} {name} {begin:.2f}")
        for label, years in PAIRS:
            g0 = built[(array, 0.0, label)]
            pooled = merge(moved[y] for y in years)
            g4 = criterion_1_mean(*pooled)
            same_cases = g4 is not None and g0["cases"] == g4["cases"]
            mean_diff = abs(g0["c1"]["mean"] - g4["mean"]) if g4 is not None else float("inf")
            lines.append(
                f"check2 {array} {label} cases {g0['cases']} vs {0 if g4 is None else g4['cases']} "
                f"mean {g0['c1']['mean']:+.6f} vs {'none' if g4 is None else format(g4['mean'], '+.6f')} "
                f"mean_diff {mean_diff:.3e} cases_same {str(same_cases).lower()}"
            )
            unmatched = match_turned(g0["B"], pooled[1])
            total = n_bouts(g0["B"])
            fails = shift_fails(len(unmatched), total)
            stop = stop or fails
            lines.append(f"check2 {array} {label} matched {total - len(unmatched)} of {total} {'FAIL' if fails else 'PASS'}")
            # The year lines already list every unmatched bout. The pair repeats 2022 and 2024, so it does not list them again.
    if stop:
        lines.append("STOP")
        write_output(out_path, lines)
        return 2

    # The other starts. c = 0 is already built and scored.
    store = {}
    for array in ("earlier", "corrected"):
        for c in STARTS:
            if c == 0.0:
                for label, _years in PAIRS:
                    store[(array, label, c)] = built[(array, 0.0, label)]
                continue
            print(f"build {array} c={c}", file=sys.stderr, flush=True)
            seasons = {year: build(loaded[year][array], c) for year in YEARS}
            built[(array, c)] = seasons
            for label, years in PAIRS:
                print(f"score {array} {label} c={c}", file=sys.stderr, flush=True)
                store[(array, label, c)] = score_frame(*merge(seasons[y] for y in years))

    rows_csv = []
    b0 = {}
    for array in ("earlier", "corrected"):
        for label, _years in PAIRS:
            base_b = store[(array, label, 0.0)]["B"]
            b0[(array, label)] = base_b
            for c in STARTS:
                got = store[(array, label, c)]
                matched, _ = partners(got["B"], base_b)
                lines.append(line_start(array, label, c, got, matched))
                rows_csv.append(csv_row(array, label, c, got, matched))

    # All-season bout tables at every start, for the stable set and the shares.
    all_b = {}
    for array in ("earlier", "corrected"):
        for c in STARTS:
            if c == 0.0 or (array, c) in built:
                all_b[(array, c)] = {}
                for year in YEARS:
                    all_b[(array, c)].update(built[(array, c)][year][1])

    lines.append("summaries")
    summary = {}
    for array in ("earlier", "corrected"):
        for label, _years in PAIRS:
            block = [store[(array, label, c)] for c in STARTS]
            if any(g["c1"] is None or g["h2"] is None for g in block):
                lines.append(f"summary {array} {label} FAIL a start has no mean or no H2")
                lines.append("STOP")
                write_output(out_path, lines)
                return 2
            bouts = [g["bouts"] for g in block]
            cases = [g["cases"] for g in block]
            means = [g["c1"]["mean"] for g in block]
            points = [g["h2"]["points"] for g in block]
            ps = [g["h2"]["p"] for g in block]
            n05 = sum(p <= 0.05 + 1e-12 for p in ps)
            summary[(array, label)] = {"bouts": bouts, "cases": cases, "means": means, "points": points, "p": ps}
            lines.append(f"summary {array} {label} bouts {triplet(bouts)}")
            lines.append(f"summary {array} {label} cases {triplet(cases)}")
            lines.append(f"summary {array} {label} mean {triplet_f(means, 6)}")
            lines.append(f"summary {array} {label} h2_points {triplet_f(points, 4)}")
            lines.append(f"summary {array} {label} h2_p {triplet_f(ps, 4)} p_at_or_under_0.05 {n05} of 16")

    lines.append("stable")
    stable = {}
    for array in ("earlier", "corrected"):
        others = [all_b[(array, c)] for c in STARTS if c != 0.0]
        keys, total = stable_keys(all_b[(array, 0.0)], others)
        stable[array] = keys
        lines.append(f"stable {array} all {len(keys)} of {total} share {len(keys) / total:.4f}")
        by_year = {}
        for name, begin in keys:
            by_year.setdefault(name.split(".")[0], []).append((name, begin))
        base_by_year = {}
        for name, rows in all_b[(array, 0.0)].items():
            base_by_year.setdefault(name.split(".")[0], 0)
            base_by_year[name.split(".")[0]] += len(rows)
        for label, years in (("2022+2024", ("AMAR511", "AMAR370")), ("2023", ("AMAR700",)), ("all", ("AMAR511", "AMAR700", "AMAR370"))):
            k = sum(len(by_year.get(p, [])) for p in years)
            t = sum(base_by_year.get(p, 0) for p in years)
            lines.append(f"stable {array} {label} {k} of {t} share {k / t:.4f}")

    lines.append("restricted")
    restricted = {}
    for array in ("earlier", "corrected"):
        for label, _years in PAIRS:
            means, cases, points, ps, empty = [], [], [], [], 0
            for c in STARTS:
                c1, h2 = restrict_summary(store[(array, label, c)], stable[array])
                if c1 is None or h2 is None:
                    empty += 1
                    lines.append(f"restricted {array} {label} c={c:.2f} none")
                    continue
                means.append(c1["mean"])
                cases.append(c1["cases"])
                points.append(h2["points"])
                ps.append(h2["p"])
                lines.append(
                    f"restricted {array} {label} c={c:.2f} cases {c1['cases']} mean {c1['mean']:+.6f} "
                    f"interval {c1['low']:+.6f} {c1['high']:+.6f} {fmt_h2(h2)}"
                )
            restricted[(array, label)] = {"means": means, "cases": cases, "points": points, "p": ps, "empty": empty}
            lines.append(f"restricted summary {array} {label} empty {empty}")
            if means:
                lines.append(f"restricted summary {array} {label} cases {triplet(cases)}")
                lines.append(f"restricted summary {array} {label} mean {triplet_f(means, 6)}")
                lines.append(f"restricted summary {array} {label} h2_points {triplet_f(points, 4)}")
                lines.append(f"restricted summary {array} {label} h2_p {triplet_f(ps, 4)}")

    lines.append("array")
    # Between the two arrays at c = 0, all seasons, and the 15 grid shares.
    lost = {}
    for array, other in (("earlier", "corrected"), ("corrected", "earlier")):
        unmatched_n = len(partners(all_b[(array, 0.0)], all_b[(other, 0.0)])[1])
        total = n_bouts(all_b[(array, 0.0)])
        lost[(array, "all")] = unmatched_n / total
        lines.append(f"array {array} all lost_to_other {unmatched_n} of {total} share {unmatched_n / total:.4f}")
        for label, years in (("2022+2024", ("2022", "2024")), ("2023", ("2023",))):
            src, dst = {}, {}
            for year in years:
                src.update(built[(array, 0.0)][year][1])
                dst.update(built[(other, 0.0)][year][1])
            u = len(partners(src, dst)[1])
            t = n_bouts(src)
            lost[(array, label)] = u / t
            lines.append(f"array {array} {label} lost_to_other {u} of {t} share {u / t:.4f}")
        shares = []
        for c in STARTS:
            if c == 0.0:
                continue
            u = len(partners(all_b[(array, 0.0)], all_b[(array, c)])[1])
            t = n_bouts(all_b[(array, 0.0)])
            shares.append(u / t)
            lines.append(f"gridloss {array} all c={c:.2f} {u} of {t} share {u / t:.4f}")
        lost[(array, "grid")] = shares
        lines.append(f"gridloss {array} all {triplet_f(shares, 4)}")
        for label, years in (("2022+2024", ("2022", "2024")), ("2023", ("2023",))):
            pair_shares = []
            src = {}
            for year in years:
                src.update(built[(array, 0.0)][year][1])
            for c in STARTS:
                if c == 0.0:
                    continue
                dst = {}
                for year in years:
                    dst.update(built[(array, c)][year][1])
                u = len(partners(src, dst)[1])
                t = n_bouts(src)
                pair_shares.append(u / t)
            lines.append(f"gridloss {array} {label} {triplet_f(pair_shares, 4)}")

    lines.append("groups")
    for array in ("earlier", "corrected"):
        for label, _years in PAIRS:
            for residue in (0, 1, 2, 3):
                members = [c for c in STARTS if int(round(c * 4)) % 4 == residue]
                block = [store[(array, label, c)] for c in members]
                bouts = [g["bouts"] for g in block]
                means = [g["c1"]["mean"] for g in block]
                ps = [g["h2"]["p"] for g in block]
                lines.append(
                    f"group {array} {label} mod1={residue / 4:.2f} bouts {min(bouts)} {max(bouts)} "
                    f"mean {min(means):+.6f} {max(means):+.6f} h2_p {min(ps):.4f} {max(ps):.4f}"
                )

    lines.append("readings")
    against = []
    for array in ("earlier", "corrected"):
        for c in STARTS:
            got = store[(array, "2022+2024", c)]
            c1, c2 = got["c1"], got["c2"]
            if c1["verdict"] != HUNTING or c2["verdict"] != NOT_ANSWERED:
                against.append((array, c, c1, c2))
                lines.append(
                    f"reading1 against {array} c={c:.2f} mean {c1['mean']:+.6f} interval {c1['low']:+.6f} {c1['high']:+.6f} "
                    f"band {c1['band_low']:+.6f} {c1['band_high']:+.6f} verdict {c1['verdict']} "
                    f"answers {c2['score']:+.6f} interval {c2['low']:+.6f} {c2['high']:+.6f} verdict {c2['verdict']}"
                )
    lines.append("reading1 holds" if not against else f"reading1 against {len(against)} starts")

    e_means = summary[("earlier", "2022+2024")]["means"]
    c_means = summary[("corrected", "2022+2024")]["means"]
    e0 = store[("earlier", "2022+2024", 0.0)]["c1"]["mean"]
    c0 = store[("corrected", "2022+2024", 0.0)]["c1"]["mean"]
    e_in_c = inside(e0, c_means)
    c_in_e = inside(c0, e_means)
    e_share = median(lost[("earlier", "grid")])
    c_share = median(lost[("corrected", "grid")])
    share_ok = e_share >= 0.5 * lost[("earlier", "all")] and c_share >= 0.5 * lost[("corrected", "all")]
    lines.append(
        f"reading2 mean earlier_at_0 {e0:+.6f} inside_corrected {str(e_in_c).lower()} "
        f"corrected_at_0 {c0:+.6f} inside_earlier {str(c_in_e).lower()} "
        f"median_share earlier {e_share:.4f} half_between {0.5 * lost[('earlier', 'all')]:.4f} "
        f"corrected {c_share:.4f} half_between {0.5 * lost[('corrected', 'all')]:.4f} "
        f"{reading_size(e_in_c, c_in_e, share_ok)}"
    )
    for name, here, there in (("h2_points", "points", "points"), ("h2_p", "p", "p")):
        ev = summary[("earlier", "2022+2024")][here]
        cv = summary[("corrected", "2022+2024")][here]
        e_at = store[("earlier", "2022+2024", 0.0)]["h2"][ "points" if here == "points" else "p"]
        c_at = store[("corrected", "2022+2024", 0.0)]["h2"]["points" if here == "points" else "p"]
        lines.append(
            f"reading2 {name} earlier_at_0 {e_at:.4f} inside_corrected {str(inside(e_at, cv)).lower()} "
            f"corrected_at_0 {c_at:.4f} inside_earlier {str(inside(c_at, ev)).lower()}"
        )

    spans = []
    for array in ("earlier", "corrected"):
        ps = summary[(array, "2022+2024")]["p"]
        span = max(ps) - min(ps)
        spans.append(reading_spread(span))
        lines.append(f"reading3 {array} 2022+2024 span {span:.4f} median {median(ps):.4f} {reading_spread(span)}")
        ps3 = summary[(array, "2023")]["p"]
        span3 = max(ps3) - min(ps3)
        lines.append(f"reading3 {array} 2023 span {span3:.4f} median {median(ps3):.4f} {reading_spread(span3)} decides nothing")
    if spans[0] == spans[1]:
        lines.append(f"reading3 {spans[0]}")
    else:
        lines.append("reading3 mixed")

    # 2023 verdicts, reported and not used.
    lines.append("beside 2023 decides nothing")
    for array in ("earlier", "corrected"):
        for c in STARTS:
            got = store[(array, "2023", c)]
            c1, c2 = got["c1"], got["c2"]
            lines.append(f"beside {array} c={c:.2f} verdict {c1['verdict']} | {c2['verdict']}")

    write_output(out_path, lines)
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows_csv)
    print(f"wrote {out_path} and {csv_path}", file=sys.stderr, flush=True)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("usage: grid.py DATA output.txt starts.csv")
    sys.exit(main(sys.argv[1], sys.argv[2], sys.argv[3]))
