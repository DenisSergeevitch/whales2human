"""Independently recount T-3210 endpoints and refit the frozen forecasts."""
import argparse
from collections import defaultdict
from importlib.util import spec_from_file_location, module_from_spec
from math import ceil, isclose
from pathlib import Path
from statistics import mean, median


def load_score():
    spec = spec_from_file_location("ascent_score", Path(__file__).with_name("score.py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


score = load_score()  # Reuse the pinned input contract and compare against its published scorer.
np = score.np


def segments(rate, pressure, on, off, faults):
    segment = []
    for i, p in enumerate(pressure):
        second = i / rate
        usable = on <= second < off and -5 <= p <= 2000
        if usable and not any(a - 1 <= second <= b + 1 for a, b in faults):
            segment.append(float(p))
        elif segment:
            yield i - len(segment), segment
            segment = []
    if segment:
        yield len(pressure) - len(segment), segment


def shallow_excursions(depth, rate):
    count = 0
    departure = None
    armed = False
    for i, p in enumerate(depth):
        if p > 10:
            count = 0
            if armed:
                departure, armed = i, False
        else:
            count += 1
            if count == ceil(5 * rate):
                if departure is not None:
                    yield departure, i - count + 1, True
                departure, armed = None, True
    if departure is not None:
        yield departure, len(depth), False


def observable(depth, start, stop, rate):
    first_100 = first_200 = None
    deep = False
    maximum = depth[start]
    for i in range(start, stop):
        p = depth[i]
        maximum = max(maximum, p)
        if first_100 is None and p >= 100:
            first_100 = i
        if first_200 is None and p >= 200:
            first_200 = i
        deep = deep or p >= 300
        if deep and p <= 200:
            sample_60 = round(60 * rate)
            if i - start < sample_60 or first_100 >= first_200:
                return True, None
            offsets = (round(30 * rate), sample_60)
            speed = [(depth[i - lag] - p) / (lag / rate) for lag in offsets]
            return True, (i, first_100, first_200, speed + [(i - start) / rate, maximum])
    return deep, None


def recount(directory):
    results = []
    prefixes = 0
    for tag, component, rate, pressure, on, off, faults in score.inputs(directory):
        deep_seen = False
        for origin, raw in segments(rate, pressure, on, off, faults):
            offset = origin + 4
            depth = [median(raw[i - 4:i + 1]) for i in range(4, len(raw))]
            history = []
            for a, b, completed in shallow_excursions(depth, rate):
                deep, observed = observable(depth, a, b, rate)
                if not deep:
                    continue
                note = dict(tag=tag, date=tag[:-1], component=component, start=a + offset,
                            complete=completed, issue=None, finish=None, feature=None, features=None,
                            target=None, descent=None, d100=None, d200=None, earlier=None)
                if observed:
                    t, start_down, end_down, variables = observed
                    prefix_depth = depth[:t + 1]
                    prefix_excursions = list(shallow_excursions(prefix_depth, rate))
                    assert prefix_excursions[-1] == (a, t + 1, False)
                    assert observable(prefix_depth, a, t + 1, rate) == (True, observed)
                    prefixes += 1
                    dt = (end_down - start_down) / rate
                    note.update(issue=t + offset, d100=start_down + offset, d200=end_down + offset,
                                descent=dt, feature=variables)
                    horizon = t + ceil(300 * rate)
                    for j in range(t, min(horizon + 1, len(depth))):
                        if depth[j] <= 100 and (j - t) / rate <= 300:
                            note.update(finish=j + offset, target=(j - t) / rate)
                            break
                    if note["target"] is None and horizon < len(depth):
                        note["target"] = 300.0
                if not deep_seen:
                    deep_seen = True
                    note["status"] = "first"
                    results.append(note)
                    continue
                if observed is None:
                    note["status"] = "no_issue"
                elif not history or not history[-1]["complete"] or history[-1]["finish"] is None:
                    note["status"] = "no_history"
                else:
                    last = history[-1]
                    note["features"] = variables + [last["descent"], last["target"], dt - last["descent"]]
                    note["status"] = "scored" if note["target"] is not None else "censored"
                    if len(history) > 1 and history[-2]["complete"] and history[-2]["finish"] is not None:
                        note["earlier"] = last["descent"] - history[-2]["descent"]
                results.append(note)
                history.append(note)
    return results, prefixes


def refit(rows, displaced):
    components = sorted({row["component"] for row in rows})
    if len(components) < 2:
        return None, {}, None
    velocities = [row["features"] + ([row["earlier"]] if displaced else []) for row in rows]
    targets = [row["target"] for row in rows]
    predicted = np.zeros((len(rows), 3 if displaced else 2))
    slopes, date_losses = {}, defaultdict(list)
    for held in components:
        fit = [j for j, row in enumerate(rows) if row["component"] != held]
        for m, addition in enumerate([[], [6]] + ([[7]] if displaced else [])):
            columns = list(range(6)) + addition
            center = [mean(velocities[j][c] for j in fit) for c in columns]
            width = [
                mean((velocities[j][c] - mu) ** 2 for j in fit) ** 0.5 or 1
                for c, mu in zip(columns, center)
            ]

            def normalized(j):
                return [(velocities[j][c] - mu) / sd for c, mu, sd in zip(columns, center, width)]

            k = len(columns)
            penalty = np.column_stack((np.zeros(k), np.eye(k)))
            design = np.concatenate(([[1] + normalized(j) for j in fit], penalty))
            beta = np.linalg.lstsq(design, [targets[j] for j in fit] + [0] * k, rcond=None)[0]
            for j, row in enumerate(rows):
                if row["component"] == held:
                    prediction = min(300, max(0, float(beta @ ([1] + normalized(j)))))
                    predicted[j, m] = prediction
            if m == 1:
                slopes[held] = beta[-1] / width[-1]
    for row, predictions in zip(rows, predicted):
        date_losses[row["date"]].append([abs(x - row["target"]) for x in predictions])
    scores = [mean(mean(column) for column in (list(zip(*date_losses[d]))[m] for d in date_losses))
              for m in range(predicted.shape[1])]
    return predicted, slopes, scores


def verify(directory):
    independent, prefixes = recount(directory)
    reference = score.panel(directory)
    assert len(independent) == len(reference)
    for left, right in zip(independent, reference):
        assert left.keys() == right.keys()
        for field, value in left.items():
            if field in ("feature", "features") and value is not None:
                np.testing.assert_allclose(value, right[field], rtol=1e-12, atol=1e-12)
            else:
                assert value == right[field], (left["tag"], left["start"], field)
    scored, common, primary, secondary = score.evaluate(reference)
    eligible = [row for row in independent if row["status"] == "scored"]
    for selected, result, displaced in [
        (eligible, primary, False), ([row for row in eligible if row["earlier"] is not None], secondary, True)
    ]:
        prediction, slopes, maes = refit(selected, displaced)
        expected, expected_slopes = result
        if expected is None:
            assert prediction is None
            continue
        np.testing.assert_allclose(prediction, expected, atol=1e-9, rtol=0)
        assert slopes.keys() == expected_slopes.keys()
        assert all(isclose(v, expected_slopes[k], abs_tol=1e-9, rel_tol=0) for k, v in slopes.items())
        np.testing.assert_allclose(maes, score.summarize(selected, *result)["mae"], atol=1e-9, rtol=0)
    print(f"Matched {len(reference)} deep excursions, {prefixes} prefix checks, "
          f"{len(scored)} primary and {len(common)} displaced predictions through the full replay.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s06_dir", type=Path)
    verify(parser.parse_args().s06_dir)
