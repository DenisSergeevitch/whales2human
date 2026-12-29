"""Backward search independent of the forward edge score in check.py."""
from functools import lru_cache
import math


def crosscheck(clicks, similarity, initial_step, chosen):
    @lru_cache(None)
    def suffix(i, log_interval):
        # A nonempty suffix is required only at the anchor.
        value = -math.inf if i == 0 else 0.
        selected = ()
        ti, level, identity = clicks[i]
        for j in range(i+1, len(clicks)):
            tj, next_level, other = clicks[j]
            if tj - ti > 4:
                break
            if abs(level - next_level) > 9:
                continue
            for pieces in (1, 2):
                size = (tj-ti) / pieces
                if size < .3 or size > 2:
                    continue
                new = math.log(size)
                score = (5.5 if identity == other else 10*similarity - 4.5)
                score -= 3*(pieces-1) + 200*(new-log_interval)**2
                rest, tail = suffix(j, new)
                if score + rest > value:
                    value = score + rest
                    selected = ((j, size),) + tail
        return value, selected

    expected, sequence = suffix(0, math.log(initial_step))
    suffix.cache_clear()
    if chosen is None:
        if sequence:
            raise ValueError("missed continuation")
        return
    if abs(chosen.value - expected) > 1e-8:
        raise ValueError("different path value")
    if tuple(zip(chosen.indices[1:], chosen.gaps)) != sequence:
        raise ValueError("different path")
