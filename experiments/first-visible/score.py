"""First visible phase on the fixed #3723 matches. Times in 0.1 ms, gains in ms."""

from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from runpy import run_path
from statistics import mean

panel = run_path(str(Path(__file__).resolve().parents[1] / "slow-phase/score.py"))
history, errors, report = (panel[k] for k in ("history", "errors", "report"))
LOSS = (0.303, 0.131, 0.072, 0.035)


def control(marks):
    """(lag, gain) in order. Discard everything after the first certain survivor."""
    risks, gains = [], []
    for lag, gain in marks:
        gains.append(gain)
        if lag >= 10000:
            break
        risks.append(LOSS[lag // 2500])
    else:
        gains.append(0.0)  # empty after masking

    def expected(prefix):
        return sum(
            (a - b) * g for (a, b), g in zip(pairwise([1.0, *prefix, 0.0]), gains)
        )

    # Each positive plateau of an extreme prefix sequence touches a ceiling.
    # Otherwise one can move it up and down together, so it is not extreme.
    def vertices(z):
        i = len(z)
        if i == len(risks):
            yield expected(z)
        elif i == 0:
            yield from vertices([risks[0]])
        else:
            for v in {0.0, *risks[i:]}:
                if v <= z[-1]:
                    yield from vertices([*z, v])

    endpoints = list(vertices([]))
    independent = []
    remaining = 1.0
    for r in risks:
        remaining *= r
        independent.append(remaining)
    return (
        gains[0],
        expected(risks),
        expected(independent),
        min(endpoints),
        max(endpoints),
    )


def window(h, c, shift=0):
    prior = history(h, c)
    for x in h:
        if c <= x and x + shift < c + 30000:
            _, old, new = errors(x + shift, prior)
            yield x + shift - c, round(old - new, 6)


def pre(arm):
    return arm.pre[0][1] - arm.pre[0][2] if arm.pre else 0.0


def evaluate(offset=0):
    pairs, cases = panel["collect"](offset)
    results = {}
    for pair in pairs:
        _, slow, raw = cases[pair.key]
        h = [x + offset for x in raw]
        i, u = pair.tick - 1, pair.sham
        t = slow[i]
        after = list(window(h, t))
        before = list(window(h, u))
        real = after[0][1] if after else 0.0
        bare, shared, independent, low, high = control(before)
        plant = control(window(h, u, 200))[1]
        assert low - 1e-10 <= shared <= high + 1e-10
        assert low - 1e-10 <= independent <= high + 1e-10
        results[(*pair.key, pair.tick, u)] = {
            "real": real,
            "bare": bare,
            "shared": shared,
            "independent": independent,
            "unmasked": real - bare,
            "central": real - shared,
            "separate": real - independent,
            "primary": real - high,
            "upper": real - low,
            "placebo": pre(pair.real) - pre(pair.control),
            "planted": plant - shared,
        }
    return pairs, results


def main():
    regular = list(range(-20000, 30000, 5000))
    assert control(window(regular, 0))[1] == -20
    assert control(window(regular, 0, 200))[1] == 20
    assert control([]) == (0.0,) * 5
    pairs, values = evaluate()
    panel["support"]("matched", pairs)
    print(
        "empty windows real/sham",
        *(
            sum(getattr(p, arm).first is None for p in pairs)
            for arm in ("real", "control")
        ),
    )
    cases, ticks = panel["inputs"]()
    for p in pairs:
        _, s, h = cases[p.key]
        i = p.tick - 1
        t = s[i]
        prefix = [x for x in h if x < t]
        for changed in (prefix, prefix + [t]):
            assert history(changed, t) == history(h, t)
            assert panel["select"](changed, i, s, ticks[p.key[:2]]) == p.sham
    print("prefix and boundary checks", len(pairs))

    def get(p, name="primary"):
        return values[(*p.key, p.tick, p.sham)][name]

    for name in next(iter(values.values())):
        report(name, pairs, lambda p, name=name: get(p, name))
    raw = {k: v["unmasked"] for k, v in values.items()}
    print(
        "unmasked wins/ties/losses",
        sum(x > 0 for x in raw.values()),
        sum(x == 0 for x in raw.values()),
        sum(x < 0 for x in raw.values()),
    )
    for f in (min, max):
        v = f(raw.values())
        print("extreme", min(k[:4] for k in raw if raw[k] == v), round(v, 4))
    weeks = defaultdict(list)
    for p in pairs:
        weeks[p.week].append(get(p))
    for year in panel["DIGESTS"]:
        report(str(year), [p for p in pairs if p.key[0] == year], get)
    counts = Counter(p.week for p in pairs)
    busy = min(counts, key=lambda w: (-counts[w], w))
    report(f"omit {busy}", [p for p in pairs if p.week != busy], get)
    for offset in (-1, 1):
        alt, results = evaluate(offset)
        print(
            "B shift ms, lost, added",
            offset / 10,
            len(values.keys() - results.keys()),
            len(results.keys() - values.keys()),
        )
        report(
            "shifted primary",
            alt,
            lambda p, results=results: results[(*p.key, p.tick, p.sham)]["primary"],
        )
    print("Monday pairs primary_ms")
    for w in sorted(weeks):
        print(w, len(weeks[w]), f"{mean(weeks[w]):+.4f}")


if __name__ == "__main__":
    main()
