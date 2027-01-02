"""Replay the six published weights and the hindsight diagnostic on #5444."""
from collections import Counter, defaultdict
from math import exp, fsum, log, prod
from pathlib import Path
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

LEVELS = (1, 2, 3, 5, 7, "all")
AREAS = ("ECU", "CHL_N", "GAL")


def aggregate(by_campaign):
    areas = defaultdict(list)
    for (area, _), values in by_campaign.items():
        areas[area].append(fmean(values))
    return [fmean(areas[a]) for a in AREAS]


def predict(prior, models, prefix, mask, exponent, support):
    logs, products = {}, {}
    for clan, distribution in models.items():
        def likelihood(key):
            if key in mask:
                return fsum(distribution[t] for t in mask if t[0] == key[0])
            return distribution.get(key, distribution[key[0], ""])
        values = list(map(likelihood, prefix))
        logs[clan] = log(prior[clan]) + exponent * fsum(map(log, values))
        products[clan] = prior[clan] * prod(values)**exponent

    def mixture(weights):
        raw = {k: fsum(w * models[c][k] for c, w in weights.items()) for k in support}
        total = fsum(raw.values())
        return {k: v / total for k, v in raw.items()}

    peak = max(logs.values())
    result = mixture({c: exp(v - peak) for c, v in logs.items()})
    other = mixture(products)
    assert max(abs(result[k] - other[k]) for k in support) < 1e-10
    return result


def main(source):
    raw = score.inventory(source)[0]
    cases = score.run(source)
    rows = defaultdict(lambda: defaultdict(list))
    aligned, counts = Counter(), Counter()
    wins = 0
    assert len(cases) == 51
    for day, case in cases.items():
        area, year, early, _, _, nmarkers, _, targets, original, model = case
        vocab, markers, _, controls, dates, p = model
        prior = score.context(day, dates)
        prefix = [score.token(raw[i]) for i in early]
        for j, target in enumerate(targets):
            if not target:
                continue
            support = set(vocab) - markers - set(prefix) - (controls if j else set())
            assert support == set(original[j][0])
            keys = [score.token(raw[i]) for i in target]
            freq = Counter(k if k in support else (k[0], "") for k in keys)

            def loss(q):
                return -fsum(n * log(q[k]) for k, n in freq.items()) / len(keys)

            for weight in LEVELS:
                exponent = 1 if weight == "all" else weight / len(prefix)
                losses = []
                for i, mask in enumerate((set(), markers, controls)[:2+j]):
                    q = predict(prior, p, prefix, mask, exponent, support)
                    if weight == 1:
                        assert max(abs(q[k] - original[j][i][k]) for k in support) < 1e-10
                    losses.append(loss(q))
                rows[weight, j][area, year].append(losses[1] - losses[2 if j else 0])

        # Later calls helped establish this label. Use it only after forecasting.
        labels = {raw[i]["clan_name"] for i in set(early) | set(targets[0])}
        assert len(labels) == 1
        clan = labels.pop()
        support = original[0][1]
        mass = fsum(p[clan][k] for k in support)
        gains = []
        for i in targets[0]:
            key = score.token(raw[i])
            if key not in support:
                key = (key[0], "")
            gains.append(log(p[clan][key] / mass) - log(support[key]))
        gain = fmean(gains)
        wins += int(gain > 0)
        counts[area] += nmarkers
        for key in prefix:
            if key in markers:
                # Undo the uniform smoothing in score.train.
                weights = {c: (float(sum(dates[c].values())) + 1) * p[c][key]
                           - 1 / len(vocab) for c in p}
                donor = max(weights, key=weights.get)
                assert weights[donor] >= .8 * fsum(weights.values()) - 1e-10
                aligned[area] += int(donor == clan)

    print("weight / primary ECU CHL_N GAL / specificity ECU CHL_N GAL")
    for weight in LEVELS:
        primary, specific = [aggregate(rows[weight, j]) for j in (0, 1)]
        assert [sum(map(len, rows[weight, j].values())) for j in (0, 1)] == [51, 50]
        assert specific[1] < 0 and specific[2] < 0
        if weight == 1:
            assert abs(fmean(primary) - .059395118855) < 1e-10 and primary[1] < 0
        if weight == "all":
            assert primary[1] > 0
        print(weight, *(f"{v:+.7f}" for v in primary + specific))
    assert wins == 47 and (aligned["CHL_N"], counts["CHL_N"]) == (11, 21)
    print("hindsight wins", wins, "of", len(cases))
    for area in AREAS:
        print(area, "aligned markers", aligned[area], "of", counts[area])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
