"""Derive anonymous sectors and matched windows. No release track ID enters this code."""

from collections import Counter, defaultdict
import datetime as dt
import math
import numpy as np
import duckdb
from scipy.spatial import cKDTree
from inputs import DEPLOY, BUZZ, table


def timeof(stamp):
    return (
        dt.datetime.strptime(stamp, "%Y%m%dT%H%M%SZ") - dt.datetime(2018, 1, 1)
    ).total_seconds()


def day(t):
    return (dt.datetime(2018, 1, 1) + dt.timedelta(seconds=t)).strftime("%Y%m%d")


CFG = {
    "threads": "4",
    "memory_limit": "640MiB",
    "autoload_known_extensions": "false",
    "autoinstall_known_extensions": "false",
    "allow_unsigned_extensions": "false",
}
C4, C5, C8 = np.cos(np.deg2rad([4, 5, 8]))


def norm(v):
    return v / max(1e-10, math.sqrt(float(v @ v)))


def degdot(a, b):
    return math.degrees(math.acos(max(-1.0, min(1.0, float(a @ b)))))


def direction(v):
    return norm(np.median(v, axis=0))


def circular(x, y):
    return abs((x - y + 180) % 360 - 180)


def inventory(data):
    DIR = data / "raw/experiments/whale-minutes"
    known = {}
    for r in DEPLOY:
        known[r] = {
            z["recording"]: int(float(z["seconds"]))
            for z in table(DIR / "recordings" / (r + ".csv.gz"))
        }
    held = defaultdict(list)
    for row in table(data / "protected.csv"):
        r, s = row["recorder"], row["recording"]
        t = timeof(s)
        length = known.get(r, {}).get(s, 1200)
        # Both nominal and corrected times are covered at the paired station.
        held[r[:3]].append(
            (
                t - 3 - (51 if r.startswith("BLE") else 0),
                t + length + 3 + (51 if r.startswith("BLE") else 0),
            )
        )
    indices = {}
    stats = {}
    for index, r in enumerate(DEPLOY):
        stats[r] = Counter()
        subset = {}
        for s, L in sorted(known[r].items()):
            t = timeof(s)
            reason = (
                "date"
                if (s[:8] >= "20191024" if index < 3 else s[:8] < "20191118")
                else "midnight"
                if day(t + L) != s[:8]
                else "protected"
                if any(min(t + L, b) > max(t, a) for a, b in held[r[:3]])
                else "eligible"
            )
            stats[r][reason] += 1
            if reason == "eligible":
                subset[s] = L
        indices[r] = subset
    return indices, stats


def active(data, con, r, files):
    p = data / "raw/clicks" / (r + ".parquet")
    con.execute(
        "CREATE OR REPLACE TEMP TABLE allowed AS SELECT unnest(?) AS code", [list(files)]
    )
    q = con.execute(
        """select recording,second,loud,x,y,up,bearing,height
      from read_parquet(?) semi join allowed on recording=code
      where loud>11.8 and alike>.4 and khz<5 and height between -10 and 35
      order by recording,second""",
        [str(p)],
    ).fetchnumpy()
    stamp = q["recording"]
    allcols = np.column_stack(
        [q[u] for u in ["second", "loud", "x", "y", "up", "bearing", "height"]]
    ).astype(float)
    lengths = np.linalg.norm(allcols[:, 2:5], axis=1)
    allcols[:, 2:5] /= np.maximum(lengths, 1e-9)[:, None]
    if not np.isfinite(allcols).all():
        raise ValueError("nonfinite")
    ok = np.abs(lengths - 1) < 0.12
    bounds = np.r_[0, 1 + np.flatnonzero(stamp[1:] != stamp[:-1]), len(stamp)]
    for i, j in zip(bounds, bounds[1:]):
        if j == i:
            continue
        z = allcols[i:j][ok[i:j]]
        if len(z) < 35:
            continue
        if not np.all(np.diff(z[:, 0]) > 0):
            raise ValueError("clock ties")
        yield stamp[i], z


def rapid(ts):
    if len(ts) < 4:
        return 0
    gaps = np.diff(ts)
    ok = (gaps >= 0.008) & (gaps <= 0.15)
    return int(np.any(ok[:-2] & ok[1:-1] & ok[2:]))


def groups(past, cut):
    v = past[:, 2:5]
    use = np.arange(len(v))
    directions = []
    while len(use) >= 15:
        u = v[use]
        if len(u) > 300:
            counts = cKDTree(u).query_ball_point(u, math.sqrt(2 * (1 - C4)), return_length=True)
        else:
            counts = (u @ u.T >= C4).sum(1)
        k = int(np.argmax(counts))
        if counts[k] < 15:
            break
        mid = direction(u[(u @ u[k]) >= C4])
        own = past[use[(u @ mid) >= C4]]
        use = use[(u @ mid) < C8]
        if len(own) < 15:
            continue
        gaps = np.diff(own[:, 0])
        valid = (gaps >= 0.35) & (gaps <= 2)
        ratio = gaps[1:] / gaps[:-1]
        if np.count_nonzero(valid[1:] & valid[:-1] & (ratio >= 0.8) & (ratio <= 1.2)) < 8:
            continue
        first = own[own[:, 0] < cut - 35]
        last = own[own[:, 0] >= cut - 20]
        center = direction(last[:, 2:5]) if len(last) >= 5 else mid
        motion = degdot(center, direction(first[:, 2:5]) if len(first) >= 5 else mid)
        # Robust median signed angle on a circle, referenced to the first click.
        ref = last if len(last) >= 5 else own
        az = ref[0, 5] + np.median((ref[:, 5] - ref[0, 5] + 180) % 360 - 180)
        alt = np.median(ref[:, 6])
        pace = np.median(gaps[valid])
        sd = np.median(abs(gaps[valid] - pace))
        feat = dict(
            n0=len(own), pace=pace, mad=sd, level=np.median(own[:, 1]), motion=motion, alt=alt
        )
        prev = own[own[:, 0] >= cut - 10]
        directions.append(dict(g=center, az=az, features=feat, older=rapid(prev[:, 0])))
    return directions


def build(past, recent, cut):
    # The following 3 seconds are never an argument to this function.
    if len(past) < 30 or len(recent) < 5:
        return []
    candidates = groups(past, cut)
    if len(candidates) < 2:
        return []
    valid = []
    for a in candidates:
        w = recent[recent[:, 2:5] @ a["g"] >= C5]
        if len(w) < 2:
            continue
        f = a["features"]
        f.update(n=len(w), db=np.median(w[:, 1]), age=cut - w[-1, 0], last=w[-1, 0] - w[-2, 0])
        a.update(rapid=rapid(w[:, 0]), recent=int((w[:, 0] >= cut - 1.5).sum()))
        valid.append(a)
    rows = []
    for j, b in enumerate(valid):
        if b["features"]["n"] < 3 or b["recent"] < 1:
            continue
        near = [
            (degdot(a["g"], b["g"]), n)
            for n, a in enumerate(valid)
            if n != j and circular(a["az"], b["az"]) >= 25
        ]
        eligible = [pair for pair in near if pair[0] >= 25]
        if not eligible:
            continue
        angle, index = min(eligible)
        a = valid[index]
        row = {
            s + k: float(v)
            for s, src in [("B_", b), ("A_", a)]
            for k, v in src["features"].items()
        }
        row.update(
            B_recent=b["recent"],
            phase=row["B_age"] / row["B_pace"],
            B_rapid=b["rapid"],
            angle=angle,
            scene=max(0, len(recent) - row["B_n"] - row["A_n"]),
            sectors=len(candidates),
            A_rapid=a["rapid"],
            older=a["older"],
            az_a=float(a["az"]),
            az_b=float(b["az"]),
        )
        rows.append((row, b["g"]))
    return rows


def scan(recorder, stamp, length, z):
    t = z[:, 0]
    cuts = np.arange(50, length - 3, 5)
    ids = np.searchsorted(t, cuts[:, None] + np.array([-50, -5, 0])[None, :])
    ans = []
    for cut, (left, middle, right) in zip(cuts, ids):
        for rec, center in build(z[left:middle], z[middle:right], cut):
            after = np.searchsorted(t, [cut + 0.25, cut + 3.25], side="right")
            f = z[after[0] : after[1]]
            own = f[f[:, 2:5] @ center >= C5]
            rec.update(
                deployment=recorder,
                stamp=stamp,
                date=stamp[:8],
                cut=int(cut),
                y=int(len(own) == 0),
                follow=len(own),
                other_follow=len(f) - len(own),
            )
            ans.append(rec)
    return ans, len(cuts)


def sectors(z, t):
    i, j, k = np.searchsorted(z[:, 0], [t - 50, t - 5, t])
    short = z[j:k]
    valid = []
    for m, a in enumerate(groups(z[i:j], t)):
        w = short[short[:, 2:5] @ a["g"] >= C5]
        if len(w) < 2:
            continue
        a.update(
            near=len(w),
            level=float(np.median(w[:, 1])),
            age=t - w[-1, 0],
            number=m,
            active=len(w) >= 3 and t - w[-1, 0] <= 1.5,
        )
        valid.append(a)
    return valid


def distinct(a, b):
    return circular(a["az"], b["az"]) >= 25 and degdot(a["g"], b["g"]) >= 25


def diff(a, b):
    return (
        (degdot(a["g"], b["g"]) / 3) ** 2
        + ((a["features"]["pace"] - b["features"]["pace"]) / 0.2) ** 2
        + ((a["level"] - b["level"]) / 6) ** 2
        + ((a["near"] - b["near"]) / 3) ** 2
    )


def roster(data, idx, *, representatives=False):
    con = duckdb.connect(":memory:", config=CFG)
    seen = set()
    hits = defaultdict(lambda: defaultdict(list))
    periods = defaultdict(list)
    for z in table(data / ("revised.csv" if representatives else BUZZ)):
        rec, s, h, _ = z["buzz"].split("_")
        if rec not in idx or s not in idx[rec]:
            continue
        start = float(h)
        periods[rec, s].append((start, start + float(z["lasts_s"])))
        if z["both_say_buzz"] != "yes":
            continue
        linked = bool(set(z["same_sound"].split()) & seen)
        if (representatives and z["counts"] != "yes") or (not representatives and linked):
            continue
        seen.add(z["buzz"])
        hits[rec][s].append(z)
    panel = []
    stages = []
    for rec in DEPLOY:
        phase = "train" if rec in DEPLOY[:3] else "test"
        pool = dict(active(data, con, rec, {k: idx[rec][k] for k in hits[rec]}))
        for stamp, cues in hits[rec].items():
            seconds = idx[rec][stamp]
            for row in cues:
                t = float(row["buzz"].split("_")[2])
                mark = dict(
                    phase=phase,
                    site=rec[:3],
                    date=stamp[:8],
                    event=row["buzz"],
                    firm=int(row["firm"] == "yes"),
                    duration=float(row["lasts_s"]),
                )
                step = dict(**mark, status="short", neighbors=0, matches=0)
                stages.append(step)
                if t < 50 or t + 5 > seconds:
                    continue
                step["status"] = "missing sector"
                if not row["side_deg"] or stamp not in pool:
                    continue
                z = pool[stamp]
                az = float(row["side_deg"])
                valid = sectors(z, t)
                options = [v for v in valid if circular(v["az"], az) <= 6]
                if not options:
                    continue
                a = min(options, key=lambda v: (circular(v["az"], az), v["number"]))
                listeners = [b for b in valid if b["active"] and distinct(a, b)]
                step["status"] = "no B"
                step["neighbors"] = len(listeners)
                if not listeners:
                    continue
                step["status"] = "no match"
                controls = []
                for h in range(-90, 91, 5):
                    u = t + h
                    if abs(h) < 15 or u < 50 or u + 5 > seconds:
                        continue
                    if any(x <= u + 5 and y >= u - 5 for x, y in periods[rec, stamp]):
                        continue
                    active_now = sectors(z, u)
                    for partner in active_now:
                        if degdot(partner["g"], a["g"]) > 8:
                            continue
                        for focal in active_now:
                            if focal["active"] and distinct(partner, focal):
                                controls.append((u, partner, focal))
                for b in listeners:
                    chosen = []
                    for u, aa, bb in controls:
                        if degdot(bb["g"], b["g"]) > 8:
                            continue
                        loss = diff(a, aa) + diff(b, bb) + ((bb["age"] - b["age"]) / 0.5) ** 2
                        chosen.append((loss, u, aa, bb))

                    if not chosen:
                        continue
                    loss, control, _, other = min(chosen, key=lambda q: (q[0], q[1]))
                    step["matches"] += 1
                    step["status"] = "scored"

                    def follow(time, sector):
                        y = z[(z[:, 0] > time) & (z[:, 0] <= time + 4.25)]
                        return y[y[:, 2:5] @ sector["g"] >= C5, 0]

                    panel.append(
                        dict(
                            phase=phase,
                            rec=rec,
                            stamp=stamp,
                            epoch=t,
                            mark=row,
                            center=b["g"],
                            control=control,
                            cost=loss,
                            target=follow(t, b),
                            reference=follow(control, other),
                        )
                    )
    con.close()
    counts = Counter()
    for r in panel:
        label = r["phase"]
        r["index"] = counts[label]
        counts[label] += 1
    return panel, stages
