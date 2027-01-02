"""The statistic is a ratio of sums from complete clusters."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Cluster:
    label: str
    net: int
    size: int

    def __post_init__(self):
        if not isinstance(self.label, str) or not self.label or self.label != self.label.strip():
            raise ValueError('group names must be nonempty with no surrounding spaces')
        if len(self.label) > 200 or not self.label.isprintable():
            raise ValueError('invalid group name')
        if type(self.net) is not int or type(self.size) is not int:
            raise ValueError('expected integer net and opportunities')
        if not 1 <= self.size <= 10**12 or abs(self.net) > self.size:
            raise ValueError('require |net| <= opportunities in 1..10^12')


def validate(rows):
    if not 2 <= len(rows) <= 200:
        raise ValueError('need 2 to 200 groups')
    if len({c.label for c in rows}) != len(rows):
        raise ValueError('duplicate group, combine its totals first')


def observed(rows):
    validate(rows)
    return Fraction(sum(c.net for c in rows), sum(c.size for c in rows))
