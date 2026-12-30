"""Recover the S07 keys from published case numbers, including unknown S04 pool sizes."""
from collections import defaultdict
import random


def prefixes():
    """States after 28 S04 draws, keeping one cheapest path per identical state."""
    rng = random.Random(20261221)
    states = {rng.getstate(): 0}
    for k in (2, 6, 6, 2, 6, 6):
        nxt = {}
        for state, used in states.items():
            for n in range(k, 604 - used + 1):
                rng.setstate(state)
                rng.sample(range(n), k)
                after = rng.getstate()
                if used + n < nxt.get(after, 605):
                    nxt[after] = used + n
        states = nxt
    return states


def keys(small_join, full_join, case_numbers):
    """Both joins are triples of the T-748 key, focal status and unsigned gap in ms."""
    pools = defaultdict(list)
    for name, focal, d in small_join:
        group = 'control' if d <= .03 else 'agree' if d <= .10 else 'small' if d <= .25 else 'large'
        if group != 'agree':
            pools[focal, group].append(name)
    rest = {name for name, focal, d in full_join if focal == 0 and d > .25}
    states = prefixes()
    print('Possible sampler states after S04', len(states))
    kept, maps = 0, set()
    for state in states:
        rng = random.Random(0)
        rng.setstate(state)
        first = [None] * 28
        for key in sorted(pools):
            seq = sorted(pools[key])
            k = 2 if key[1] == 'control' else 6
            first.extend(rng.sample(seq, min(k, len(seq))))
        assert len(first) == 43
        rng.shuffle(first)
        early = {i: x for i, x in enumerate(first, 1) if x}
        if early.keys() != case_numbers:
            continue
        kept += 1
        late = sorted(rest - set(early.values()))
        random.Random(20261222).shuffle(late)
        assert len(late) == 23
        maps.add(tuple({**early, **dict(enumerate(late, 101))}.items()))
    print('States matching the published S07 positions', kept, 'distinct maps', len(maps))
    if not maps:
        raise ValueError('No key matches S07 case identifiers')
    return [dict(rows) for rows in sorted(maps)]
