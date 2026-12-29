"""Score detections, groups, roles and directed replies separately."""
from collections import Counter


def validate(pred, n_samples):
    """Check one JSON prediction. Times are channel 0 sample numbers."""
    def samples(xs):
        return (type(xs) is list
                and all(type(x) is int and 0 <= x < n_samples for x in xs)
                and all(a < b for a, b in zip(xs, xs[1:])))

    if type(pred) is not dict or set(pred) != {"peaks", "calls", "links"}:
        raise ValueError("Expected peaks, calls and links")
    calls = pred["calls"]
    if not samples(pred["peaks"]) or type(calls) is not list or type(pred["links"]) is not list:
        raise ValueError("Expected strictly increasing peak samples and two lists")
    available = set(pred["peaks"])
    for call in calls:
        if type(call) is not dict or set(call) != {"source", "clicks"}:
            raise ValueError("Each call needs source and clicks")
        role, clicks = call["source"], call["clicks"]
        if type(role) is not int or role not in (-1, 0, 1, 2):
            raise ValueError("Invalid source, use -1 for unknown")
        if not samples(clicks) or len(clicks) < 3 or not available.issuperset(clicks):
            raise ValueError("A call needs at least three ordered, unused peak samples")
        available.difference_update(clicks)
    seen = set()
    for edge in pred["links"]:
        if (type(edge) is not list or len(edge) != 2
                or any(type(i) is not int or not 0 <= i < len(calls) for i in edge)
                or edge[0] == edge[1] or tuple(edge) in seen):
            raise ValueError("Expected a unique directed link between distinct calls")
        seen.add(tuple(edge))


def _match(times, peaks):
    """Sorted inputs. Pair earliest feasible neighbours, preserving tied truths."""
    i = 0
    for p in peaks:
        while i < len(times) and times[i] < p - 48:
            i += 1
        if i < len(times) and times[i] <= p + 48:
            yield p, i
            i += 1


def evaluate(truth, pred):
    """Use after validation. Keep masked clicks in direct and track coverage separately."""
    groups, calls, peaks = truth["calls"], pred["calls"], pred["peaks"]
    events = sorted((t, i) for i, g in enumerate(groups) for t in g["clicks"])
    times = [t for t, _ in events]
    covered = [not any(a <= t < b for a, b in truth["missing"]) for t in times]
    hits = dict(_match(times, peaks))
    rest = [p for p in peaks if p not in hits]
    echo_hits = sum(1 for _ in _match(sorted(truth["echoes"]), rest))
    matched, labelled = {}, {}
    for i, call in enumerate(calls):
        votes = Counter(events[hits[p]][1] for p in call["clicks"] if p in hits)
        # A true group has four clicks, so two disjoint calls cannot both win it.
        for j, count in votes.items():
            if count >= 3 and 2 * count > len(call["clicks"]):
                matched[i] = j
                if call["source"] == groups[j]["source"]:
                    labelled[i] = j
    target = {(0, j) for j, g in enumerate(groups) if g["reply"]}
    links = pred["links"]
    correct = sum((labelled.get(i), labelled.get(j)) in target for i, j in links)
    return dict(direct=len(times), covered=sum(covered), peaks=len(peaks), hits=len(hits),
                covered_hits=sum(covered[i] for i in hits.values()), echo_hits=echo_hits,
                groups=len(groups), calls=len(calls), recovered=len(matched),
                correct_role=len(labelled),
                unknown_role=sum(calls[i]["source"] == -1 for i in matched),
                true_links=len(target), links=len(links), correct_links=correct,
                alerts=int(bool(links)), false_alerts=int(correct < len(links)),
                success=int(correct > 0))


def self_test():
    """Hand-counted cases including exact tolerances and a competing echo."""
    assert list(_match([100, 100, 200], [51, 52, 148, 249])) == [(52, 0), (148, 1)]
    assert list(_match([100, 150], [142, 198])) == [(142, 0), (198, 1)]
    a, b = [100, 200, 300, 400], [500, 600, 700, 800]
    key = dict(calls=[dict(source=0, clicks=a, reply=False),
                      dict(source=1, clicks=b, reply=True)],
               missing=[[600, 700]], echoes=[100, 900])
    ca, cb = dict(source=0, clicks=a), dict(source=1, clicks=[500, 700, 800])
    p = dict(peaks=a + cb["clicks"] + [900], calls=[ca, cb], links=[[0, 1]])
    validate(p, 1000)
    assert evaluate(key, p) == dict(
        direct=8, covered=7, peaks=8, hits=7, covered_hits=7, echo_hits=1,
        groups=2, calls=2, recovered=2, correct_role=2, unknown_role=0,
        true_links=1, links=1, correct_links=1, alerts=1, false_alerts=0, success=1)
    unknown = evaluate(key, dict(p, calls=[ca, dict(cb, source=-1)]))
    assert unknown["unknown_role"] == unknown["false_alerts"] == 1 and not unknown["success"]
    both = evaluate(key, dict(p, links=[[0, 1], [1, 0]]))
    assert both["success"] == both["false_alerts"] == 1
    tie = dict(p, calls=[dict(source=0, clicks=a[:3] + cb["clicks"])], links=[])
    assert evaluate(key, tie)["recovered"] == 0
    for bad in (dict(p, extra=0), dict(p, peaks=[True]), dict(p, peaks=[1000]),
                dict(p, peaks=[1, 1]), dict(p, peaks=[1, 0]), dict(p, calls=[ca, ca]),
                dict(p, calls=[ca, dict(cb, source=True)]), dict(p, links=[[0, True]]),
                dict(p, links=[[0, 2]]), dict(p, links=[[1, 1]]), dict(p, links=[[0, 1]] * 2)):
        try:
            validate(bad, 1000)
        except ValueError:
            continue
        raise AssertionError(f"Accepted invalid prediction {bad}")
