"""Offline design for a later, authorized two-reader audit. Does not obtain audio."""

import csv
import json
import secrets
import sys
from argparse import ArgumentParser
from pathlib import Path
import os
from tempfile import TemporaryDirectory
from collections import defaultdict

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import cost, combine
from audit_windows import achievable
from protect import inputs, SCHEMES
from tags import days, US

LABELS = {
    "terminal": ("exit-private", "exit", "35", 55),
    "local": ("selected-private", "protection", "130", 229),
}
FIELDS = ["id", "direct_wearer_within_1s"]


def study(root, which):
    file, summary, k, n = LABELS[which]
    index = json.loads((root / (file + ".json")).read_text())["cautious"][k]
    stats = json.loads((root / (summary + ".json")).read_text())["cautious"]["cases"][k]
    tags = {a.name: a for _, _, _, g in days(root) for a in g}
    records = [v for p in json.loads((root / "events/base-private.json").read_text()) for v in p]
    if which == "terminal":
        targets = json.loads((root / "departure-private.json").read_text())
        for r in records:
            r["targets"] = [4 * US * s for s in targets[r["A"]]["terminal10"]]
    groups = {}
    eligible = set()
    for r in records:
        name, x, slots, length = inputs(r, tags, SCHEMES["cautious"])
        groups[name] = (x, slots, length)
        for i in index[name]:
            eligible.add((name, i, x[i] - US))
    assert len(eligible) == stats["verify"] and sum(len(row[1]) for row in groups.values()) == n
    return groups, eligible, n, stats


def write_form(p, ids, status=None):
    with p.open("x", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(FIELDS)
        order = list(ids)
        secrets.SystemRandom().shuffle(order)
        w.writerows((i, "" if status is None else status[i]) for i in order)


def date_losses(groups, marks):
    """Drop every confirmation on both directions of a date. Never drop its outcomes."""
    protected = defaultdict(int)
    for tag, (x, slots, length) in groups.items():
        keep = sorted(x[i] for name, i, _ in marks if name == tag)
        protected[tag[:-1]] += len(slots) - achievable(keep, slots, length)
    total = sum(protected.values())
    return {day: total - n for day, n in protected.items()}


def create(root, kind, dst):
    # The key contains individual detection times. Never put it beneath a checkout.
    dst = dst.resolve()
    if any((parent / ".git").exists() for parent in dst.parents) or dst.is_relative_to(
        Path(__file__).resolve().parent
    ):
        raise ValueError("review material must stay outside the checkout")
    groups, eligible, n, summary = study(root, kind)
    if kind == "terminal":
        remaining = date_losses(groups, eligible)
        if len(remaining) != 7 or min(remaining.values()) <= n // 2:
            raise ValueError("terminal list does not tolerate date loss. Replay into a new folder")
    dst.mkdir(mode=0o700, exist_ok=False)
    key = {secrets.token_hex(12): list(t) for t in eligible}
    if len(key) != len(eligible):
        raise ValueError("ID collision")
    (dst / "coordinator-private.json").write_text(json.dumps({"kind": kind, "index": key}) + "\n")
    write_form(dst / "first.csv", key)
    write_form(dst / "second.csv", key)
    print("Blank forms", len(key), "adversarial exclusions tolerated", summary["can_fail"])
    return key


def enter(p, ids):
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f)
        if next(r, None) != FIELDS:
            raise ValueError("wrong form schema")
        options = {}
        for row in r:
            if len(row) != 2:
                raise ValueError("wrong columns")
            k, v = row
            if k not in ids or k in options or v not in ("", "yes", "no", "unsure"):
                raise ValueError("missing, duplicate, foreign ID or invalid verdict")
            options[k] = v
    if set(options) != set(ids):
        raise ValueError("expected every ID once. Blank cell is allowed")
    return {k for k in ids if options[k] == "yes"}


def score(root, keyfile, first, second):
    if first.samefile(second):
        raise ValueError("provide two separate review forms")
    request = json.loads(keyfile.read_text())
    index = request["index"]
    groups, required, n, summary = study(root, request["kind"])
    if len(index) != len(required) or set(map(tuple, index.values())) != required:
        raise ValueError("audit list does not match the case")
    keep = enter(first, index.keys()) & enter(second, index.keys())
    selected = defaultdict(list)
    for k in keep:
        name, i, t = index[k]
        selected[name].append(i)
    possible = 0
    for name, (x, slots, length) in groups.items():
        points = [x[i] for i in sorted(selected[name])]
        possible += achievable(points, slots, length)
    return dict(
        scope=request["kind"],
        labels=n,
        selected=len(index),
        agreed=len(keep),
        possible_upper=possible,
        blocked=n - possible,
        fewer_than_half=(2 * possible < n),
    )


def exercise(root, kind):
    # Verify the exact worst-case tolerance on a disposable simulated form.
    with TemporaryDirectory() as tmp:
        dest = Path(tmp) / "exercise"
        key = create(root, kind, dest)
        secret = dest / "coordinator-private.json"
        first, second = dest / "first.csv", dest / "second.csv"
        assert score(root, secret, first, second)["agreed"] == 0
        groups, required, n, stats = study(root, kind)
        table = []
        for name, (x, slots, L) in groups.items():
            points = sorted((i, k) for k, (tag, i, _) in key.items() if name == tag)
            opts = cost([x[i] for i, k in points], slots, L)
            table.append([(c, [points[j][1] for j in gone]) for c, gone in opts])
        price, counts = combine([[v for v, z in row] for row in table])[(n + 1) // 2]
        bad = [k for row, i in zip(table, counts) for k in row[i][1]]
        assert len(bad) == price == stats["can_fail"] + 1
        f = dest / "synthetic-first.csv"
        write_form(f, key, {k: "yes" for k in key})
        for miss in (0, price - 1, price):
            z = dest / f"synthetic-{miss}.csv"
            write_form(z, key, {k: "yes" if k not in bad[:miss] else "unsure" for k in key})
            v = score(root, secret, f, z)
            assert v["agreed"] == len(key) - miss
            assert v["fewer_than_half"] == (miss < price)
            print("SIMULATED judgments only", miss, v)
        if kind == "terminal":
            for day, remaining in sorted(date_losses(groups, required).items()):
                lost = dest / f"synthetic-{day}.csv"
                write_form(
                    lost,
                    key,
                    {i: "" if tag[:-1] == day else "yes" for i, (tag, _, _) in key.items()},
                )
                v = score(root, secret, f, lost)
                assert v["labels"] == 55 and v["blocked"] == remaining >= 28
                assert v["possible_upper"] == 55 - remaining and v["fewer_than_half"]
                print("SIMULATED loss of all confirmations", day, v)
        try:
            score(root, secret, f, f)
            raise AssertionError("same file accepted")
        except ValueError:
            pass


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    os.umask(0o077)
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("raw", type=Path, help="private output of replay.py")
    sub = cli.add_subparsers(required=True, dest="op")
    setup = sub.add_parser("prepare")
    setup.add_argument("case", choices=list(LABELS))
    setup.add_argument("folder", type=Path)
    grading = sub.add_parser("score")
    for p in ("key", "first", "second"):
        grading.add_argument(p, type=Path)
    sub.add_parser("simulate")
    opt = cli.parse_args()
    if opt.op == "prepare":
        create(opt.raw, opt.case, opt.folder)
    elif opt.op == "score":
        print(json.dumps(score(opt.raw, opt.key, opt.first, opt.second)))
    else:
        for name in LABELS:
            exercise(opt.raw, name)
