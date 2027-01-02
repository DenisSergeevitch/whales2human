"""Screen a proposed split against an offline project register. Python 3.11+."""
import argparse
from collections import defaultdict, deque
import csv
from datetime import date
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent.parent
REV = "ce236fe4c1e452fd3934dddae167800487ef63b4"
REGISTER = "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21"
WEARER_ROW = "8df1e8a3258eec1fb3aec1014a202ca35678d350c7af1f5597f217e5ffaaba57"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ROLES = ("discovery", "train", "tuning", "test", "control")
EXIT = {"NO_KNOWN_CONFLICT": 0, "BLOCK": 1, "REVIEW": 3}
KEY = re.compile(r"[A-Za-z0-9_-]+:[A-Za-z0-9_.-]+")
TAG = re.compile(r"(?:S01|S19A|S06):([0-9]{3}[a-z])")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def catalog(root, live=False):
    """Check the register and the one relevant ledger line before resolving names."""
    data = (root / "tools/encounters.csv").read_bytes().replace(b"\r\n", b"\n")
    digest = sha256(data).hexdigest()
    require(live or digest == REGISTER, "register changed, review the diff before using --live")
    lines = (root / "SOURCES.md").read_text(encoding="utf-8").splitlines()
    rows = [s for s in lines if "](#s19a-retagged-deployment) wearers |" in s]
    require(len(rows) == 1 and sha256(rows[0].encode()).hexdigest() == WEARER_ROW,
            "wearer record changed, audit the identity links before updating")
    by_name = {name: re.findall(r"\bsw(\d{3}[a-z])\b", tags)
               for name, tags in re.findall(r"(\w+) \(\d+\) on ([^;.]+)", rows[0])}
    names = {tag: name for name, tags in by_name.items() for tag in tags}
    require(len(by_name) == 5 and len(names) == 12 and "103a" not in names, "wearer links")

    views, groups, days, states = {}, set(), {}, {}
    reader = csv.DictReader(data.decode("utf-8").splitlines(), strict=True)
    require(reader.fieldnames == ["date", "encounter", "state", "owner", "views", "uses"],
            "register header")
    for r in reader:
        require(None not in r and None not in r.values(), "register width")
        day, group, state = r["date"], r["encounter"], r["state"]
        require(date.fromisoformat(day).isoformat() == day and group.strip() and group not in groups,
                "noncanonical date or invalid group")
        require(state in {"development", "spent", "reserved"} and
                (state == "reserved") == bool(r["owner"].strip()), "state or owner")
        require(r["uses"].strip() and r["views"].strip(), "empty uses or views")
        require(states.setdefault(day, state) == state, "inconsistent states on one date")
        groups.add(group)
        for key in r["views"].split():
            require(KEY.fullmatch(key) and key not in views, "invalid or repeated register key")
            match = TAG.fullmatch(key)
            tag = match[1] if match else None
            if tag:
                require(days.setdefault(tag, day) == day and
                        int(tag[:3]) == int(date.fromisoformat(day).strftime("%j")),
                        "conflicting dates for a deployment")
            views[key] = (day, tag, state, r["uses"])
    require(views and all("S19A:" + tag in views for tag in names), "missing wearer tags")

    # Build components before selecting a single row of the proposed split.
    graph = defaultdict(list)
    for name, tags in sorted(by_name.items()):
        for a, b in combinations(sorted({days[t] for t in tags}), 2):
            graph[a].append((name, b))
            graph[b].append((name, a))
    return views, names, graph, digest


def focal_names(path, ledger):
    """Local display labels only. Never expand the graph or the decision rules."""
    data = path.read_bytes()
    require(sha256(data).hexdigest() == S19A, "S19A checksum mismatch")
    rows = csv.DictReader(StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
    require(rows.fieldnames and all(rows.fieldnames.count(k) == 1
            for k in ("Tag", "Focal", "Name")), "S19A header")
    labels = {}
    for row in rows:
        require(None not in row and None not in row.values(), "S19A row width")
        if row["Focal"] != "1.0":
            continue
        tag = re.fullmatch(r"sw([0-9]{3}[a-z])", row["Tag"])
        name = row["Name"].strip()
        require(tag and name and labels.setdefault(tag[1], name) == name,
                "missing or conflicting S19A name")
    require(labels.pop("103a", None) == "UNID" and "133b" not in labels
            and len(labels) == 21 and len(set(labels.values())) == 14
            and "UNID" not in labels.values() and ledger.items() <= labels.items(),
            "S19A roster differs from the checked release or ledger")
    return labels


def path_between(graph, a, b):
    queue = deque([(a, [a])])
    seen = {a}
    while queue:
        node, path = queue.popleft()
        if node == b:
            return path
        for name, other in graph.get(node, []):
            if other not in seen:
                seen.add(other)
                queue.append((other, path + [name, other]))
    return []


def unique_keys(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON field")
    return obj


def validate(doc):
    require(isinstance(doc, dict) and set(doc) == {"claim", "control_use", *ROLES},
            "expected claim, control_use and five roles")
    require(doc["claim"] in ("different_date", "new_wearer", "unseen"), "invalid claim")
    for role in ROLES:
        keys = doc[role]
        require(isinstance(keys, list) and all(isinstance(k, str) and KEY.fullmatch(k) for k in keys),
                f"{role} must be an array of source:view keys")
        require(len(keys) == len(set(keys)), f"duplicate entry in {role}")
    uses = ("matched", "selection") if doc["control"] else ("none",)
    require(doc["control_use"] in uses, "control_use disagrees with control list")
    require(doc["test"] and (doc["claim"] == "unseen" or doc["train"] or doc["discovery"]
                             or doc["tuning"] or doc["control_use"] == "selection"),
            "need a test set and, for comparisons, a separate selection set")


def screen(doc, inventory, labels=None):
    validate(doc)
    views, names, graph, digest = inventory
    claim = doc["claim"]
    sides = {r: r for r in ROLES}
    sides["control"] = "test" if doc["control_use"] == "matched" else "tuning"
    findings, declared, known = [], [], []
    seen = {}

    def flag(level, code, *positions, **details):
        findings.append(dict(level=level, code=code, positions=positions, **details))

    for role in ROLES:
        side = sides[role]
        for idx, key in enumerate(doc[role]):
            pos = f"{role}[{idx}]"
            if key not in views:
                flag("review", "UNLISTED_VIEW", pos)
                first, before = seen.setdefault(key, (pos, side))
                if before != side:
                    flag("block", "REPEATED_UNLISTED_VIEW", first, pos)
                continue
            day, tag, state, uses = views[key]
            label = names.get(tag)
            origin = "ledger" if label else None
            if not label and labels and tag and "S19A:" + tag in views:
                label = labels.get(tag)
                origin = "S19A_Focal" if label else None
            declared.append(dict(position=pos, partition=side, date=day, state=state,
                                 uses=uses, wearer_name=label, name_source=origin))
            # The frozen repeat list alone supplies identities for decisions.
            known.append((role, pos, key, day, tag, names.get(tag)))
            if state == "reserved":
                flag("review" if side == "test" else "block", "RESERVED", pos)
            elif side != "test" and state == "spent":
                flag("block", "SPENT_FOR_SELECTION", pos)
            elif side == "test" and claim == "unseen":
                flag("block", "PRIOR_USE", pos)
            if claim == "new_wearer" and tag not in names:
                if tag == "103a":
                    status = "UNID"
                elif not tag or "S19A:" + tag not in views:
                    status = "NO_WEARER_MAP"
                else:
                    status = "NO_REPEAT_LISTED"
                flag("review", "IDENTITY_UNVERIFIED", pos, status=status)

    for (r, p, k, a, x, u), (s, q, other, b, y, v) in combinations(known, 2):
        if sides[r] == sides[s]:
            if r != s and a == b:
                flag("review", "CHECK_CONTROL_WINDOWS", p, q)
            elif a == b:
                flag("note", "SHARED_DATE_WITHIN_PARTITION", p, q)
            continue
        if a == b:
            code = "SAME_VIEW" if k == other else "SAME_DEPLOYMENT" if x and x == y else "SAME_DATE"
            flag("block", code, p, q)
            continue
        path = path_between(graph, a, b)
        if path:
            if u and u == v:
                code, path = "SAME_WEARER", [a, u, b]
            else:
                code = "LINKED_DATES" if len(path) == 3 else "TRANSITIVE_LINK"
            flag("block" if claim == "new_wearer" else "note", code, p, q, path=path)

    levels = {item["level"] for item in findings}
    decision = "BLOCK" if "block" in levels else "REVIEW" if "review" in levels else "NO_KNOWN_CONFLICT"
    return dict(screen=decision, claim=claim, registry_sha256=digest, wearer_revision=REV,
                matched_views=declared, findings=findings,
                scope="Declared views only. No access, reservation or independence granted.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proposal", type=Path)
    parser.add_argument("--s19a", type=Path, help="local pinned S19A CSV for display names only")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--snapshot", type=Path, help="checkout containing pinned metadata")
    group.add_argument("--live", type=Path, help="allow a reviewed register update in this checkout")
    args = parser.parse_args()
    try:
        doc = json.loads(args.proposal.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
        inventory = catalog(args.live or args.snapshot or ROOT, live=args.live is not None)
        labels = focal_names(args.s19a, inventory[1]) if args.s19a else None
        result = screen(doc, inventory, labels)
    except (ValueError, OSError, csv.Error, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return EXIT[result["screen"]]


if __name__ == "__main__":
    raise SystemExit(main())
