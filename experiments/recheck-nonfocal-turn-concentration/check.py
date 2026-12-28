"""Independent reconstruction of the primary case keys, angles and forecasts."""
from collections import defaultdict
from decimal import Decimal
import json
import math
from pathlib import Path
import runpy

shared = runpy.run_path(str(Path(__file__).with_name("score.py")))
np = shared["np"]


def orientation(sensor, origin, start, end):
    origin = Decimal(origin)
    xyz = []
    levels = []
    pitch_values = []
    for step in range(start - 4, end + 1):
        instant = origin + Decimal(step) / 10
        i = math.floor(instant * sensor.fs)
        if instant < sensor.start or instant >= sensor.end or i < 0 or i >= len(sensor.values):
            return None
        depth, pitch, heading = sensor.values[i]
        if not all(map(math.isfinite, (depth, pitch, heading))) or Decimal(i) / sensor.fs < sensor.start:
            return None
        levels.append(depth)
        pitch_values.append(pitch)
        xyz.append((math.cos(pitch) * math.cos(heading), math.cos(pitch) * math.sin(heading), math.sin(pitch)))
    first = math.floor((origin + Decimal(start - 4) / 10) * sensor.fs)
    last = math.floor((origin + Decimal(end) / 10) * sensor.fs)
    if not np.isfinite(sensor.values[first:last + 1]).all():
        return None
    direction = []
    for i in range(4, len(xyz)):
        center = tuple(math.fsum(v) / 5 for v in zip(*xyz[i - 4:i + 1]))
        scale = math.hypot(*center)
        if scale <= 1e-12:
            return None
        direction.append(tuple(value / scale for value in center))
    # Half-angle formula using chord lengths, independent of dot/cross.
    angles = [math.degrees(2 * math.atan2(math.dist(u, v), math.hypot(*(a + b for a, b in zip(u, v)))))
              for u, v in zip(direction, direction[1:])]
    bins = [math.fsum(angles[i:i+10]) for i in range(0, len(angles), 10)]
    return bins, levels[4:], pitch_values[4:]


def effective(values):
    total = math.fsum(values)
    return 1 / math.fsum((value / total) ** 2 for value in values) if total else 4.0


def explicit_history(sensor, mark, group, disputed, delta=0):
    origin = mark.t + delta
    observed = orientation(sensor, origin, -120, 0)
    if observed is None:
        return None
    seconds, levels, pitches = observed
    features = []
    for first in (0, 4, 8):
        sample = seconds[first:first + 4]
        features.extend([effective(sample), math.log1p(math.fsum(sample))])
    features.extend(math.log1p(x) for x in seconds[-4:])
    features.extend([levels[-1], pitches[-1], levels[-1] - levels[-21], levels[-1] - levels[-81],
                     pitches[-1] - pitches[-21]])
    features.extend(float(mark.clicks[k + 1] - mark.clicks[k]) for k in (0, 1))
    for test_role in (0, 1):
        earlier = [candidate.t for candidate in group if origin - 10 <= candidate.t < origin
                   and candidate.role == test_role and candidate.row not in disputed]
        features.extend([len(earlier), float(origin - max(earlier)) if earlier else 10.0])
    features.append(sum(other.rec == mark.rec and origin - 30 <= other.t < origin for other in group))
    return features


def duplicate_check(marks):
    duplicates = set()
    days = defaultdict(list)
    for records in marks.values():
        for mark in records:
            if mark.role == 0 and len(mark.clicks) == mark.count and 1 <= mark.count <= 41:
                days[mark.tag[:3], mark.count].append(mark)
    for group in days.values():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if a.tag == b.tag:
                    continue
                if all(abs((ay - ax) - (by - bx)) <= Decimal(".002")
                       for ax, ay, bx, by in zip(a.clicks, a.clicks[1:], b.clicks, b.clicks[1:])):
                    duplicates.update((a.row, b.row))
    return duplicates


def rebuild(directory):
    marks = shared["read_marks"](directory / "retag.csv")
    deployments, pins = shared["deployment_info"]()
    reader = shared["sensor_reader"]()
    disputed = duplicate_check(marks)
    rows = {}
    exclusions = {}
    for tag in shared["TAGS"]:
        group = marks[tag]
        exclusions[tag] = []
        if tag == "115b":
            shared["check_hash"](directory / pins[tag][1], pins[tag][0])
            exclusions[tag].extend([m.row, m.role, "unrepaired"] for m in group)
            continue
        sensor = shared["Sensor"](tag, directory, deployments, pins, reader)
        previous = None
        for mark in group:
            t = mark.t
            issue = t + 1
            prefix = tuple(c for c in mark.clicks if c <= issue)
            reason = None
            if mark.role is None or mark.row in disputed:
                reason = "role"
            elif len(prefix) < 3 or min(prefix[1] - prefix[0], prefix[2] - prefix[1]) < Decimal(".015"):
                reason = "prefix"
            else:
                for other in group:
                    if other.row == mark.row or other.t > issue:
                        continue
                    if other.t >= t - 1 or any(
                        abs(click - anchor) <= Decimal(".002")
                        for click in other.clicks if t - Decimal(".002") <= click <= issue
                        for anchor in prefix[:3]
                    ):
                        reason = "competing"
                        break
            if reason is None:
                features = explicit_history(sensor, mark, group, disputed)
                if features is None:
                    reason = "history"
                elif previous is not None and t - previous < 4:
                    reason = "spacing"
                else:
                    previous = t
                    window = orientation(sensor, t, 20, 60)
                    if window is None:
                        reason = "followup"
                    else:
                        rows[mark.row] = dict(tag=tag, role=mark.role, x=features,
                                              y=effective(window[0]), path=math.fsum(window[0]))
            if reason:
                exclusions[tag].append([mark.row, mark.role, reason])
    return rows, exclusions


def fit_matrix(predictors, labels, test):
    center = predictors.mean(axis=0)
    scale = predictors.std(axis=0)
    standardized = np.divide(predictors - center, np.where(scale > 0, scale, 1))
    n, columns = standardized.shape
    left = np.column_stack((np.ones(n), standardized))
    penalty = np.column_stack((np.zeros(columns), math.sqrt(10) * np.eye(columns)))
    fit, *_ = np.linalg.lstsq(np.vstack((left, penalty)), np.r_[labels, np.zeros(columns)], rcond=None)
    return np.clip(fit[0] + ((test - center) / np.where(scale > 0, scale, 1)) @ fit[1:], 1, 4)


def independent_forecasts(rows):
    by_date = defaultdict(list)
    for number, row in rows.items():
        by_date[row["tag"]].append((number, row))
    earlier = shared["EARLY"]
    wearer = shared["WEARER"]
    predictions = {}
    for tag, tests in by_date.items():
        eligible_tags = [t for t in earlier if wearer.get(t, t) != wearer.get(tag, tag)]
        train = [r for earlier_tag in eligible_tags for _, r in by_date[earlier_tag]]
        if not train:
            continue
        h = np.array([r["x"] for r in train])
        label = np.array([r["y"] for r in train])
        a = np.column_stack((h, [r["role"] for r in train]))
        trial = np.array([r["x"] for _, r in tests])
        role = np.array([r["role"] for _, r in tests])
        history = fit_matrix(h, label, trial)
        update = fit_matrix(a, label, np.column_stack((trial, role)))
        for (key, row), base, next_value in zip(tests, history, update):
            losses = [(row["y"] - v) ** 2 for v in (row["x"][4], base, next_value)]
            predictions[key] = [base, next_value, *losses]
    return predictions


def score_check(data, path):
    rebuilt, excluded = rebuild(data)
    predictions = independent_forecasts(rebuilt)
    if path is not None:
        recorded = json.loads(path.read_text(encoding="utf-8"))
        rows = {int(r["row"]): r for r in recorded["cases"]["primary"]}
        if rows.keys() != rebuilt.keys() or excluded != recorded["exclusions"]:
            raise AssertionError(f"Eligibility differs on {len(rows.keys() ^ rebuilt.keys())} recorded keys")
        for key, result in rebuilt.items():
            r = rows[key]
            if (r["role"], r["tag"]) != (result["role"], result["tag"]):
                raise AssertionError(f"Tag or status disagreement at line {key}")
            np.testing.assert_allclose([*r["x"], r["y"], r["path"]],
                                       [*result["x"], result["y"], result["path"]], atol=1e-10, rtol=0)
        actual = {int(k): v for k, v in recorded["predictions"].items()}
        if actual.keys() != predictions.keys():
            raise AssertionError("Forecast availability disagrees")
        for key, forecast in predictions.items():
            np.testing.assert_allclose(actual[key], forecast, atol=1e-9, rtol=0)
    groups = defaultdict(list)
    for key, forecast in predictions.items():
        groups[rebuilt[key]["tag"]].append(forecast[2:])
    date_loss = {tag: np.mean(loss, axis=0) for tag, loss in groups.items()}
    print(f"Independently rebuilt {len(rebuilt)} primary cases, {sum(map(len, excluded.values()))} exclusions,"
          f" and {len(predictions)} forecasts.")
    for period in ("EARLY", "LATER"):
        losses = [date_loss[tag] for tag in shared[period] if tag in date_loss]
        print(period, [round(v, 9) for v in np.mean(losses, axis=0)])


if __name__ == "__main__":
    score_check(*shared["arguments"]())
