"""Rebuild T02 rows with decimal clocks and check ridge scores by least squares."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from runpy import run_path

import numpy as np

primary = run_path(Path(__file__).with_name("score.py"))
RELEASE, SHA, TAGS, VIEWS = (primary[key] for key in ("RELEASE", "SHA", "TAGS", "VIEWS"))


def reconstruct(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    observations = defaultdict(list)
    possible_duplicates = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, record in enumerate(csv.DictReader(stream), 2):
            rec = record["REC"]
            tag = rec[:6]
            if tag not in VIEWS:
                continue
            role = int(record["Whale"])
            gaps = [D(record[f"ICI{k}"]) for k in range(1, int(record["nClicks"]))]
            begin = D(record["TsTo"])
            arrivals = [begin + sum(gaps[:k]) for k in range(len(gaps) + 1)]
            observations[rec].append((line, role, arrivals, gaps))
            if role == 1 and gaps:
                possible_duplicates[VIEWS[tag], len(gaps)].append((line, tag, gaps))

    flagged = set()
    for peers in possible_duplicates.values():
        for i, (line, tag, gaps) in enumerate(peers):
            for other, alternate, offsets in peers[i + 1:]:
                if tag != alternate and all(abs(a - b) < D(".002") for a, b in zip(gaps, offsets)):
                    flagged.update((line, other))

    def prefix(call):
        return len(call[2]) >= 5

    def start(call):
        return call[2][0]

    def finish(call):
        return call[2][4]

    def shape(call):
        logged = np.array([float(g.ln()) for g in call[3][:4]])
        return logged - logged.mean()

    def norm(vector):
        return np.sqrt(vector @ vector / 4)

    forecast = {}
    for rec, series in observations.items():
        tag = rec[:6]
        if tag not in TAGS:
            continue
        series.sort(key=lambda call: (start(call), call[0]))
        unique = Counter(map(start, series))
        cut = D(RELEASE[tag] - 30) if tag in RELEASE else D("Infinity")
        all_b = [call for call in series if call[1] == 1]
        all_a = [call for call in series if call[1] == 2]
        clicks = [(t, call[0]) for call in series for t in call[2]]

        def clear(call):
            for own_click in call[2][:5]:
                if any(other != call[0] and t <= finish(call) and abs(own_click - t) <= D(".002")
                       for t, other in clicks):
                    return False
            return True

        for i, b0 in enumerate(all_b[1:], 1):
            b1 = all_b[i - 1]
            b = all_b[i + 1] if i + 1 < len(all_b) else None
            limit = start(b) if b else D("Infinity")
            if not all(prefix(c) and unique[start(c)] == 1 and c[0] not in flagged
                       for c in (b0, b1)):
                continue
            for j, a in enumerate(all_a[1:], 1):
                if not start(b0) < start(a) < limit:
                    continue
                a0 = all_a[j - 1]
                h = (a0, b0, b1)
                if not prefix(a) or not finish(a) < cut or unique[start(a)] != 1:
                    continue
                if not all(prefix(c) and finish(c) < start(a) <= start(c) + 30
                           and unique[start(c)] == 1 for c in h):
                    continue
                if any(start(a) < start(c) <= finish(a) for c in series):
                    continue
                if not all(map(clear, (a, *h))):
                    continue
                sa, s0, last, prev = map(shape, (a, *h))
                unordered = norm(np.sort(sa) - np.sort(s0))
                prior = norm(last - prev)
                novelty = max(0., norm(sa - s0) - unordered)
                recent = [c for c in series if start(a) - 30 <= start(c) < start(a)]
                x = np.concatenate((
                    [float(sum(c[3][:4]).ln()) for c in (a, *h)],
                    sa, last, prev, np.sort(sa), np.sort(s0),
                    [float(start(a) - start(a0)), float(start(a) - start(b0)),
                     float(start(b0) - start(b1)), prior, unordered,
                     len(recent), sum(c[1] == 1 for c in recent)],
                ))
                entry = dict(rec=rec, day=TAGS[tag], a=a[0], a0=a0[0], b0=b0[0], b1=b1[0],
                             cue=novelty, context=x)
                if b:
                    margin = start(b) - finish(a)
                    if (D(".25") <= margin <= 10 and prefix(b) and finish(b) < cut
                            and unique[start(b)] == 1 and b[0] not in flagged and clear(b)):
                        entry.update(b=b[0], margin=float(margin), y=norm(shape(b) - last))
                forecast[a[0]] = entry
                break
    return forecast, flagged


def verify_fit(turns, result, cue="cue", row_scores=None):
    dates = {e["day"] for e in turns}
    for day, expected in result.items():
        training = [e for e in turns if e["day"] != day]
        testing = [e for e in turns if e["day"] == day]
        n_by_day = Counter(e["day"] for e in training)
        weights = np.array([1 / ((len(dates) - 1) * n_by_day[e["day"]]) for e in training])
        targets = np.array([e["y"] for e in training])
        answers = np.array([e["y"] for e in testing])
        np.testing.assert_allclose(answers.mean(), expected["repeat"], atol=1e-11)
        for key in ("context", "added"):
            def predictors(rows):
                return np.array([
                    [*e["context"], *([e[cue]] if key == "added" else [])] for e in rows
                ])

            x = predictors(training)
            mu = np.average(x, weights=weights, axis=0)
            sigma = np.sqrt(np.average((x - mu)**2, weights=weights, axis=0))
            sigma[sigma <= 1e-12] = 1
            z = (x - mu) / sigma
            root = np.sqrt(weights)
            design = np.column_stack((np.ones(len(z)), z))
            penalty = np.column_stack((np.zeros(x.shape[1]), np.sqrt(.2) * np.eye(x.shape[1])))
            beta = np.linalg.lstsq(
                np.vstack((design * root[:, None], penalty)),
                np.concatenate((targets * root, np.zeros(x.shape[1]))), rcond=None
            )[0]
            pred = np.maximum(0, beta[0] + ((predictors(testing) - mu) / sigma) @ beta[1:])
            np.testing.assert_allclose(abs(pred - answers).mean(), expected[key], atol=1e-11)
            if row_scores is not None:
                np.testing.assert_allclose(
                    pred, [row_scores[e["a"]][key] for e in testing], atol=1e-11
                )
        np.testing.assert_allclose(beta[-1], expected["slope"], atol=1e-11)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    args = parser.parse_args()
    checked, flags = reconstruct(args.s01)
    groups = primary["load"](args.s01)
    assert flags == primary["disputes"](groups)
    issues, _, _ = primary["select"](groups, flags)
    assert set(checked) == {e["a"] for e in issues}
    for event in issues:
        independent = checked[event["a"]]
        for k in ("rec", "a0", "b0", "b1", "b"):
            assert event.get(k) == independent.get(k), (event["a"], k)
        for k in ("context", "cue", "y", "margin"):
            if k in event:
                np.testing.assert_allclose(event[k], independent[k], atol=1e-10)
    # The frozen retrospective flags are held fixed while deleting every later mark.
    for event in issues:
        rec, time = event["rec"], event["issue"]
        truncated = []
        for call in groups[rec]:
            clicks = tuple(click for click in call.clicks if click <= time)
            if clicks:
                truncated.append(replace(call, clicks=clicks, gaps=call.gaps[:len(clicks)-1]))
        visible, _, _ = primary["select"]({rec: truncated}, flags)
        match = next(e for e in visible if e["a"] == event["a"])
        assert match["context"] == event["context"] and match["cue"] == event["cue"]

    rows, summary = primary["report"](issues)
    actual = [e for e in checked.values() if "y" in e]
    verify_fit(actual, summary["per_date"], row_scores={e["a"]: e for e in rows})

    # Make the decoy assignments from independently reconstructed issue rows.
    stacks = defaultdict(list)
    for event in checked.values():
        stacks[event["rec"]].append(event)
    for stack in stacks.values():
        # Entries were reconstructed in B0 order within each REC.
        if len(stack) > 1:
            for i, event in enumerate(stack):
                event["prev_cue"] = stack[i - 1]["cue"]
                event["next_cue"] = stack[(i + 1) % len(stack)]["cue"]
    moved = [event for event in actual if "prev_cue" in event]
    assert len(moved) == summary.get("shift", {}).get("n", 0)
    for key in ("cue", "prev_cue", "next_cue"):
        if moved:
            _, scored = primary["fit_score"](
                [event for event in issues if "y" in event and "prev_cue" in event], key
            )
            verify_fit(moved, scored, key)
    assert len(rows) == len(actual)
    print(f"Checked {len(flags)} flags, {len(issues)} issues, {len(rows)} scored turns, "
          f"and {len(summary['per_date'])} date scores by decimal reconstruction "
          "and augmented least squares. All issues survive truncation at decision.")


if __name__ == "__main__":
    main()
