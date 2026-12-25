"""Follow-up challenges to the selected starts model. See return-history-plan.md."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_history as rh  # noqa: E402

MAIN = dict(
    zip(
        "091b 097a 100b 115b 133b 134a".split(),
        "20150401 20150407 20150410 20160424 20160512 20160513".split(),
    )
)
SWAP = {tag[:-1] + "a" if tag in ("091b", "100b", "133b") else tag: d for tag, d in MAIN.items()}


def forecasts(s):
    # With only onset counts and coverage, or with the new A start block but no new B features.
    _, fixed, _, _, own, starts, clicks = s.designs
    counts = np.column_stack((own, starts[:, -2:]))
    entry = np.column_stack((fixed, starts[:, -7:]))
    models = [fixed, own, counts, entry, starts, clicks]
    loss = np.zeros((len(s.y), len(models)))
    for day in (*rh.DEV, "later"):
        train = np.isin(s.day, rh.DEV) & (s.day != day)
        test = s.day == day if day != "later" else np.isin(s.day, rh.LATER)
        for j, x in enumerate(models):
            z = x[test] @ rh.fit(x[train], s.y[train])
            loss[test, j] = np.logaddexp(0, (1 - 2 * s.y[test]) * z)
    return loss


def summarize(s, loss, days, use=True, tag=None):
    results = []
    ids = np.cumsum(s.k == 0)
    for day in days:
        keep = (s.day == day) & use
        if keep.any():
            results.append(loss[keep].sum(axis=0) / len(np.unique(ids[keep])))
        elif tag:
            print("unsupported", tag, day)
    if not results:
        return
    mean = np.mean(results, axis=0)
    if tag:
        ix = np.isin(s.day, days) & use
        print(tag, len(results), len(np.unique(ids[ix])), ix.sum(), s.y[ix].sum(), *mean.round(7))
    return mean


def challenge(s, loss, days):
    here = np.isin(s.day, days)
    panel = "earlier" if days == rh.DEV else "later"
    for day in days:
        summarize(s, loss, [day], tag=day)
    summarize(s, loss, days, tag=panel)
    for label, groups in [("day", s.day), ("recording", s.rec)]:
        omit = np.array([summarize(s, loss, days, groups != g) for g in np.unique(groups[here])])
        gains = omit[:, [0, 2, 3]] - omit[:, [4]]
        print(
            panel,
            label,
            "deletions vs fixed/counts/entry",
            len(gains),
            "min",
            *gains.min(0).round(7),
            "max",
            *gains.max(0).round(7),
        )
    # For the contribution use the original interval denominator, including zero contributors.
    quiet = s.designs[5][:, -7:-5].sum(axis=1) == 0
    summarize(s, loss * quiet[:, None], days, tag=panel + "_contribution")
    print(
        "no recent entry",
        panel,
        (here & quiet).sum(),
        "loss per bin",
        *np.mean([loss[(s.day == d) & quiet].mean(0) for d in days], axis=0).round(7),
    )


def collisions(groups):
    flagged = set()
    for (d, rec), rows in groups.items():
        marks = sorted((t, c.row) for c in rows for t in c.times)
        for i, (t, r) in enumerate(marks):
            j = i - 1
            while j >= 0 and t - marks[j][0] <= 2_000_000:
                other = marks[j][1]
                if other != r:
                    flagged.update([(d, rec, r), (d, rec, other)])
                j -= 1
    return flagged


def roles(s, groups, loss):
    bad = collisions(groups)
    clean = np.array(
        [
            (d, r, i) not in bad and (d, r, j) not in bad
            for d, r, i, j in zip(s.day, s.rec, s.start_row, s.next_row)
        ]
    )
    one = s.role == 1
    undisputed = ~np.isin(s.rec, rh.DISPUTED)
    for name, mask in [
        ("one", one),
        ("others", ~one),
        ("one_undisputed", one & undisputed),
        ("filtered", one & undisputed & clean),
    ]:
        for d in rh.LATER:
            summarize(s, loss, [d], mask, name + "_" + d)
        summarize(s, loss, rh.LATER, mask, name)


def examples(s, loss):
    first = np.flatnonzero(s.k == 0)
    nats = np.add.reduceat(loss, first, axis=0)
    hits = np.add.reduceat(s.y, first)
    eligible = np.flatnonzero(np.isin(s.day[first], rh.LATER))
    for a, b in [(0, 4), (4, 5)]:
        delta = nats[eligible, a] - nats[eligible, b]
        for j in eligible[[delta.argmin(), delta.argmax()]]:
            i = first[j]
            print(
                "example",
                s.day[i],
                s.rec[i],
                s.start_row[i],
                s.next_row[i],
                "role",
                s.role[i],
                "hit",
                hits[j],
                "loss",
                *nats[j].round(6),
            )


def spent(root, s):
    dev = np.isin(s.day, rh.DEV)
    coefs = [rh.fit(x[dev], s.y[dev]) for x in s.designs]
    print("spent F04", *rh.MODELS)
    for name, views in [("main", MAIN), ("swap", SWAP)]:
        groups = rh.load(root, views)
        f = rh.build({key: g for key, g in groups.items() if key[0] in views.values()})
        z = np.column_stack([x @ beta for x, beta in zip(f.designs, coefs)])
        loss = np.logaddexp(0, (1 - 2 * f.y[:, None]) * z)
        for tag, d in views.items():
            summarize(f, loss, [d], tag=tag + "_" + d)
        summarize(f, loss, list(views.values()), tag=name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    groups = rh.load(root)
    s = rh.build(groups)
    loss = forecasts(s)
    print("dates intervals bins hits fixed own counts entry starts clicks")
    for days in (rh.DEV, rh.LATER):
        challenge(s, loss, days)
    roles(s, groups, loss)
    examples(s, loss)
    spent(root, s)


if __name__ == "__main__":
    main()
