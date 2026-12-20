"""Inspect the adjacent bouts without bridging gaps; export only derived locators."""

import csv
import sys
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from leadership import prior
from runs import MS, S, date, prepare, read, reason, screen, selected, starts, windows
from views import partition


def both(root, raw):
    with (Path(root) / "S19A/sw103a.csv").open(encoding="utf-8-sig", newline="") as f:
        info = dict(enumerate(csv.DictReader(f), 2))
    for k, j in [
        ("sw091b002_13101", "sw091a003_15105"),
        ("sw091b002_13142", "sw091a003_15145"),
        ("sw090a001_5869", "sw090b001_4418"),
    ]:
        v = raw[k]
        alt = raw[j]
        assert len(v) == len(alt)
        print("context", k, j, len(v))

        def focal(c):
            return int(float(info[c.row]["Focal"]))

        for z in [v, alt]:
            lead = ["".join(str(c.who) for c in z[i : i + 2]) for i in starts(z)]
            unpaired = set(range(len(z))) - {h for i in starts(z) for h in [i, i + 1]}
            print(
                " rows",
                z[0].row,
                z[-1].row,
                "seconds",
                round((z[-1].end - z[0].t) / S, 6),
                "pairs",
                lead,
                "unpaired",
                [z[i].row for i in sorted(unpaired)],
            )
        bad = [a.row for a, b in zip(v, alt) if len(a.gaps) != len(b.gaps)]
        first = [(b.t - a.t) / MS for a, b in zip(v, alt)]
        end = [(b.end - a.end) / MS for a, b in zip(v, alt)]
        print(
            "rank-aligned mismatch in length",
            bad,
            "nonreciprocal",
            [a.row for a, b in zip(v, alt) if focal(a) + focal(b) != 1],
            "same partition",
            partition(v, alt),
            "first/last offset spreads ms",
            round(max(first) - min(first), 3),
            round(max(end) - min(end), 3),
        )
    for a, b in [
        ("sw091b002_13101", "sw091b002_13142"),
        ("sw091a003_15105", "sw091a003_15145"),
    ]:
        print(
            "Do not bridge",
            a,
            b,
            "unmarked interval in s",
            round((raw[b][0].t - raw[a][-1].end) / S, 6),
        )


def main(root, dest):
    raw = read(root, "S19A")
    both(root, raw)
    seq, _ = prepare(raw, selected(raw))
    by = {(e.key, e.i): e for e in windows(seq, 999)}
    count = 0
    with Path(dest).open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "date",
                "rec",
                "first_csv_line",
                "roles_in_rec",
                "early",
                "previous_and_current_same_leads",
                "leaders",
                "stop",
                "switch",
                "followed_3",
                "status_at_3",
                "strictly_separate_3",
                "pulse_8",
            ]
        )
        for k, v in seq.items():
            for i in starts(v):
                c = v[i : i + 2]
                e = by.get((k, i))
                base = [
                    date(k[0]),
                    k[0],
                    c[0].row,
                    k[1],
                    int(c[1].t - c[0].t <= S // 2),
                ]
                if not e:
                    w.writerow(
                        [*base, "", "A", reason(v, i), "", 0, "unobserved", "", ""]
                    )
                else:
                    full = len(e.calls) >= 8
                    status = (
                        "held"
                        if e.held()
                        else "reversed"
                        if len(set(e.order[1:4])) > 1
                        else "unknown"
                    )
                    w.writerow(
                        [
                            *base,
                            prior(e, by),
                            e.order,
                            e.stop,
                            int(e.switch),
                            int(full),
                            status,
                            int(all(a.end < b.t for a, b in pairwise(e.calls[2:8])))
                            if full
                            else "",
                            screen(e.calls[:8]) if full else "",
                        ]
                    )
                count += 1
    print("openings", count, "observed transitions", len(by))


if __name__ == "__main__":
    main(*sys.argv[1:])
