"""Rebuild the listener cases of T-2038 from the single-click release.

    python3 -I -B experiments/slow-listeners-corrected/test_corrected.py
    python3 -I -B experiments/slow-listeners-corrected/corrected.py check DATA experiments/slow-listeners-corrected/check.txt
    python3 -I -B experiments/slow-listeners-corrected/corrected.py read DATA experiments/slow-listeners-corrected/reading.txt experiments/slow-listeners-corrected/cases.csv
    python3 -I -B experiments/slow-listeners-corrected/corrected.py onset DATA experiments/slow-listeners-corrected/onset.txt
    python3 -I -B experiments/slow-listeners-corrected/corrected.py ties DATA experiments/slow-listeners-corrected/ties.txt

ties was added after the runs: the same counts under both readings of a stored value that
sits exactly on a gate (plan.md, last dated note). check writes its file and exits 0 whether the floors pass or fail. read and onset
exit 2 and write nothing when stage A has not passed. They recompute the clicks.
They do not read check.txt. The plan is experiments/slow-listeners-corrected/plan.md.
"""
import csv
import gzip
import hashlib
import io
import json
import os
import sys
import tempfile
from collections import Counter
from contextlib import redirect_stdout
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments" / "adeon"))
sys.path.insert(0, str(ROOT / "experiments" / "slow-listeners"))
import lander
import slow

YEARS = ("2022", "2023", "2024")
PREFIX = {"2022": "AMAR511", "2023": "AMAR700", "2024": "AMAR370"}
PAIRS = {"2022+2024": ("2022", "2024"), "2023": ("2023",)}
BOUT_TOL_S = 0.5
BOUT_TOL_DEG = 4.0
CROSS_DEG = 6.0
LINE = 15.0
FLOOR_CASES = {"2022+2024": (943, 1047), "2023": (476, 559)}
FLOOR_SCORE = {"2022+2024": (-0.010, 0.015), "2023": (-0.011, 0.020)}
DUST = 1e-12
HUNTING = "THEY GO ON HUNTING, no change of more than 0.04"
NOT_ANSWERED = "NOT ANSWERED, at most half as often again"
H2_TARGET = {"2022+2024": (-0.66, 0.20), "2023": (-0.85, 0.18)}
H2_TOL_POINTS, H2_TOL_P = 0.10, 0.02
PUBLISHED = {
    "2022": {"recordings": 3654, "bouts": 439, "beginnings": 310, "cases": 591},
    "2023": {"recordings": 3030, "bouts": 332, "beginnings": 229, "cases": 559},
    "2024": {"recordings": 2695, "bouts": 298, "beginnings": 202, "cases": 456},
    "2022+2024": {"recordings": 6349, "bouts": 737, "beginnings": 512, "cases": 1047},
}
SHA = {
    "experiments/slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
    "experiments/start-stop/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
    "experiments/whale-minutes/recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "experiments/whale-minutes/moved.csv": "a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308",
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
PARQUET = {
    "2022": ("2022.parquet", "cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc", 2193708),
    "2023": ("2023.parquet", "ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03", 2126855),
    "2024": ("2024.parquet", "24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625", 1639373),
}
LOSS_NONE = "no clicks in the window"
LOSS_BEARING = "none within 6°"
LOSS_SCREEN = "the screen"
LOSS_BEGIN = "beginning not found"
LOSS_LISTENER = "beginning found, listener not within 4°"

STATE = None
# A stored loud of 11.8, alike of 0.40 or low of 0.55 sits on a gate. "admit" reads the stored
# float32 as the float64 just above the decimal, so it passes the strict >. "reject" reads it as
# the decimal itself, so it fails. The runs of the plan are "admit". See the last note of plan.md.
TIES = "admit"
TIE_DIGITS = {"loud": 1, "low": 2, "alike": 2}


def die(msg):
    print(msg, file=sys.stderr)
    raise SystemExit(1)


def require_stage_a(passed):
    if not passed:
        raise SystemExit(2)


def commit_outputs(passed, write):
    require_stage_a(passed)
    write()


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_hashes(data):
    for rel, want in SHA.items():
        got = file_sha256(ROOT / rel)
        if got != want:
            die(f"SHA-256 mismatch for {rel}")
    for year, (name, want, rows) in PARQUET.items():
        path = Path(data) / name
        if file_sha256(path) != want:
            die(f"SHA-256 mismatch for {name}")
        import pyarrow.parquet as pq
        if pq.ParquetFile(path).metadata.num_rows != rows:
            die(f"row count mismatch for {name}")


def map_direction(v, T_from, T_to):
    """Row vector, or rows, of delays @ T_from.T, expressed as delays @ T_to.T."""
    return np.asarray(v, float) @ np.linalg.inv(np.asarray(T_from, float)).T @ np.asarray(T_to, float).T


def angular_distance(a, b):
    return abs(float(slow.turn(a - b)))


def same_bout(dt, bearing_a, bearing_b, dt_max=BOUT_TOL_S, deg_max=BOUT_TOL_DEG):
    return abs(dt) <= dt_max and angular_distance(bearing_a, bearing_b) <= deg_max


def beyond_line(az, caller, line=LINE):
    """More than 15 degrees from the caller. A number or an array of bearings."""
    return np.abs(slow.turn(np.asarray(az, float) - caller)) > line


def crosses(own, other, line=LINE):
    return (own > line) != (other > line)


def greedy(cands):
    """Each item ends with (index_a, index_b). Earlier fields are the sort key."""
    used_a, used_b, taken = set(), set(), []
    for row in sorted(cands):
        ia, ib = row[-2], row[-1]
        if ia in used_a or ib in used_b:
            continue
        used_a.add(ia)
        used_b.add(ib)
        taken.append((ia, ib))
    return taken


def match_bouts(published, rebuilt, stamp):
    """published and rebuilt are (begin, bearing). Full-precision rebuilt begin."""
    cands = []
    for i, (pb, pbr) in enumerate(published):
        for j, (rb, rbr) in enumerate(rebuilt):
            if same_bout(rb - pb, rbr, pbr):
                cands.append((abs(rb - pb), angular_distance(rbr, pbr), stamp, float(pb), float(rb), i, j))
    return greedy(cands)


def match_by_time(begins_a, begins_b, stamp):
    cands = []
    for i, a in enumerate(begins_a):
        for j, b in enumerate(begins_b):
            dt = abs(b - a)
            if dt <= BOUT_TOL_S:
                cands.append((dt, stamp, float(a), float(b), i, j))
    return greedy(cands)


def median_unit(u):
    u = np.asarray(u, float)
    if u.size == 0:
        return None
    med = np.median(u, axis=0)
    nrm = float(np.linalg.norm(med))
    if nrm == 0 or not np.isfinite(nrm):
        return None
    return med / nrm


def _unit(v):
    nrm = float(np.linalg.norm(v))
    if nrm == 0 or not np.isfinite(nrm):
        return None
    return np.asarray(v, float) / nrm


def map_unit(u, M):
    if u is None:
        return None
    return _unit(np.asarray(M, float) @ np.asarray(u, float))


def angle_deg(a, b):
    c = float(np.clip(np.dot(a, b), -1.0, 1.0))
    return float(np.degrees(np.arccos(c)))


def rounded(value, digits):
    return float(f"{value:.{digits}f}")


def beginnings_of(bouts, seconds):
    """Indices of beginnings, using begins rounded the way slow.table writes them."""
    order = sorted(range(len(bouts)), key=lambda i: rounded(bouts[i][0], 2))
    last, out = -1e9, []
    for i in order:
        begin = rounded(bouts[i][0], 2)
        if begin - last > slow.QUIET and slow.WINDOW <= begin <= seconds - slow.WINDOW:
            out.append(i)
        last = begin
    return out


def bout_loss(begin, end, bearing, t, az):
    if len(t) == 0:
        return LOSS_NONE
    window = (t >= begin - 0.3) & (t <= end + 0.3)
    if not np.any(window):
        return LOSS_NONE
    if not np.any(np.abs(slow.turn(az[window] - bearing)) <= 6):
        return LOSS_BEARING
    return LOSS_SCREEN


def floors_pass(found_test, found_dev, mean_test, mean_dev):
    floor_t, _ = FLOOR_CASES["2022+2024"]
    floor_d, _ = FLOOR_CASES["2023"]
    target_t, limit_t = FLOOR_SCORE["2022+2024"]
    target_d, limit_d = FLOOR_SCORE["2023"]
    return (
        found_test >= floor_t
        and found_dev >= floor_d
        and abs(mean_test - target_t) <= limit_t + DUST
        and abs(mean_dev - target_d) <= limit_d + DUST
    )


def pack_clicks(times, seconds):
    edges = np.arange(0, seconds + slow.BIN, slow.BIN)
    counts = np.histogram(np.asarray(times, float), edges)[0]
    text = "".join(np.base_repr(min(int(k), 35), 36) for k in counts)
    return counts.astype(int).tolist(), text


def listener_az(u, up):
    if u is None:
        return None
    az, _height = lander.azel(np.asarray(u, float), np.asarray(up, float))
    return float(az)


def plain_bout(v):
    return (
        float(v[0]), float(v[1]), int(v[2]), float(v[3]),
        float(v[4]), float(v[5]), float(v[6]), float(v[7]),
    )


def as_tuple(u):
    if u is None:
        return None
    return tuple(float(x) for x in np.asarray(u, float))


def empty_clicks():
    return {
        "second": np.zeros(0),
        "loud": np.zeros(0),
        "low": np.zeros(0),
        "alike": np.zeros(0),
        "xyz": np.zeros((0, 3)),
        "echo": np.zeros(0, dtype=bool),
    }


def load_year(path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    table = pq.read_table(path, columns=["recording", "second", "loud", "low", "alike", "x", "y", "up", "echo"])
    rec = table.column("recording").combine_chunks()
    if pa.types.is_dictionary(rec.type):
        rec = rec.dictionary_decode()
    stamps = rec.to_numpy(zero_copy_only=False)
    cols = {
        name: table.column(name).combine_chunks().to_numpy(zero_copy_only=False).astype(np.float64)
        for name in ("second", "loud", "low", "alike", "x", "y", "up")
    }
    echo = table.column("echo").combine_chunks().to_numpy(zero_copy_only=False).astype(bool)
    del table, rec
    if TIES == "reject":
        for name, digits in TIE_DIGITS.items():
            cols[name] = np.round(cols[name], digits)
    elif TIES != "admit":
        die(f"TIES is 'admit' or 'reject', not {TIES!r}")
    order = np.argsort(stamps, kind="mergesort")
    stamps = stamps[order]
    for name in cols:
        cols[name] = cols[name][order]
    echo = echo[order]
    groups = {}
    if len(stamps) == 0:
        return groups
    cuts = np.flatnonzero(stamps[1:] != stamps[:-1]) + 1
    starts = np.r_[0, cuts]
    ends = np.r_[cuts, len(stamps)]
    for a, b in zip(starts, ends):
        take = np.arange(a, b)[np.argsort(cols["second"][a:b], kind="mergesort")]
        groups[str(stamps[a])] = {
            "second": cols["second"][take].copy(),
            "loud": cols["loud"][take].copy(),
            "low": cols["low"][take].copy(),
            "alike": cols["alike"][take].copy(),
            "xyz": np.column_stack((cols["x"][take], cols["y"][take], cols["up"][take])),
            "echo": echo[take].copy(),
        }
    return groups


def _init(state):
    global STATE
    STATE = state


def _run_batch(batch):
    return [extract_one(job) for job in batch]


def extract_one(job):
    try:
        frames = {}
        for name in STATE["which"]:
            spec = STATE["cal"][job["year"]][name]
            frames[name] = one_frame(job, spec["mat"], spec["up"], loss=(name == "earlier"))
        return {
            "name": job["name"],
            "year": job["year"],
            "seconds": job["seconds"],
            "noise": job["noise"],
            "frames": frames,
        }
    except Exception as exc:
        raise RuntimeError(f"{job['name']}: {exc}") from exc


def one_frame(job, mat, up, loss):
    out = {
        "bouts": [], "listeners": [], "callers": [], "caller_medians": [],
        "whales": 0, "admitted": 0, "echo": 0, "empty_caller": 0, "loss": [],
    }
    t, loud, low, xyz, echo = job["second"], job["loud"], job["low"], job["xyz"], job["echo"]
    up = np.asarray(up, float)
    if len(t):
        v = xyz @ np.asarray(mat, float)
        nrm = np.linalg.norm(v, axis=1)
        # The columns are float64 here. Under TIES = "admit" a stored value on a gate passes it;
        # lander.directions, given the float32 column, would fail it. See TIES above.
        keep = (np.abs(nrm - 1) < 0.12) & (loud > 11.8) & (job["alike"] > 0.4)
        out["admitted"] = int(keep.sum())
        out["echo"] = int(echo[keep].sum())
        tt = t[keep]
        az = np.zeros(0)
        uu = np.zeros((0, 3))
        if out["admitted"]:
            uu = v[keep] / nrm[keep, None]
            az = lander.azel(uu, up)[0]
    else:
        tt, az, uu = t, np.zeros(0), np.zeros((0, 3))
    if out["admitted"] < 5:
        if loss:
            out["loss"] = [bout_loss(b, e, br, tt, az) for b, e, br in job["published"]]
        return out
    built = [plain_bout(v) for v in slow.bouts(tt, az, loud[keep], low[keep])]
    out["bouts"] = built
    callers = [v[5] for v in built]
    for centre, times in (slow.listeners(tt, az, callers) if built else []):
        mask = np.abs(slow.turn(az - centre)) < 6
        for caller in callers:
            mask &= beyond_line(az, caller)
        bins, text = pack_clicks(times, job["seconds"])
        pace = " ".join(str(p) for p in slow.pace(np.asarray(times, float), job["seconds"]))
        out["listeners"].append({
            "bearing": float(centre),
            "bins": bins,
            "clicks": text,
            "pace": pace,
            "median": as_tuple(median_unit(uu[mask])),
        })
    out["whales"] = len(slow.listeners(tt, az, []))
    for v in built:
        mask = (tt >= v[0]) & (tt <= v[1]) & (np.abs(slow.turn(az - v[5])) <= 4)
        out["caller_medians"].append(as_tuple(median_unit(uu[mask])))
        chosen = np.sort(tt[np.abs(slow.turn(az - v[5])) < 6])
        if len(chosen) == 0:
            out["empty_caller"] += 1
            continue
        gaps = np.diff(chosen)
        near = (np.r_[9.0, gaps] < 1.6) | (np.r_[gaps, 9.0] < 1.6)
        neigh = np.minimum(np.r_[9.0, gaps], np.r_[gaps, 9.0])
        chosen = chosen[near & (neigh > 0.25)]
        _bins, text = pack_clicks(chosen, job["seconds"])
        pace = " ".join(str(p) for p in slow.pace(np.asarray(chosen, float), job["seconds"]))
        out["callers"].append({"bearing": float(v[5]), "clicks": text, "pace": pace})
    if loss:
        rebuilt = [(v[0], v[5]) for v in built]
        published = [(b, br) for b, _e, br in job["published"]]
        matched = {i for i, _j in match_bouts(published, rebuilt, job["name"])}
        out["loss"] = [
            bout_loss(b, e, br, tt, az)
            for i, (b, e, br) in enumerate(job["published"]) if i not in matched
        ]
    return out


def batches(items, size):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def recording_counts(R, B, L, prefixes):
    names = [n for n in R if n.split(".")[0] in prefixes]
    Rs = {n: R[n] for n in names}
    Bs = {n: B[n] for n in B if n.split(".")[0] in prefixes}
    listeners = {
        n: [row[1] for row in rows if row[0] == "listener"]
        for n, rows in L.items() if n.split(".")[0] in prefixes
    }
    begins = list(slow.beginnings(Rs, Bs, slow.WINDOW))
    cases = sum(len(listeners.get(name, [])) for name, _v in begins)
    return {
        "recordings": len(Rs),
        "bouts": sum(len(v) for v in Bs.values()),
        "beginnings": len(begins),
        "cases": cases,
    }


def assert_published():
    prefixes = [str(ROOT / "experiments" / "slow-listeners" / year) for year in YEARS]
    R, B, L = slow.read(prefixes)
    noise = {name: slow.W[name][1] for name in R}
    for key, years in (("2022", ("2022",)), ("2023", ("2023",)), ("2024", ("2024",)), ("2022+2024", ("2022", "2024"))):
        got = recording_counts(R, B, L, {PREFIX[y] for y in years})
        if got != PUBLISHED[key]:
            die(f"published {key} is {got}, the plan lists {PUBLISHED[key]}")
    catalogue, stamps = {}, {}
    bouts, listeners = {}, {}
    for name, rows in B.items():
        bouts[name] = [(float(v["begin"]), float(v["end"]), float(v["bearing"])) for v in rows]
    for name, rows in L.items():
        listeners[name] = [row[1] for row in rows if row[0] == "listener"]
    for year in YEARS:
        path = ROOT / "experiments" / "whale-minutes" / "recordings" / f"{year}.csv.gz"
        with gzip.open(path, "rt") as handle:
            rows = list(csv.DictReader(handle))
        if len(rows) != PUBLISHED[year]["recordings"]:
            die(f"{year} whale-minutes recordings: {len(rows)}")
        catalogue[year] = []
        stamps[year] = set()
        for row in rows:
            stamp = row["recording"]
            name = f"{PREFIX[year]}.{stamp}"
            if name not in R or int(row["seconds"]) != R[name] or abs(float(row["noise"]) - noise[name]) > 1e-6:
                die(f"{year} recording {stamp} does not match the published table")
            stamps[year].add(stamp)
            catalogue[year].append({
                "year": year, "stamp": stamp, "name": name,
                "seconds": int(row["seconds"]), "noise": float(row["noise"]),
            })
        published_stamps = {n.split(".", 1)[1] for n in R if n.startswith(PREFIX[year] + ".")}
        if published_stamps != stamps[year]:
            die(f"{year} stamp set differs between the two recording tables")
        catalogue[year].sort(key=lambda r: r["name"])
    sys.path.insert(0, str(ROOT / "tools"))
    import onset_bench as ob
    for name in R:
        if ob.week(name) != slow.minute(name) // 10080:
            die(f"week functions disagree on {name}")
    return {
        "catalogue": catalogue,
        "stamps": stamps,
        "bouts": bouts,
        "listeners": listeners,
    }


def calibrations():
    sys.path.insert(0, str(ROOT / "experiments" / "whale-minutes"))
    sys.path.insert(0, str(ROOT / "experiments" / "start-stop"))
    import listen
    for row in listen.MOVED:
        if row["recorder"] in YEARS:
            die("moved.csv names 2022, 2023 or 2024")
    earlier = json.loads((ROOT / "experiments" / "slow-listeners" / "array.json").read_text())
    out = {}
    probe = np.array([0.2, -0.1, 0.4])
    for year in YEARS:
        Te = np.array(earlier[year]["T"], float)
        up_e = np.array(earlier[year]["up"], float)
        cal = listen.array(year, "00000000T000000Z")
        Tc = np.array(cal["T"], float)
        up_c = np.array(cal["up"], float)
        got = map_direction(probe @ Tc.T, Tc, Te)
        if not np.allclose(got, probe @ Te.T, atol=1e-9):
            die(f"{year} map does not recover a made-up direction")
        det = float(np.linalg.det(Te @ np.linalg.inv(Tc)))
        if (det < 0) != (year in ("2023", "2024")):
            die(f"{year} determinant sign is not the one in the plan")
        out[year] = {
            "up_e": up_e,
            "up_c": up_c,
            "M": Te @ np.linalg.inv(Tc),
            "to_earlier": np.linalg.inv(Tc).T @ Te.T,
        }
    return out


def prepare(data):
    check_hashes(data)
    published = assert_published()
    cals = calibrations()
    state = {}
    for year, cal in cals.items():
        state[year] = {
            "earlier": {"mat": cal["to_earlier"], "up": cal["up_e"]},
            "corrected": {"mat": np.eye(3), "up": cal["up_c"]},
        }
    return {"published": published, "cal": cals, "state": state}


def compute(blob, which, data):
    _init({"which": which, "cal": blob["state"]})
    out = []
    for year in YEARS:
        print(f"{year} loading", file=sys.stderr, flush=True)
        groups = load_year(Path(data) / PARQUET[year][0])
        unknown = sorted(set(groups) - blob["published"]["stamps"][year])
        if unknown:
            die(f"{year}: {len(unknown)} release stamps are not in the recording table")
        absent = len(blob["published"]["stamps"][year] - set(groups))
        print(f"{year} release omits {absent} recordings", file=sys.stderr, flush=True)
        jobs = []
        for rec in blob["published"]["catalogue"][year]:
            clicks = groups.get(rec["stamp"], empty_clicks())
            jobs.append({**rec, **clicks, "published": blob["published"]["bouts"].get(rec["name"], [])})
        del groups
        done = 0
        for part in batches(jobs, 20):
            out.extend(_run_batch(part))
            done += len(part)
            print(f"{year} {done}/{len(jobs)}", file=sys.stderr, flush=True)
        del jobs
    got = Counter(r["year"] for r in out)
    for year, rows in blob["published"]["catalogue"].items():
        if got[year] != len(rows):
            die(f"{year}: computed {got[year]} recordings, table has {len(rows)}")
    out.sort(key=lambda r: r["name"])
    return out


def write_tables(folder, year, results, which):
    rows = [r for r in results if r["year"] == year]
    prefix = str(Path(folder) / year)
    with open(prefix + "-recordings.csv", "w") as recs, open(prefix + "-bouts.csv", "w") as bouts, open(prefix + "-listeners.csv", "w") as heard:
        recs.write("recording,seconds,whales,noise\n")
        bouts.write("recording,begin,end,clicks,gap,scatter,bearing,snr,low\n")
        heard.write("recording,who,bearing,clicks_in_5s,pace_in_10s_ms\n")
        for row in rows:
            frame = row["frames"][which]
            recs.write(f"{row['name']},{row['seconds']},{frame['whales']},{row['noise']:.1f}\n")
            for v in frame["bouts"]:
                bouts.write(f"{row['name']},{v[0]:.2f},{v[1]:.2f},{v[2]},{v[3]:.2f},{v[4]:.3f},{v[5]:.1f},{v[6]:.1f},{v[7]:.2f}\n")
            for lis in frame["listeners"]:
                heard.write(f"{row['name']},listener,{lis['bearing']:.1f},{lis['clicks']},{lis['pace']}\n")
            for caller in frame["callers"]:
                heard.write(f"{row['name']},caller,{caller['bearing']:.1f},{caller['clicks']},{caller['pace']}\n")
    return prefix


def verdicts_of(R, B, L):
    x = slow.exposures(R, B, L)
    if len(x) == 0 or len(B) == 0:
        return None, float("nan")
    s, c, _w = slow.interval(x[:, 0], x[:, 2] - x[:, 1])
    rng = np.random.default_rng(1)
    null = np.array([
        np.subtract(*slow.exposures(R, B, L, chance=rng)[:, [2, 1]].mean(0))
        for _ in range(200)
    ])
    inside = c[0] > -slow.MARGIN and c[1] < slow.MARGIN
    react = (c[0] > 0 or c[1] < 0) and not (np.percentile(null, 2.5) <= s <= np.percentile(null, 97.5))
    first = HUNTING if inside else "A REACTION" if react else "open"
    a = slow.answers(R, B)
    def score_at(k):
        return a[k, 1].sum() / len(a[k]) - a[k, 2].sum() / a[k, 3].sum()
    u = np.unique(a[:, 0])
    idx = [np.flatnonzero(a[:, 0] == v) for v in u]
    rng = np.random.default_rng(0)
    bs = np.percentile([
        score_at(np.concatenate([idx[i] for i in rng.integers(0, len(u), len(u))]))
        for _ in range(4000)
    ], [2.5, 97.5])
    near = a[:, 2].sum() / a[:, 3].sum()
    second = "ANSWERED" if bs[0] > 0 else NOT_ANSWERED if bs[1] < near / 2 else "open"
    return (first, second), float(s)


def parse_verdicts(text):
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("->"):
            out.append(stripped.split("->", 1)[1].strip())
    return tuple(out)


def run_score(results, which, years):
    with tempfile.TemporaryDirectory() as folder:
        prefixes = [write_tables(folder, year, results, which) for year in years]
        buf = io.StringIO()
        try:
            with redirect_stdout(buf):
                slow.score(prefixes)
        except Exception as error:
            # A scorer that stops is a failed run, not a failed check, and a traceback holds local paths.
            die(f"slow.score stopped on {'+'.join(years)}, {which}: {type(error).__name__}: {error}")
        text = buf.getvalue()
        R, B, L = slow.read(prefixes)
        verdicts, mean = verdicts_of(R, B, L)
        parsed = parse_verdicts(text)
        if verdicts is not None and parsed != verdicts:
            die(f"verdict text {parsed} disagrees with the recomputation {verdicts}")
        cases = cases_of(results, which, years)
        if verdicts is not None and len(cases) != len(slow.exposures(R, B, L)):
            die(f"case list {len(cases)} disagrees with exposures")
        return mean, text, verdicts


def cases_of(results, which, years):
    out = []
    for row in results:
        if row["year"] not in years:
            continue
        frame = row["frames"][which]
        for bi in beginnings_of(frame["bouts"], row["seconds"]):
            bout = frame["bouts"][bi]
            for li, lis in enumerate(frame["listeners"]):
                out.append({
                    "name": row["name"],
                    "year": row["year"],
                    "begin": rounded(bout[0], 2),
                    "bout_index": bi,
                    "listener_index": li,
                    "bearing": lis["bearing"],
                    "bins": lis["bins"],
                    "median": lis["median"],
                })
    return out


def change_of(begin, bins):
    i = int(round(rounded(begin, 2) / slow.BIN))
    k = slow.WINDOW // slow.BIN
    on = (np.asarray(bins) >= 2).astype(float)
    return float(on[i:i + k].mean() - on[i - k:i].mean())


def part_score(cases):
    if not cases:
        return None
    weeks = np.array([slow.minute(c["name"]) // 10080 for c in cases])
    delta = np.array([change_of(c["begin"], c["bins"]) for c in cases])
    s, ci, w = slow.interval(weeks, delta)
    return float(s), (float(ci[0]), float(ci[1])), int(w), len(cases)


def found_counts(results, blob):
    by_name = {r["name"]: r for r in results}
    found_bouts, found_cases = Counter(), Counter()
    pub_bouts, pub_cases = Counter(), Counter()
    bout_loss_n, case_loss_n = Counter(), Counter()
    for year in YEARS:
        for rec in blob["published"]["catalogue"][year]:
            frame = by_name[rec["name"]]["frames"]["earlier"]
            pubs = blob["published"]["bouts"].get(rec["name"], [])
            pub_bouts[year] += len(pubs)
            pairs = match_bouts([(b, br) for b, _e, br in pubs], [(v[0], v[5]) for v in frame["bouts"]], rec["name"])
            if len(frame["loss"]) != len(pubs) - len(pairs):
                die(f"loss count disagrees for {rec['name']}")
            found_bouts[year] += len(pairs)
            bout_loss_n.update(frame["loss"])
            matched = {i for i, _j in pairs}
            objects = [{"begin": b, "end": e, "bearing": br} for b, e, br in pubs]
            id_to_i = {id(v): i for i, v in enumerate(objects)}
            begins = [
                id_to_i[id(v)]
                for _name, v in slow.beginnings({rec["name"]: rec["seconds"]}, {rec["name"]: objects}, slow.WINDOW)
            ]
            bearings = blob["published"]["listeners"].get(rec["name"], [])
            rebuilt = [lis["bearing"] for lis in frame["listeners"]]
            for i in begins:
                for bearing in bearings:
                    pub_cases[year] += 1
                    if i not in matched:
                        case_loss_n[LOSS_BEGIN] += 1
                    elif any(angular_distance(bearing, other) <= BOUT_TOL_DEG for other in rebuilt):
                        found_cases[year] += 1
                    else:
                        case_loss_n[LOSS_LISTENER] += 1
    for year in YEARS:
        if pub_cases[year] != PUBLISHED[year]["cases"] or pub_bouts[year] != PUBLISHED[year]["bouts"]:
            die(f"{year} published recount is {pub_cases[year]} cases and {pub_bouts[year]} bouts")
    return found_bouts, found_cases, bout_loss_n, case_loss_n


def nearest(bearing, callers):
    if not callers:
        return None
    return min(angular_distance(bearing, caller) for caller in callers)


def mapped_az(listener, M, up):
    return listener_az(map_unit(listener["median"], M), up)


def split_cases(results, blob):
    by_name = {}
    for which, years in (("earlier", YEARS), ("corrected", YEARS)):
        for case in cases_of(results, which, years):
            by_name.setdefault(case["name"], {}).setdefault(which, []).append(case)
    common, only_a, only_b = [], [], []
    for row in results:
        groups = by_name.get(row["name"], {})
        A, B = groups.get("earlier", []), groups.get("corrected", [])
        cal = blob["cal"][row["year"]]
        az_a = [listener_az(c["median"], cal["up_e"]) for c in A]
        az_b = [listener_az(map_unit(c["median"], cal["M"]), cal["up_e"]) for c in B]
        cands = []
        for i, a in enumerate(A):
            if az_a[i] is None:
                continue
            for j, b in enumerate(B):
                if az_b[j] is None:
                    continue
                dt = abs(a["begin"] - b["begin"])
                db = angular_distance(az_a[i], az_b[j])
                if dt <= BOUT_TOL_S and db <= CROSS_DEG:
                    cands.append((dt, db, row["name"], a["begin"], b["begin"], i, j))
        pairs = greedy(cands)
        used_a = {i for i, _j in pairs}
        used_b = {j for _i, j in pairs}
        for i, j in pairs:
            common.append((A[i], B[j]))
        only_a.extend(a for i, a in enumerate(A) if i not in used_a)
        only_b.extend(b for j, b in enumerate(B) if j not in used_b)
    return common, only_a, only_b


def caller_report(results, blob):
    over = missing = matched = only_a = only_b = 0
    angles = []
    by_name = {r["name"]: r for r in results}
    for row in results:
        cal = blob["cal"][row["year"]]
        A = row["frames"]["earlier"]
        B = by_name[row["name"]]["frames"]["corrected"]
        pairs = match_by_time([v[0] for v in A["bouts"]], [v[0] for v in B["bouts"]], row["name"])
        matched += len(pairs)
        only_a += len(A["bouts"]) - len(pairs)
        only_b += len(B["bouts"]) - len(pairs)
        for i, j in pairs:
            ua, ub = A["caller_medians"][i], B["caller_medians"][j]
            ue = map_unit(ub, cal["M"])
            if ua is None or ue is None:
                missing += 1
                continue
            ang = angle_deg(ua, ue)
            angles.append(ang)
            over += ang > LINE
    median = None if not angles else float(np.median(angles))
    return {
        "over": over, "missing": missing, "matched": matched,
        "only_earlier": only_a, "only_corrected": only_b, "median": median,
        "with_direction": len(angles),
    }


def listener_report(results, blob):
    cross_a = cross_b = 0
    considered_a = considered_b = 0
    no_a = no_dir_a = n_a = 0
    no_b = no_dir_b = n_b = 0
    by_name = {r["name"]: r for r in results}
    eye = np.eye(3)
    for row in results:
        cal = blob["cal"][row["year"]]
        A = by_name[row["name"]]["frames"]["earlier"]
        B = by_name[row["name"]]["frames"]["corrected"]
        for source, other, matrix, count in (
            (A, B, np.linalg.inv(cal["M"]), "a"),
            (B, A, cal["M"], "b"),
        ):
            callers = [v[5] for v in other["bouts"]]
            up = cal["up_c"] if count == "a" else cal["up_e"]
            for lis in source["listeners"]:
                own = nearest(lis["bearing"], [v[5] for v in source["bouts"]])
                az = listener_az(map_unit(lis["median"], matrix), up)
                other_sep = None if az is None else nearest(az, callers)
                if own is None or other_sep is None:
                    continue
                if count == "a":
                    considered_a += 1
                    cross_a += crosses(own, other_sep)
                else:
                    considered_b += 1
                    cross_b += crosses(own, other_sep)
        az_b = [mapped_az(lis, cal["M"], cal["up_e"]) for lis in B["listeners"]]
        az_a = [mapped_az(lis, eye, cal["up_e"]) for lis in A["listeners"]]
        n_a += len(A["listeners"])
        n_b += len(B["listeners"])
        for lis, az in zip(A["listeners"], az_a):
            if az is None:
                no_dir_a += 1
                no_a += 1
            elif not any(other is not None and angular_distance(az, other) <= CROSS_DEG for other in az_b):
                no_a += 1
        for lis, az in zip(B["listeners"], az_b):
            if az is None:
                no_dir_b += 1
                no_b += 1
            elif not any(other is not None and angular_distance(az, other) <= CROSS_DEG for other in az_a):
                no_b += 1
    return {
        "cross_earlier": cross_a, "cross_corrected": cross_b,
        "considered_earlier": considered_a, "considered_corrected": considered_b,
        "no_counterpart_earlier": no_a, "no_direction_earlier": no_dir_a, "listeners_earlier": n_a,
        "no_counterpart_corrected": no_b, "no_direction_corrected": no_dir_b, "listeners_corrected": n_b,
    }


def case_rows(common, only_a, only_b):
    rows = [(a["name"], a["begin"], a["bearing"], b["bearing"], "common") for a, b in common]
    rows += [(a["name"], a["begin"], a["bearing"], None, "earlier") for a in only_a]
    rows += [(b["name"], b["begin"], None, b["bearing"], "corrected") for b in only_b]
    order = {"common": 0, "earlier": 1, "corrected": 2}
    rows.sort(key=lambda r: (r[0], r[1], order[r[4]], -999 if r[2] is None else r[2], -999 if r[3] is None else r[3]))
    return rows


def write_cases(path, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["recording", "begin", "bearing_earlier", "bearing_corrected", "set"])
    for name, begin, earlier, corrected, which in rows:
        writer.writerow([
            name, f"{begin:.4f}",
            "" if earlier is None else f"{earlier:.1f}",
            "" if corrected is None else f"{corrected:.1f}",
            which,
        ])
    emit(path, buf.getvalue())


def emit(path, text):
    path = Path(path)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        tmp.write_text(text)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def fmt(value, digits):
    if value is None or not np.isfinite(value):
        return "none"
    return f"{value:.{digits}f}"


def score_block(results, which, label):
    lines = [f"score {label}, {which} directions"]
    out = {}
    for name, years in PAIRS.items():
        mean, text, verdicts = run_score(results, which, years)
        out[name] = {"mean": mean, "text": text, "verdicts": verdicts}
        lines.append(f"{name}")
        lines.append(text.rstrip())
        lines.append("")
    return out, lines


def year_facts(results, which):
    lines = []
    for year in YEARS:
        rows = [r for r in results if r["year"] == year]
        frame = [r["frames"][which] for r in rows]
        lines.append(
            f"{year} recordings {len(rows)}, "
            f"admitted clicks {sum(f['admitted'] for f in frame)}, "
            f"admitted with echo true {sum(f['echo'] for f in frame)}, "
            f"bouts {sum(len(f['bouts']) for f in frame)}, "
            f"listeners {sum(len(f['listeners']) for f in frame)}, "
            f"caller rows left out {sum(f['empty_caller'] for f in frame)}"
        )
    return lines


def stage_a_summary(results, blob):
    found_bouts, found_cases, bout_losses, case_losses = found_counts(results, blob)
    scored, score_lines = score_block(results, "earlier", "stage A")
    found_test = found_cases["2022"] + found_cases["2024"]
    found_dev = found_cases["2023"]
    passed = floors_pass(found_test, found_dev, scored["2022+2024"]["mean"], scored["2023"]["mean"])
    lines = [
        "Stage A. Directions of the release turned back to the array T-2038 used.",
        "Exploratory reproduction. Not a new test. The floors decide the check. The loss counts do not.",
        "",
        *year_facts(results, "earlier"),
        "",
        *score_lines,
        "Floors",
    ]
    for name, found in (("2022+2024", found_test), ("2023", found_dev)):
        floor, total = FLOOR_CASES[name]
        lines.append(f"cases {name}: {found} of {total}, floor {floor}: {'PASS' if found >= floor else 'FAIL'}")
    for name in ("2022+2024", "2023"):
        mean = scored[name]["mean"]
        target, limit = FLOOR_SCORE[name]
        dist = abs(mean - target) if np.isfinite(mean) else float("nan")
        flag = "PASS" if np.isfinite(dist) and dist <= limit + DUST else "FAIL"
        lines.append(f"score {name}: {fmt(mean, 12)}, distance {fmt(dist, 12)} from {target:.3f}, limit {limit:.3f}: {flag}")
    lines.append(f"bouts found: {sum(found_bouts.values())} of 1069 (not a floor)")
    for year in YEARS:
        lines.append(f"bouts found {year}: {found_bouts[year]} of {PUBLISHED[year]['bouts']} (not a floor)")
    lines.append(f"stage A: {'PASS' if passed else 'FAIL'}")
    lines += [
        "",
        "Loss counts, counted with the check, do not decide it",
        f"published bouts not found: {sum(bout_losses.values())}",
        f"no clicks in the window: {bout_losses[LOSS_NONE]}",
        f"none within 6°: {bout_losses[LOSS_BEARING]}",
        f"the screen: {bout_losses[LOSS_SCREEN]}",
        f"published cases not found: {sum(case_losses.values())}",
        f"beginning not found: {case_losses[LOSS_BEGIN]}",
        f"beginning found, listener not within 4°: {case_losses[LOSS_LISTENER]}",
    ]
    return passed, "\n".join(lines) + "\n", scored


def describe_part(label, cases):
    got = part_score(cases)
    if got is None:
        return f"{label}: 0 cases"
    s, ci, w, n = got
    return f"{label}: {n} cases, mean {s:.6f}, 95% [{ci[0]:+.6f}, {ci[1]:+.6f}], {w} weeks"


def trust_text(verdicts, median):
    keep1 = verdicts[0] == HUNTING
    keep2 = verdicts[1] == NOT_ANSWERED
    if keep1 != keep2:
        return "neither", "On 2022 with 2024 the two criteria do not give one verdict on the corrected directions."
    if median is not None and median > LINE:
        return "neither", "The median caller angle is over 15 degrees."
    if keep1 and keep2:
        reason = "Stage A passed. On 2022 with 2024 both criteria keep the published verdict. The median caller angle is not over 15 degrees."
    else:
        reason = "Stage A passed. On 2022 with 2024 both criteria change their verdict. The median caller angle is not over 15 degrees. The corrected extraction is still the one to trust."
    return "corrected", reason


def stage_b_text(results, blob, stage_a):
    scored, score_lines = score_block(results, "corrected", "stage B")
    common, only_a, only_b = split_cases(results, blob)
    callers = caller_report(results, blob)
    listeners = listener_report(results, blob)
    verdicts = scored["2022+2024"]["verdicts"]
    if verdicts is None:
        trust, reason = "neither", "The corrected score did not return a verdict."
        stands = False
    else:
        trust, reason = trust_text(verdicts, callers["median"])
        stands = verdicts == (HUNTING, NOT_ANSWERED)
    lines = [
        "Stage B. The same clicks with the corrected directions. Exploratory. Not a new test. 2023 decides nothing.",
        "",
        "Stage A score, same clicks, directions turned back",
    ]
    for name in PAIRS:
        lines.append(name)
        lines.append(stage_a[name]["text"].rstrip())
        lines.append("")
    lines += [
        *year_facts(results, "corrected"),
        "",
        *score_lines,
        "Verdicts",
    ]
    for name in ("2022+2024", "2023"):
        got = stage_a[name]["verdicts"]
        lines.append(f"{name} stage A: {got[0] if got else 'none'} | {got[1] if got else 'none'}")
    lines.append("Published verdicts: THEY GO ON HUNTING, no change of more than 0.04 | NOT ANSWERED, at most half as often again")
    lines.append(f"The reading stands: {'yes' if stands else 'no'}")
    if verdicts:
        lines.append(f"2022 with 2024 stage B: {verdicts[0]} | {verdicts[1]}")
    dev = scored["2023"]["verdicts"]
    lines.append(f"2023 stage B: {dev[0] if dev else 'none'} | {dev[1] if dev else 'none'}. 2023 decides nothing.")
    lines += [
        "",
        "Cases",
        describe_part("common, earlier bins", [a for a, _b in common]),
        describe_part("common, corrected bins", [b for _a, b in common]),
        describe_part("earlier only", only_a),
        describe_part("corrected only", only_b),
        "",
        "Caller direction, matched on recording and begin within 0.5 s",
        f"matched bouts: {callers['matched']}",
        f"with a direction: {callers['with_direction']}",
        f"angle over 15 degrees: {callers['over']}",
        f"median angle: {fmt(callers['median'], 3)}",
        f"without a direction: {callers['missing']}",
        f"bouts only under the earlier array: {callers['only_earlier']}",
        f"bouts only under the corrected array: {callers['only_corrected']}",
        "",
        "Listeners crossing 15 degrees",
        f"earlier listeners that cross when mapped onto the corrected callers: {listeners['cross_earlier']} of {listeners['considered_earlier']} with both separations",
        f"corrected listeners that cross when mapped onto the earlier callers: {listeners['cross_corrected']} of {listeners['considered_corrected']} with both separations",
        f"earlier listeners with no counterpart within 6 degrees: {listeners['no_counterpart_earlier']} of {listeners['listeners_earlier']}, of which no direction {listeners['no_direction_earlier']}",
        f"corrected listeners with no counterpart within 6 degrees: {listeners['no_counterpart_corrected']} of {listeners['listeners_corrected']}, of which no direction {listeners['no_direction_corrected']}",
        "",
        f"Trust: {trust}",
        reason,
        "A later page should trust the corrected directions." if trust == "corrected" else "A later page should trust neither extraction.",
    ]
    return "\n".join(lines) + "\n", case_rows(common, only_a, only_b)


def h2_modules():
    for folder in ("onset-lean", "onset-flip", "onset-level", "onset-planted-state", "onset-shared-state"):
        sys.path.insert(0, str(ROOT / "experiments" / folder))
    sys.path.insert(0, str(ROOT / "tools"))
    import lean
    import onset_bench as ob
    import flip
    return lean, ob, flip


def h2_of(results, which, years):
    lean, ob, flip = h2_modules()
    rows, beginnings = [], 0
    for row in results:
        if row["year"] not in years:
            continue
        frame = row["frames"][which]
        if not frame["listeners"]:
            continue
        begins = [rounded(frame["bouts"][i][0], 2) for i in beginnings_of(frame["bouts"], row["seconds"])]
        if not begins:
            continue
        steps = [lis["bins"] for lis in frame["listeners"]]
        width = len(steps[0])
        if any(len(s) != width for s in steps):
            die(f"{row['name']} listeners do not share a bin length")
        table = ob.Table(steps, row["seconds"])
        line = lean.Line(table)
        week = ob.week(row["name"])
        for begin in begins:
            rows.append((week, line.residuals(round(begin / ob.BIN))[1], table.cases))
            beginnings += 1
    if not rows or sum(r[2] for r in rows) == 0:
        return None
    num, cases = ob.by_weeks(None, rows)
    return {
        "points": 100.0 * sum(num) / sum(cases) / ob.MINUTE,
        "p": flip.p_flipped(num),
        "cases": int(sum(cases)),
        "beginnings": beginnings,
        "weeks": len(num),
    }


def h2_line(label, got):
    if got is None:
        return f"{label}: none"
    return (
        f"{label}: {got['points']:+.4f} points, p = {got['p']:.4f}, "
        f"{got['cases']} cases at {got['beginnings']} beginnings in {got['weeks']} weeks"
    )


def stage_c_text(results):
    lines = [
        "Stage C. H2 of T-5134 with the p of T-5183, 19,999 sign sets, seed of that plan.",
        "Exploratory. One reading among the four numbers of T-5538. Not a new test. 2023 decides nothing.",
        "",
        "Second check, on the stage-A cases. Targets are the page figures -0.66 points, p = 0.20, and -0.85 points, p = 0.18.",
    ]
    cache = {}
    ok = True
    for which, title in (("earlier", "stage A"), ("corrected", "stage B")):
        if which == "corrected":
            lines += ["", "The same reading on the stage-B cases."]
        for name, years in PAIRS.items():
            got = h2_of(results, which, years)
            cache[which, name] = got
            lines.append(h2_line(f"{name} {title}", got))
            if which == "earlier":
                target_points, target_p = H2_TARGET[name]
                fit = (
                    got is not None
                    and abs(got["points"] - target_points) <= H2_TOL_POINTS
                    and abs(got["p"] - target_p) <= H2_TOL_P
                )
                ok = ok and fit
                dist_p = None if got is None else got["points"] - target_points
                dist_s = None if got is None else got["p"] - target_p
                lines.append(
                    f"{name} stage A second check: {'PASS' if fit else 'FAIL'}, "
                    f"points minus target {fmt(dist_p, 4)}, p minus target {fmt(dist_s, 4)}, "
                    f"limits {H2_TOL_POINTS:.2f} points and {H2_TOL_P:.2f}"
                )
    if not ok:
        lines += [
            "",
            "The pipeline did not reproduce H2. A move on the stage-B cases is not attributed to the directions.",
        ]
    lines += ["", "2023, stage B minus stage A. T-5538 reported -1.39 points, p = 0.0496, on a set that had not passed its case floor."]
    a, b = cache[("earlier", "2023")], cache[("corrected", "2023")]
    if a and b:
        lines.append(f"2023 difference: {b['points'] - a['points']:+.4f} points, p {b['p'] - a['p']:+.4f}")
    else:
        lines.append("2023 difference: none")
    test_a, test_b = cache[("earlier", "2022+2024")], cache[("corrected", "2022+2024")]
    if test_a and test_b:
        lines.append(
            f"2022 with 2024 difference: {test_b['points'] - test_a['points']:+.4f} points, p {test_b['p'] - test_a['p']:+.4f}"
        )
    return "\n".join(lines) + "\n"


def ties_text(data):
    """Both readings of a value stored on a gate, side by side. Added after the runs of the plan."""
    global TIES
    lines = [
        "The same counts under both readings of a value stored exactly on a gate.",
        "loud is stored to 0.1 and gated at > 11.8; alike and low to 0.01 and gated at > 0.4 and > 0.55.",
        "admit: the stored value passes (the runs of the plan). reject: it fails. Neither is the gate",
        "T-2038 applied to the unrounded values. Counted after the outcomes were seen. Exploratory.",
    ]
    kept = TIES
    try:
        for rule in ("admit", "reject"):
            TIES = rule
            blob = prepare(data)
            results = compute(blob, ("earlier", "corrected"), data)
            found_bouts, found_cases, _b, _c = found_counts(results, blob)
            lines += ["", f"ties: {rule}"]
            lines.append(
                f"published cases found: {found_cases['2022'] + found_cases['2024']} of 1047 (floor 943), "
                f"{found_cases['2023']} of 559 (floor 476); published bouts found: {sum(found_bouts.values())} of 1069"
            )
            for which in ("earlier", "corrected"):
                for name, years in PAIRS.items():
                    mean, text, verdicts = run_score(results, which, years)
                    cases = cases_of(results, which, years)
                    begins = len({(c["name"], c["bout_index"]) for c in cases})
                    keep = [t.strip() for t in text.splitlines() if t.strip().startswith(("1.", "random moments", "2.", "->"))]
                    lines.append(f"{which} {name}: {len(cases)} cases at {begins} beginnings with a listener, mean {mean:+.6f}")
                    lines += [f"    {t}" for t in keep]
                    lines.append(f"    {h2_line('H2', h2_of(results, which, years))}")
                    if which == "earlier":
                        target, limit = FLOOR_SCORE[name]
                        lines.append(f"    floor of the mean: distance {abs(mean - target):.6f} from {target:.3f}, limit {limit:.3f}: {'PASS' if abs(mean - target) <= limit + DUST else 'FAIL'}")
    finally:
        TIES = kept
    return "\n".join(lines) + "\n"


def main(argv):
    if len(argv) >= 2 and argv[1] == "ties":
        if len(argv) != 4:
            die("usage: corrected.py ties DATA ties.txt")
        emit(argv[3], ties_text(argv[2]))
        return 0
    if len(argv) < 2 or argv[1] not in ("check", "read", "onset"):
        print(__doc__.strip())
        return 1
    cmd = argv[1]
    if cmd == "check" and len(argv) != 4:
        die("usage: corrected.py check DATA check.txt")
    if cmd == "read" and len(argv) != 5:
        die("usage: corrected.py read DATA reading.txt cases.csv")
    if cmd == "onset" and len(argv) != 4:
        die("usage: corrected.py onset DATA onset.txt")
    data = argv[2]
    blob = prepare(data)
    earlier = compute(blob, ("earlier",), data)
    passed, check_text, stage_a = stage_a_summary(earlier, blob)
    if cmd == "check":
        emit(argv[3], check_text)
        return 0
    require_stage_a(passed)
    corrected = compute(blob, ("corrected",), data)
    by_name = {r["name"]: r for r in corrected}
    for row in earlier:
        row["frames"]["corrected"] = by_name[row["name"]]["frames"]["corrected"]
    if cmd == "read":
        text, rows = stage_b_text(earlier, blob, stage_a)

        def write():
            emit(argv[3], text)
            write_cases(argv[4], rows)

        commit_outputs(passed, write)
        return 0
    text = stage_c_text(earlier)
    commit_outputs(passed, lambda: emit(argv[3], text))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
