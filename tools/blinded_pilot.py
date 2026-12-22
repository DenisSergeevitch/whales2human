"""One steward, synthetic requests only. No real reservations or outcome inputs."""

import csv
from pathlib import Path
from typing import NamedTuple


class Request(NamedTuple):
    draft: str
    plan: str = "P1"
    code: str = "score_v1"


def score_v1(outcomes):
    """P1 predicts one against a constant zero. Only the verdict may leave."""
    eligible = [y for y in outcomes if y is not None]
    if len(eligible) < 3:
        return "inconclusive"
    return "passed" if eligible.count(1) > eligible.count(0) else "failed"


def pilot():
    # The steward has already grouped all aliases by encounter and date.
    # An unlisted view stays on hold. Each approved mock batch has three groups.
    aliases = {
        "tag": "a", "excerpt": "a", "retagged": "a",
        "second": "b", "third": "c", "fourth": "d", "fifth": "e",
        "sixth": "f", "seventh": "g", "eighth": "h", "ninth": "i",
    }
    unavailable = set()
    with Path(__file__).with_name("encounters.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["encounter"] == "dm119":
                assert row["state"] == "development"
                for view in row["views"].split():
                    aliases[view] = row["encounter"]
                unavailable.add(row["encounter"])
    assert aliases["S01:119a"] == aliases["S19A:119b"] == "dm119"

    log = []
    reservations = {}

    def reserve(request, views, batch, expected):
        # Only the steward writes, in sequence. Never accept a cached decision.
        groups = {aliases.get(v) for v in views}
        if not groups or None in groups:
            status = "held"
        elif batch in reservations or groups & unavailable:
            status = "declined"
        else:
            unavailable.update(groups)  # No release, even after a crash.
            reservations[batch] = (request, groups, "reserved")
            status = "reserved"
        log.append((batch if status == "reserved" else "-", *request, status))
        if status != expected:
            raise AssertionError(f"{request.draft}: expected {expected}, got {status}")

    def record(batch, request, status):
        owner, groups, last = reservations[batch]
        allowed = {
            "reserved": {"setup-failed", "consumed"},
            "setup-failed": {"retry-cleared", "consumed-uncertain"},
            "retry-cleared": {"setup-failed", "consumed"},
            "consumed": {"failed", "passed", "inconclusive", "no-score"},
        }
        if owner != request or status not in allowed.get(last, ()):
            raise ValueError("Request changed or invalid transition")
        reservations[batch] = (owner, groups, status)
        log.append((batch, *request, status))

    def setup_failure(batch, request, *, no_scoring, no_access):
        record(batch, request, "setup-failed")
        cleared = no_scoring and no_access
        record(batch, request, "retry-cleared" if cleared else "consumed-uncertain")

    first, other = Request("mock-A"), Request("mock-B")
    changed = Request("mock-A", "P2", "score_v2")
    left = ("tag", "second", "third")
    right = ("excerpt", "fourth", "fifth")
    snapshot = unavailable.copy()
    for views in (left, right):
        assert {aliases[v] for v in views}.isdisjoint(snapshot)

    reserve(first, left, "Q7", "reserved")
    reserve(other, right, "J3", "declined")
    reserve(Request("mock-C"), ["S19A:119b"], "L5", "declined")
    reserve(Request("mock-D"), ["uncertain"], "T4", "held")

    # The steward has verified no scoring and no access for this setup failure.
    setup_failure("Q7", first, no_scoring=True, no_access=True)
    try:
        record("Q7", changed, "consumed")
    except ValueError:
        pass
    else:
        raise AssertionError("Revised request accepted as a retry")
    record("Q7", first, "consumed")
    record("Q7", first, score_v1([1, 0, 0]))
    reserve(changed, ["retagged", "second", "third"], "C6", "declined")
    assert ("Q7", *first, "failed") in log

    reserve(other, ["fourth", "fifth", "sixth"], "R8", "reserved")
    record("R8", other, "consumed")
    record("R8", other, "no-score")
    third = Request("mock-E")
    reserve(third, ["seventh", "eighth", "ninth"], "Y2", "reserved")
    setup_failure("Y2", third, no_scoring=True, no_access=False)

    for batch, request in [("Q7", first), ("R8", other), ("Y2", third)]:
        try:
            record(batch, request, "consumed")
        except ValueError:
            continue
        raise AssertionError("Second attempt allowed")
    private = set(aliases) | set(aliases.values())
    if any(not private.isdisjoint(row) for row in log):
        raise AssertionError("Private key in public record")
    return log


if __name__ == "__main__":
    print("batch draft plan code status")
    for event in pilot():
        print(*event)
