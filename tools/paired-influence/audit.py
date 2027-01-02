"""Exact sensitivity of a fixed pair of forecasts to whole-group removal."""
import csv
from dataclasses import dataclass
from fractions import Fraction
import re


@dataclass(frozen=True)
class Pair:
    key: str
    group: str
    reference: Fraction
    candidate: Fraction
    gain: Fraction


def number(value):
    """Limit decimal length so that exact arithmetic and rendering are bounded."""
    if not re.fullmatch(r'(?:[0-9]{1,24}(?:\.[0-9]{1,24})?|\.[0-9]{1,24})', value):
        raise ValueError('expected a nonnegative decimal, up to 24 digits either side')
    return Fraction(value)


def pair(key, group, reference, candidate, mode):
    for value in (key, group):
        if not value or not value.isprintable() or value.strip() != value:
            raise ValueError('empty, nonprinting or padded identifier')
    if mode == 'hits':
        if {reference, candidate} - {'0', '1'}:
            raise ValueError('hits must be 0 or 1')
    elif mode != 'loss':
        raise ValueError('mode must be hits or loss')
    a, b = number(reference), number(candidate)
    return Pair(key, group, a, b, b - a if mode == 'hits' else a - b)


def read_csv(stream, mode):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != ['case', 'group', 'reference', 'candidate']:
        raise ValueError('expected header case,group,reference,candidate')
    pairs = []
    for row in reader:
        try:
            if len(row) != 4:
                raise ValueError('expected exactly four fields')
            pairs.append(pair(*row, mode))
        except ValueError as exc:
            raise ValueError(f'line {reader.line_num}: {exc}') from exc
    require_panel(pairs)
    return pairs


def require_panel(pairs):
    seen = set()
    for row in pairs:
        if row.key in seen:
            raise ValueError(f'duplicate case {row.key!r}, including across groups')
        seen.add(row.key)
    if len({row.group for row in pairs}) < 2:
        raise ValueError('at least two nonempty groups required')


def by_group(pairs):
    """Store disagreements even when pooled scores tie."""
    require_panel(pairs)
    sizes, scores = {}, {}
    for row in pairs:
        if row.group not in scores:
            sizes[row.group] = 0
            scores[row.group] = dict(reference=Fraction(), candidate=Fraction(),
                                     gain=Fraction(), better=0, worse=0, tied=0)
        sizes[row.group] += 1
        score = scores[row.group]
        for field in ('reference', 'candidate', 'gain'):
            score[field] += getattr(row, field)
        score['better' if row.gain > 0 else 'worse' if row.gain < 0 else 'tied'] += 1
    result = {}
    for label, score in sorted(scores.items()):
        n = sizes[label]
        for field in ('reference', 'candidate', 'gain'):
            score[field] /= n
        result[label] = dict(cases=n, **score)
    return result


def summarize(groups, equal):
    """Compute pooled and equally weighted target means from the same groups."""
    weights = {key: 1 if equal else g['cases'] for key, g in groups.items()}
    size = sum(weights.values())
    return {field: sum(weights[key]*g[field] for key, g in groups.items()) / size
            for field in ('reference', 'candidate', 'gain')}


def audit(pairs, margin=Fraction(0)):
    if not isinstance(margin, (int, Fraction)) or margin < 0:
        raise ValueError('expected a nonnegative exact margin')
    groups = by_group(pairs)
    out = dict(groups=groups, margin=margin)
    for field in ('cases', 'better', 'worse', 'tied'):
        out[field] = sum(g[field] for g in groups.values())
    for equal, label in ((False, 'per_case'), (True, 'per_group')):
        out[label] = summarize(groups, equal)
        row = out[label]
        row['omit'] = omissions(groups, row['gain'], equal)
        row['erase'] = erase(groups, margin, equal)
    return out


def omissions(groups, mean, equal):
    size = len(groups) if equal else sum(g['cases'] for g in groups.values())
    deleted = {}
    for key, g in groups.items():
        weight = 1 if equal else g['cases']
        remaining = (mean * size - g['gain'] * weight) / (size - weight)
        deleted[key] = dict(gain=remaining, shift=remaining - mean)
    return deleted


def erase(groups, margin, equal):
    """A strict gain survives iff total weighted excess is positive."""
    excess = {key: (g['gain'] - margin)*(1 if equal else g['cases'])
              for key, g in groups.items()}
    total = sum(excess.values())
    if total <= 0:
        return []
    order = sorted(excess, key=lambda key: (-excess[key], key))
    for count, key in enumerate(order[:-1], 1):
        total -= excess[key]
        if total <= 0:
            return order[:count]
    return None
