"""Input contract: seconds on A and B, signed A-clock residuals, ppm."""
from dataclasses import dataclass
from fractions import Fraction as Q
import json
import re


@dataclass(frozen=True)
class Anchor:
    name: str
    a: Q
    b: Q
    residual: tuple[Q, Q]


@dataclass(frozen=True)
class Query:
    name: str
    a: Q
    b: Q
    travel: tuple[Q, Q]
    error: Q
    horizon: Q


@dataclass(frozen=True)
class Trial:
    offset: tuple[Q, Q]
    drift: tuple[Q, Q]
    anchors: tuple[Anchor, ...]
    queries: tuple[Query, ...]


def number(x):
    if type(x) not in (int, str) or not re.fullmatch(
            r'-?[0-9]{1,24}(?:\.[0-9]{1,24}|/[1-9][0-9]{0,23})?', str(x)):
        raise ValueError('expected integer or quoted decimal or fraction')
    return Q(x)


def interval(x):
    if type(x) is not list or len(x) != 2:
        raise ValueError('expected a two-element interval')
    lo, hi = map(number, x)
    if lo > hi:
        raise ValueError('reversed interval')
    return lo, hi


def fields(row, names):
    if type(row) is not dict or set(row) != set(names.split()):
        raise ValueError('required fields: ' + names)


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError('duplicate JSON key')
    return dict(items)


def parse(text):
    obj = json.loads(text, object_pairs_hook=unique)
    fields(obj, 'offset_s drift_ppm anchors queries')
    offset = interval(obj['offset_s'])
    drift = interval(obj['drift_ppm'])
    if drift[0] <= -1000000:
        raise ValueError('correction must preserve time order')
    if not all(type(obj[key]) is list for key in ('anchors', 'queries')) or not obj['queries']:
        raise ValueError('supply two lists including at least one query')
    names, anchors, queries = set(), [], []
    for kind in ('anchors', 'queries'):
        extra = 'residual_s' if kind == 'anchors' else 'travel_s error_s horizon_s'
        for row in obj[kind]:
            fields(row, 'id a_s b_s ' + extra)
            key = row['id']
            if type(key) is not str or not key.strip() or key in names:
                raise ValueError('missing or repeated id')
            names.add(key)
            a, b = number(row['a_s']), number(row['b_s'])
            if kind == 'anchors':
                anchors.append(Anchor(key, a, b, interval(row['residual_s'])))
            else:
                travel = interval(row['travel_s'])
                error, horizon = number(row['error_s']), number(row['horizon_s'])
                if travel[0] < 0 or error < 0 or horizon <= 0:
                    raise ValueError(f'{key}: invalid travel, error or horizon')
                queries.append(Query(key, a, b, travel, error, horizon))
    return Trial(offset, drift, tuple(anchors), tuple(queries))
