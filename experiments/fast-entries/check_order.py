"""Reconstruct interior openings and first listed B starts from pinned inputs."""

from collections import Counter

from check_four import SECOND, TAGS, streams


PROMPTS = {52, 129, 356, 695, 1044, 1056, 1061, 1065, 1067, 1210, 2298, 2547, 3906}
ARMS = {(True, False, False): 1, (False, False, True): -1}


def verify(raw, may_root, sensors, observed):
    counts = Counter()
    seen = set()
    for name, events in streams(raw, may_root):
        events.sort()
        replies = iter((t, line) for t, line, is_b, _ in events if is_b)
        first = next(replies, None)
        end = -1
        for i, (start, line, _, gaps) in enumerate(events):
            if i > end:
                end = i
                while end + 1 < len(events) and events[end + 1][0] - events[end][0] <= 20 * SECOND:
                    end += 1
            if len(gaps) != 3 or not all(15_000_000 <= x <= 600_000_000 for x in gaps):
                continue
            fourth = start + sum(gaps)
            deadline = fourth + SECOND
            if events[end][0] < deadline:
                continue
            if name in TAGS:
                lo, hi = sensors[name][2:4]
                if line in PROMPTS or start / SECOND < lo or deadline / SECOND > hi:
                    continue

            # Keep ties at start, including B on an earlier source line.
            while first and first[0] < start:
                first = next(replies, None)
            if first and first[0] <= fourth:
                continue
            hit = first[1] if first and first[0] <= deadline else None
            arm = ARMS.get(tuple(x >= 100_000_000 for x in gaps), 0)
            key = name, line
            if key in seen or observed.get(key) != (arm, hit):
                raise AssertionError(f'{key}: expected {(arm, hit)}, observed {observed.get(key)}')
            seen.add(key)
            counts[arm] += 1
    if seen != observed.keys():
        raise AssertionError(f'unexpected openings: {observed.keys() - seen}')
    print('Independent check: openings and B lines agree; LSS / SSL / other:',
          counts[1], counts[-1], counts[0])
