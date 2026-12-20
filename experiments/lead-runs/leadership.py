"""A change from a sustained lead vs one pair. End of clip is not silence."""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runs import S, prepare, read, screen, selected, stats, windows


def prior(e, by):
    i = e.i
    k = 1
    while (e.key, i - 2) in by:
        prev = by[e.key, i - 2]
        if prev.switch:
            break
        i -= 2
        k += 1
    return k


def show(w):
    by = {(x.key, x.i): x for x in w}
    cases = [x for x in w if x.switch]
    for steps in (1, 2, 3):
        for name, test in [
            ("all", lambda x: True),
            ("two roles", lambda x: x.key[1] == 2),
        ]:
            v = [x for x in cases if prior(x, by) >= steps and test(x)]
            good = [e for e in v if e.held()]
            print(
                "start A x",
                steps,
                name,
                stats(v),
                "also strictly disjoint B,A,B,A,B,A",
                sum(
                    all(a.end < b.t for a, b in zip(x.calls[2:7], x.calls[3:8]))
                    for x in good
                ),
                "stable pulse",
                sum(screen(x.calls[:8]) is True for x in good),
            )
            if name == "all" and steps > 1:
                print("episodes", [(e.loc, prior(e, by), e.order) for e in good])
    for n in [True, False]:
        all0 = [x for x in w if x.switch == n]
        print(
            "switch",
            n,
            "visible 3 in a row",
            sum(e.held() for e in all0),
            "of",
            len(all0),
        )
        print(
            "timing wins and losses",
            dict(
                Counter(
                    (
                        "complete" if len(x.calls) >= 8 else "short",
                        "won"
                        if x.held()
                        else ("lost" if len(set(x.order[1:4])) > 1 else "unknown"),
                    )
                    for x in all0
                )
            ),
        )
    for e in cases:
        if not e.held(7):
            continue
        n = next(
            (i for i, who in enumerate(e.order[1:]) if who != "B"), len(e.order) - 1
        )
        v = e.calls[: 2 * (n + 1)]
        print(
            "long",
            e.loc,
            "earlier",
            prior(e, by),
            "leaders",
            e.order,
            "first to last",
            round((v[-1].t - v[0].t) / S, 4),
            "end",
            v[-1].row,
            "pulses by onset",
            [None if a.ipi is None else round(a.ipi / 1e6, 3) for a in v],
            "IPI 8",
            screen(v[:8]),
            "full",
            screen(v),
            "fully clear wins",
            sum(a.end < b.t for a, b in zip(v[2::2], v[3::2])),
        )


def main(root):
    raw = read(root, "S19A")
    tags = selected(raw)
    for split in [False, True]:
        seq, _ = prepare(raw, tags, split=split)
        print("SPLIT", split)
        show(windows(seq, 999))
    for rec, i in [("sw091b002_13142", 2754), ("sw091a003_15145", 2684)]:
        # Removing one mark can never create valid evidence for the exact 16 calls.
        # Report shorter required prefix and longest remaining change in that REC.
        v = raw[rec]
        print(
            "before",
            rec,
            "row,relative to opening,source",
            [
                (c.row, round((c.t - v[-16].t) / S, 4), int(c.who == v[-16].who))
                for c in v[:-16]
            ],
        )
        res = Counter()
        for c in v:
            z = tuple(q for q in v if q.row != c.row)
            w = windows(prepare({rec: z})[0], 999)
            e = [q for q in w if q.calls[0].row == i and q.switch]
            res[
                (
                    c.row < i,
                    any(t.held() for t in e),
                    any(t.held(8) for t in w if t.switch),
                )
            ] += 1
        print("deletion before, original start holds 3, any holds 7", dict(res))


if __name__ == "__main__":
    main(sys.argv[1])
