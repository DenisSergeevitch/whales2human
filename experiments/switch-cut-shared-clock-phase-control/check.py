"""Enumerate the frozen T-3891 fixture and check the fitted score independently."""
import ast
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import exp, log
import os
from subprocess import check_output

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
RING = np.array([0, 0, 1, 1, 0, 0, 0, 0, 0])
EPSILON = 1e-12
ANCHOR = 2


def pinned_definition(path, digest, name, scope):
    """Load only the reviewed definition from the fixed public Git object."""
    source = check_output(["git", "show", f"{BASE}:{path}"])
    if sha256(source).hexdigest() != digest:
        raise ValueError(f"Unexpected digest for {path}")
    tree = ast.parse(source)
    definition, = [node for node in tree.body if getattr(node, "name", "") == name]
    exec(compile(ast.Module(body=[definition], type_ignores=[]), path, "exec"), scope)
    return scope[name]


def model():
    steps = pinned_definition(
        "experiments/joint_switch.py",
        "b86353d866330eb9fe8fe838ef3ef367f0cd1921bcca32ffa57f44e938977cf9",
        "Steps",
        dict(np=np, Counter=Counter, defaultdict=defaultdict, MIN_CALLS=4, MIN_PAIRS=20),
    )
    allowed = pinned_definition(
        "experiments/switch-cuts/score.py",
        "3ef280727c5715c083ddaf0cf0f4514bf2b4f417120c1940daa3f823fcdf3bd5",
        "allowed",
        dict(np=np),
    )
    return steps, allowed


def independent_geometry(ring):
    """Use integer tenths for intervals and the two ring boundaries for switches."""
    for voice in (0, 1):
        midpoints_twice = [20 * j + 10 + 2 * voice for j in range(8)]
        assert [j for j, mid in enumerate(midpoints_twice) if 60 <= mid < 160] == list(range(3, 8))
    pairs = [
        (a, b)
        for a, b in product(range(8), repeat=2)
        if min(10 * a + 10, 10 * b + 11) - max(10 * a, 10 * b + 1) > 5
    ]
    assert pairs == list(zip(range(8), range(8)))
    boundaries = [j for j in range(9) if ring[j] != ring[(j + 1) % 9]]
    edges = {
        cut: frozenset((j + cut) % 9 for j in boundaries) - {8}
        for cut in range(9)
    }
    global_cuts = tuple(cut for cut, switches in edges.items() if len(switches) == 2)
    state_cuts = tuple(cut for cut in global_cuts if min(edges[cut]) >= 3)
    return pairs, edges, global_cuts, state_cuts


def fit_two_rates(file_count, early_successes):
    """Solve the same ridge fit in early and late logits using two grouped rows."""
    early_count = 6 * file_count
    late_count = 10 * file_count
    late_successes = 4 * file_count - early_successes
    rate_logit = log(2.5 / 6.5)
    # Intercept and constant voice-rate column give one effective late logit.
    base_ridge = 0.001 / (1 + rate_logit ** 2)
    early_logit = late_logit = 0.0
    for _ in range(12):
        early = 1 / (1 + exp(-early_logit))
        late = 1 / (1 + exp(-late_logit))
        early_delta = early_logit - late_logit
        g_early = early_successes - early_count * early - 0.001 * early_delta
        g_late = late_successes - late_count * late + 0.001 * early_delta - base_ridge * late_logit
        h_early = early_count * early * (1 - early) + 0.001
        h_late = late_count * late * (1 - late) + 0.001 + base_ridge
        det = h_early * h_late - 0.001 ** 2
        early_logit += (h_late * g_early + 0.001 * g_late) / det
        late_logit += (h_early * g_late + 0.001 * g_early) / det
    return 1 / (1 + exp(-early_logit)), 1 / (1 + exp(-late_logit))


def independent_score(file_count, origins, edges):
    early_successes = sum(len(edges[cut] & {0, 1, 2}) for cut in origins)
    joint = sum(len(edges[cut] & edges[ANCHOR]) for cut in origins)
    early, late = fit_two_rates(file_count, early_successes)
    residual_sum = (
        joint - early * early_successes - late * (4 * file_count - early_successes)
        + file_count * (3 * early ** 2 + 5 * late ** 2)
    )
    variance_sum = file_count * (3 * early * (1 - early) + 5 * late * (1 - late))
    return residual_sum / variance_sum


def histogram(null_worlds, ref_worlds, scores, independent_scores):
    counts = Counter()
    for actual in null_worlds:
        tail = sum(scores[draw] >= scores[actual] - EPSILON for draw in ref_worlds)
        # Complementary strict comparison avoids sharing the tail implementation.
        below = sum(
            independent_scores[actual] - independent_scores[draw] > EPSILON
            for draw in ref_worlds
        )
        assert tail + below == len(ref_worlds), actual
        counts[tail] += 1
    return counts


def run(file_count, Steps, allowed):
    rows = [
        dict(rec=file, date=file, who=voice, t=call + 0.1 * voice)
        for file, voice, call in product(range(file_count), range(2), range(9))
    ]
    fit = Steps(rows)
    pairs, edges, independent_global, independent_state = independent_geometry(RING)
    offsets = [(16 * file + a, 16 * file + 8 + b) for file in range(file_count) for a, b in pairs]
    assert fit.pairs.T.tolist() == [list(pair) for pair in offsets]
    assert fit.turn == list(range(1, 2 * file_count, 2))
    rings = {cut: np.roll(RING, cut) for cut in range(9)}
    relative = allowed(rings[ANCHOR], "conditional")
    global_cuts = tuple(sorted(int((s + ANCHOR) % 9) for s in relative))
    state_cuts = tuple(
        cut for cut in global_cuts if not np.any(np.diff(rings[cut])[:3])
    )
    assert (global_cuts, state_cuts) == (independent_global, independent_state)
    for cut, labels in rings.items():
        assert set(np.flatnonzero(np.diff(labels))) == edges[cut]
    global_worlds = list(product(global_cuts, repeat=file_count))
    null_worlds = list(product(state_cuts, repeat=file_count))
    scores, independent_scores = {}, {}
    for origins in global_worlds:
        code = np.concatenate([ring for cut in origins for ring in (rings[ANCHOR], rings[cut])])
        scores[origins] = fit.score(code, each=True).mean()
        independent_scores[origins] = independent_score(file_count, origins, edges)
        assert abs(scores[origins] - independent_scores[origins]) < EPSILON / 10, origins

    planted = (ANCHOR,) * file_count
    print(f"files={file_count} pairs={len(offsets)} global cuts={global_cuts} state cuts={state_cuts}")
    print(f"planted joint={2 * file_count}/{len(offsets)} score={scores[planted]:+.8f}")
    for name, ref_worlds in (("global", global_worlds), ("state", null_worlds)):
        counts = histogram(null_worlds, ref_worlds, scores, independent_scores)
        denominator = len(ref_worlds)
        rejects = sum(count for tail, count in counts.items() if 20 * tail < denominator)
        planted_tail = sum(scores[draw] >= scores[planted] - EPSILON for draw in ref_worlds)
        histogram_text = " ".join(f"{tail}:{count}" for tail, count in sorted(counts.items()))
        print(f"{name} rejects={rejects}/{len(null_worlds)} "
              f"planted tail={planted_tail}/{denominator} "
              f"({Fraction(planted_tail, denominator)})")
        print(f"  tail numerator:worlds {histogram_text}")


if __name__ == "__main__":
    definitions = model()
    for count in (4, 3):
        run(count, *definitions)
    print("Independent geometry, grouped scores and all exact tails agree.")
