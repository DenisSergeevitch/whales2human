"""Registered offline replay of the marked-role turn concentration test."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
import math
import os
from pathlib import Path
import subprocess

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
import scipy

ROOT = Path(__file__).resolve().parents[2]
BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
EARLY = ("106a", "114b", "119b", "061b", "078a", "085a", "090b")
LATER = ("097a", "100b", "103a", "115b", "134a")
TAGS = EARLY + LATER
RELEASE = dict(zip(EARLY, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
WEARER = {tag: group[0] for group in (("078a", "085a", "090b"), ("119b", "097a")) for tag in group}
PAIR = {"119b": ("119a", "1870.161"), "078a": ("078c", "-2466.838"), "090b": ("090a", "1449.715")}
ALT_LIMIT = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
TOL = Decimal(".002")


@dataclass(frozen=True)
class Mark:
    row: int
    tag: str
    rec: str
    t: Decimal
    role: int | None
    count: int
    clicks: tuple

    @property
    def gaps(self):
        return tuple(b - a for a, b in zip(self.clicks, self.clicks[1:]))

    @property
    def complete(self):
        return len(self.clicks) == self.count and 1 <= self.count <= 41


def pinned_bytes(path):
    local = ROOT / path
    if local.is_file():
        return local.read_bytes()
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def check_hash(path, expected):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected version of {path.name}")


def read_marks(path):
    check_hash(path, RETAG)
    result = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = row["Tag"][2:]
            if tag[:3] not in {candidate[:3] for candidate in TAGS}:
                continue
            t = Decimal(row["TsTo"])
            count = int(row["nClicks"] or 0)
            try:
                voice = int(row["Whale"])
                focal = Decimal(row["Focal"])
                role = 1 if focal == 0 and voice > 1 else 0 if focal == 1 and voice == 1 else None
            except (InvalidOperation, ValueError):
                role = None
            clicks = [t]
            for k in range(1, min(count, 41)):
                gap = Decimal(row[f"ICI{k}"] or 0)
                if gap <= 0:
                    break
                clicks.append(clicks[-1] + gap)
            result[tag].append(Mark(line, tag, row["REC"], t, role, count, tuple(clicks)))
    for group in result.values():
        group.sort(key=lambda mark: (mark.t, mark.row))
    return result


def similar(a, b):
    return a.complete and b.complete and a.count == b.count and all(
        abs(x-y) <= TOL for x, y in zip(a.gaps, b.gaps)
    )


def duplicate_focal(marks):
    seen = defaultdict(list)
    disputed = set()
    for mark in (m for group in marks.values() for m in group if m.role == 0 and m.complete):
        peers = seen[mark.tag[:3], mark.count]
        for peer in peers:
            if mark.tag != peer.tag and similar(mark, peer):
                disputed.update((peer.row, mark.row))
        peers.append(mark)
    return disputed


def deployment_info():
    raw = pinned_bytes("experiments/behaviour-labels/deployments.csv")
    if hashlib.sha256(raw).hexdigest() != DEPLOY:
        raise ValueError("Unexpected version of deployments.csv")
    deployments = {row["tag"][-4:]: row for row in csv.DictReader(io.StringIO(raw.decode()))}
    pins = {}
    for line in pinned_bytes("experiments/translator/sensors.sha256").decode().splitlines():
        digest, name = line.split()
        pins[name.split("_")[1][:4]] = (digest, name)
    return deployments, pins


def sensor_reader():
    spec = spec_from_file_location("project_s06", ROOT / "tools/s06.py")
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Sensor:
    def __init__(self, tag, directory, deployments, pins, reader):
        digest, name = pins[tag]
        path = directory / name
        check_hash(path, digest)
        mat = reader.loadmat(path, variable_names=["fs", "p", "pitch", "head"], squeeze_me=True,
                             repair=("faults", "end", "compass"), blame="acc")
        self.fs = Decimal(str(mat["fs"]))
        if self.fs not in (10, Decimal("12.5")):
            raise ValueError(f"Unexpected fs for {tag}")
        self.values = np.column_stack([mat[k] for k in ("p", "pitch", "head")])
        deployment = deployments[tag]
        self.start = max(120, int(deployment["on_whale_s"]) + 30)
        self.end = min(int(deployment["off_whale_s"]), RELEASE.get(tag, math.inf),
                       len(self.values) / float(self.fs)) - 30
        if not self.end > self.start:
            raise ValueError(f"Empty attachment interval for {tag}")

    def bounds(self, origin, start, stop):
        begin = origin + Decimal(start) / 10
        end = origin + Decimal(stop) / 10
        first, last = int(begin * self.fs), int(end * self.fs)
        if begin < self.start or end >= self.end or first < 0 or last >= len(self.values):
            return None
        if Decimal(first) / self.fs < self.start:
            return None
        if not np.isfinite(self.values[first:last + 1]).all():
            return None
        return first, last

    def segment(self, origin, start, stop):
        if self.bounds(origin, start - 4, stop) is None:
            return None
        ix = [int((origin + Decimal(k) / 10) * self.fs) for k in range(start - 4, stop + 1)]
        pressure, pitch, head = self.values[ix].T
        axis = np.column_stack((np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head), np.sin(pitch)))
        length = stop - start + 1
        mean_axis = sum(axis[j:j + length] for j in range(5)) / 5
        norm = np.linalg.norm(mean_axis, axis=1)
        if np.any(norm <= 1e-12):
            return None
        vectors = mean_axis / norm[:, None]
        dots = (vectors[1:] * vectors[:-1]).sum(axis=1)
        crosses = np.linalg.norm(np.cross(vectors[:-1], vectors[1:]), axis=1)
        angles = np.degrees(np.arctan2(crosses, dots))
        seconds = angles.reshape(-1, 10).sum(axis=1)
        return seconds, pressure[4:], pitch[4:]


def duration(seconds):
    total = float(np.sum(seconds))
    denom = float(np.dot(seconds, seconds))
    return total * total / denom if denom else 4.0


def clock_history(seq, origin):
    start_count = bisect_left(seq, origin) - bisect_left(seq, origin - 10)
    age = float(origin - seq[bisect_left(seq, origin) - 1]) if start_count else 10.0
    return (start_count, age)


def history(sensor, motion_anchor, acoustic_anchor, mark, role_times, rec_times):
    obs = sensor.segment(motion_anchor, -120, 0)
    if obs is None:
        return None
    seconds, depth, pitch = obs
    x = []
    for start in (0, 4, 8):
        chunk = seconds[start:start + 4]
        x.extend((duration(chunk), np.log1p(chunk.sum())))
    x.extend(np.log1p(seconds[-4:]))
    x.extend((depth[-1], pitch[-1], depth[-1] - depth[-21], depth[-1] - depth[-81],
              pitch[-1] - pitch[-21]))
    x.extend(map(float, mark.gaps[:2]))
    for times in role_times:
        x.extend(clock_history(times, acoustic_anchor))
    x.append(bisect_left(rec_times, acoustic_anchor) - bisect_left(rec_times, acoustic_anchor - 30))
    phase = -1 if x[12] < -0.5 else 1 if x[12] > 0.5 else 0
    return list(map(float, x)), phase, float(depth[-1])


def outcome(sensor, origin):
    observed = sensor.segment(origin, 20, 60)
    if observed is None:
        return None
    travel = observed[0]
    return duration(travel), float(travel.sum())


def footprint(group):
    marks = sorted((click, mark.row) for mark in group for click in mark.clicks)
    return marks, [x[0] for x in marks]


def conflict(lookup, times, centers, row, tolerance=TOL, cutoff=None):
    for center in centers:
        left = bisect_left(times, center - tolerance)
        right = bisect_right(times, min(center + tolerance, cutoff) if cutoff is not None else center + tolerance)
        if any(other != row for _, other in lookup[left:right]):
            return True
    return False


def acoustic_windows(group, disputed):
    lookup, click_times = footprint(group)
    starts = [mark.t for mark in group]
    roles = tuple([mark.t for mark in group if mark.role == r and mark.row not in disputed] for r in (0, 1))
    recs = defaultdict(list)
    for mark in group:
        recs[mark.rec].append(mark.t)
    eligible = {}
    stops = {}
    for mark in group:
        t = mark.t
        if mark.role is None or mark.row in disputed:
            stops[mark.row] = "role"
        elif len(mark.clicks) < 3 or min(mark.gaps[:2]) < Decimal(".015") or mark.clicks[2] > t + 1:
            stops[mark.row] = "prefix"
        elif bisect_right(starts, t + 1) - bisect_left(starts, t - 1) > 1 or conflict(
            lookup, click_times, mark.clicks[:3], mark.row, cutoff=t + 1
        ):
            stops[mark.row] = "competing"
        else:
            eligible[mark.row] = mark
    return roles, recs, eligible, stops


def select_group(group, sensor, disputed, shift=Decimal(0), placebo=True):
    roles, recs, eligible, stops = acoustic_windows(group, disputed)
    all_rows, exclusions = [], []
    last = Decimal("-Infinity")
    for mark in group:
        if mark.row not in eligible:
            exclusions.append([mark.row, mark.role, stops[mark.row]])
            continue
        t = mark.t
        rec = recs[mark.rec]
        now = history(sensor, t + shift, t, mark, roles, rec)
        if now is None:
            exclusions.append([mark.row, mark.role, "history"])
            continue
        if t - last < 4:
            exclusions.append([mark.row, mark.role, "spacing"])
            continue
        last = t
        future = outcome(sensor, t + shift)
        if future is None:
            exclusions.append([mark.row, mark.role, "followup"])
            continue
        features, phase, depth = now
        earlier = history(sensor, t - 8, t - 8, mark, roles, rec) if placebo else None
        before = outcome(sensor, t - 8) if earlier is not None else None
        # Each observed row still has its issue scheduled after truncation: only
        # its prefix, earlier starts and marks through issue, and prior samples
        # can enter the checks above. Validate a direct clipped reconstruction.
        bounded = tuple(z for z in mark.clicks if z <= t + 1)
        if bounded[:3] != mark.clicks[:3] or not sensor.bounds(t + shift, -124, 0):
            raise AssertionError("Issue features do not survive their history bound")
        left, right = bisect_left(rec, t), bisect_right(rec, t)
        active = depth >= 1 and left > 0 and right < len(rec) and t - rec[left - 1] <= 30 and rec[right] - t <= 30
        all_rows.append(dict(row=mark.row, tag=mark.tag, rec=mark.rec, t=str(t), role=mark.role,
                             depth=depth, phase=phase, x=features, y=future[0], path=future[1], active=active,
                             complete_by_issue=mark.complete and mark.clicks[-1] <= t + 1,
                             before_x=earlier[0] if before is not None else None,
                             before_y=before[0] if before is not None else None))
    return all_rows, exclusions


def load_cases(directory):
    marks = read_marks(directory / "retag.csv")
    disputed = duplicate_focal(marks)
    deployments, pins = deployment_info()
    reader = sensor_reader()
    cases = {"primary": [], "minus": [], "plus": []}
    exclusions = {}
    for tag in TAGS:
        if tag == "115b":
            check_hash(directory / pins[tag][1], pins[tag][0])
            exclusions[tag] = [[m.row, m.role, "unrepaired"] for m in marks[tag]]
            continue
        sensor = Sensor(tag, directory, deployments, pins, reader)
        for key, shift in (("primary", Decimal(0)), ("minus", Decimal("-.5")), ("plus", Decimal(".5"))):
            rows, refused = select_group(marks[tag], sensor, disputed, shift, placebo=key == "primary")
            cases[key].extend(rows)
            if key == "primary":
                exclusions[tag] = refused
    return marks, disputed, cases, exclusions


def ridge(x, y, test):
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    z = (x - center) / scale
    weights = np.linalg.solve(z.T @ z + 10 * np.eye(x.shape[1]), z.T @ (y - y.mean()))
    prediction = np.clip(y.mean() + ((test - center) / scale) @ weights, 1, 4)
    return prediction, float(weights[-1])


def fitter(rows):
    if not rows:
        return {}, {}, None
    x = np.array([r["x"] for r in rows])
    y = np.array([r["y"] for r in rows])
    roles = np.array([r["role"] for r in rows])
    aug = np.column_stack((x, roles))
    tags = np.array([r["tag"] for r in rows])
    wearers = np.array([WEARER.get(tag, tag) for tag in tags])
    early = np.isin(tags, EARLY)
    by_row = {}
    losses = {}
    for tag in TAGS:
        select = tags == tag
        train = early & (wearers != WEARER.get(tag, tag))
        if not select.any() or not train.any():
            continue
        h, _ = ridge(x[train], y[train], x[select])
        a, _ = ridge(aug[train], y[train], aug[select])
        loss = np.column_stack(((y[select] - x[select, 4]) ** 2, (y[select] - h) ** 2, (y[select] - a) ** 2))
        losses[tag] = loss.mean(axis=0).tolist()
        for i, ph, pa, values in zip(np.flatnonzero(select), h, a, loss):
            by_row[rows[i]["row"]] = [float(ph), float(pa), *map(float, values)]
    slope = ridge(aug[early], y[early], aug[early][:1])[1] if early.any() else None
    return losses, by_row, slope


def panels(losses):
    return [np.mean([losses[t] for t in panel if t in losses], axis=0).tolist()
            if any(t in losses for t in panel) else None for panel in (EARLY, LATER)]


def report_fit(rows):
    losses, predictions, slope = fitter(rows)
    return dict(losses=losses, panels=panels(losses), slope=slope, cases=len(predictions))


def gain(matrix):
    return matrix[1] - matrix[2] if matrix is not None else None


def phase_groups(rows):
    group = defaultdict(list)
    for i, case in enumerate(rows):
        group[case["tag"], case["rec"], case["phase"]].append(i)
    return [sorted(group[k], key=lambda i: (Decimal(rows[i]["t"]), rows[i]["row"])) for k in sorted(group)]


def rotate(rows, key, groups, rng):
    values = [r[key] for r in rows]
    result = list(values)
    for ix in groups:
        n = int(rng.integers(len(ix)))
        for i, j in zip(ix, ix[n:] + ix[:n]):
            result[i] = values[j]
    return [dict(r, **{key: result[i]}) for i, r in enumerate(rows)]


def validity(fit):
    a, b = fit["panels"]
    slope = fit["slope"]
    return bool(a and b and slope < 0 and gain(a) >= 0.01 * a[1] and gain(b) > 0 and a[2] < a[0] and b[2] < b[0])


def calibration(rows):
    rng = np.random.default_rng(26122667)
    output = {}
    for label, subset in (("all", rows), ("without061b", [r for r in rows if r["tag"] != "061b"]),
                          ("thinned", thin(rows))):
        _, pred, _ = fitter(subset)
        observed = [dict(r, residual=r["y"] - pred[r["row"]][0]) for r in subset if r["row"] in pred]
        groups = phase_groups(observed)
        counts = [0, 0]
        for _ in range(100):
            shuffled = rotate(observed, "residual", groups, rng)
            for i, delta in enumerate((0, .1)):
                synthetic = [dict(r, y=float(np.clip(pred[r["row"]][0] + r["residual"] - delta * r["role"], 1, 4)))
                             for r in shuffled]
                counts[i] += validity(report_fit(synthetic))
        output[label] = dict(cases=len(observed), zero=counts[0], planted=counts[1], draws=100)
    return output


def thin(rows):
    nonfocal = defaultdict(list)
    for row in rows:
        if row["role"] == 1:
            nonfocal[row["tag"], row["rec"]].append(row)
    dropped = set()
    for group in nonfocal.values():
        if len(group) >= 4:
            ordered = sorted(group, key=lambda r: (Decimal(r["t"]), r["row"]))
            dropped.update(r["row"] for r in ordered[-math.ceil(len(ordered)/4):])
    return [r for r in rows if r["row"] not in dropped]


def alternate_audit(marks, duplicates, rows):
    keys = {r["row"] for r in rows if r["role"] == 1}
    result = {}
    for b, (a, offset) in PAIR.items():
        offset = Decimal(offset)
        raw_a, raw_b = marks[a], marks[b]
        scored = [m for m in raw_b if m.row in keys]

        def clear(group, data):
            look, times = footprint(group)
            return [m for m in data if m.complete and m.count >= 3 and m.row not in duplicates and
                    m.clicks[-1] < ALT_LIMIT.get(m.tag, 10**6) - 30 and
                    not conflict(look, times, m.clicks, m.row)]

        left = clear(raw_b, scored)
        right = clear(raw_a, [m for m in raw_a if m.role == 0])
        timed = sum(any(abs(y.t - x.t - offset) <= Decimal(".1") for y in right) for x in left)
        fingerprints = [(x.row, y.row, y.t - x.t - offset) for x in left for y in right if similar(x, y)]

        def links(shift):
            candidates = [(x, y) for x, y, lag in fingerprints if abs(lag - shift) <= Decimal(".1")]
            counts = Counter(key for pair in candidates for key in pair)
            return [pair for pair in candidates if all(counts[k] == 1 for k in pair)]

        result[b] = dict(scored=len(scored), clear=len(left), timed=timed, links=links(0),
                         decoys=[len(links(s)) for s in range(-10, 11) if s])
    return result


def role_counts(rows):
    return dict(sorted((tag, [sum(r["tag"] == tag and r["role"] == role for r in rows) for role in (0, 1)])
                       for tag in TAGS))


def summarize(cases, marks, disputed, exclusions):
    rows = cases["primary"]
    losses, predictions, slope = fitter(rows)
    groups = phase_groups(rows)
    mixed = [i for group in groups if len({rows[i]["role"] for i in group}) == 2 for i in group]
    largest = max((tag for tag in TAGS), key=lambda tag: sum(r["tag"] == tag for r in rows))
    common = [r for r in rows if r["before_y"] is not None]
    before = [dict(r, x=r["before_x"], y=r["before_y"]) for r in common]
    controls = {
        "common_forward": report_fit(common), "backward": report_fit(before),
        "minus": report_fit(cases["minus"]), "plus": report_fit(cases["plus"]),
        "mixed_phase": report_fit([rows[i] for i in mixed]),
        "without_largest": report_fit([r for r in rows if r["tag"] != largest]),
        "without_061b": report_fit([r for r in rows if r["tag"] != "061b"]),
        "active_inner": report_fit([r for r in rows if r["active"]]),
        "above_1m": report_fit([r for r in rows if r["depth"] >= 1]),
        "unflagged_orientation": report_fit([r for r in rows if r["tag"] not in ("114b", "119b", "090b", "134a")]),
        "full_train_by_issue": report_fit([r for r in rows if r["complete_by_issue"]]),
        "past_path_at_least_1": report_fit([r for r in rows if r["x"][5] >= math.log(2)]),
        "drop_repeated_wearers": report_fit([r for r in rows if r["tag"] not in WEARER]),
    }
    rng = np.random.default_rng(26122665)
    real = gain(panels(losses)[0])
    count = 0
    if real is not None:
        for _ in range(499):
            count += gain(report_fit(rotate(rows, "role", groups, rng))["panels"][0]) >= real
    rng = np.random.default_rng(26122666)
    interval = []
    for panel in (EARLY, LATER):
        gs = [gain(losses[tag]) for tag in panel if tag in losses]
        interval.append(np.percentile(rng.choice(gs, (9999, len(gs))).mean(axis=1), [2.5, 97.5]).tolist() if gs else None)
    counts = role_counts(rows)
    supported = [tag for tag in TAGS if min(counts[tag]) >= 5]
    support_met = len(supported) >= 5 and len(set(supported)&set(EARLY)) >= 3 and len(set(supported)&set(LATER)) >= 2
    assignment = alternate_audit(marks, disputed, rows)
    calibration_results = calibration(rows)
    role_travel = {}
    for role in (0, 1):
        sample = [r for r in rows if r["role"] == role]
        role_travel[str(role)] = dict(n=len(sample), effective_seconds=float(np.mean([r["y"] for r in sample])),
                                     mean_angular_path=float(np.mean([r["path"] for r in sample])),
                                     zero_path=sum(r["path"] == 0 for r in sample))
    public = dict(versions=[np.__version__, scipy.__version__], counts=counts, supported=supported,
                  support_met=support_met, losses=losses, panels=panels(losses), slope=slope,
                  intervals=interval, controls=controls, largest=largest, role_travel=role_travel,
                  rotation_tail=(count + 1) / 500 if real is not None else None,
                  rotation_mixed_groups=sum(len({rows[i]["role"] for i in group}) == 2 for group in groups),
                  audit={k: dict(v, links=len(v["links"])) for k, v in assignment.items()},
                  calibration=calibration_results,
                  excluded={tag: dict(Counter(reason for _, _, reason in refused)) for tag, refused in exclusions.items()})
    return public, predictions, assignment


def arguments():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("cases_path", type=Path, nargs="?")
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    if args.cases_path is not None and args.cases is not None:
        cli.error("Provide the case file once")
    return args.data, args.cases or args.cases_path


def main():
    directory, case_path = arguments()
    marks, disputed, cases, exclusions = load_cases(directory)
    aggregate, predictions, assignment = summarize(cases, marks, disputed, exclusions)
    if case_path is not None:
        payload = dict(cases=cases, exclusions=exclusions, predictions=predictions,
                       assignment=assignment, aggregate=aggregate)
        case_path.write_text(json.dumps(payload, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(aggregate, allow_nan=False))


if __name__ == "__main__":
    main()
