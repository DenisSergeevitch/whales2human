"""Enumerate Dominica date partitions that keep listed repeat wearers together."""
import argparse
import csv
from datetime import date
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess

REV = "3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9"
HASHES = {
    "SOURCES.md": "2134354c31f25b585e643df83ad977f4ab574323baad5f2a0c988e6bd59ac993",
    "tools/coda-pairs.md": "e82254b4ee779bdbd005c117bb0553b7583ee23bed2540d8b80488c4e0b1c96c",
    "tools/encounters.csv": "16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21",
    "discoveries/dive-equal-date.md": "4dc2803a5cdc16acad1ac09d1b2ddb4ec57220447bb859aa24bc63cb50ce4769",
    "discoveries/dive.md": "7bf9b2d74933eba548fa1de771dcd0c9164a2ae364afddfcaafd329f2047ee68",
    "experiments/launch-files.txt": "c438f1434c0b3d035997169df531ba483478d057cc754991326207f638165340",
    "experiments/inputs.sha256": "8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e",
    "experiments/cause-logged-listener/plan.md": "be0316476071a67836d45bbf53b15f41073ecf8513a7d692d69e68f268762db8",
    "experiments/companion-coda-depth/plan.md": "513c3bdd164415389ab0b8ea4a11b57f5bb13985fdc4465487f169fa10915c28",
    "experiments/paired-effort/plan.md": "bbb54af666f59b686e02631dcfda084c7b5c0a063ca437a6f6dd16474c2a4671",
    "experiments/silent-companion/plan.md": "fc2925a4c7ea8ce9c242317721a3ec2a43b31d1d3b6834a2e40edfccdd99781a",
    "experiments/w02-later-plan.md": "c3a05926cc406c30ebd7e6f6797e84711042f3f051d349c0bcd1f55a84b1a6d0",
    "experiments/w02-whale-plan.md": "bf79b97c478a722971f50d7927744d17ea0c06acfee94b22d25a641980e3615c",
}
SCOPE = ("register", "w02_development", "w02_planned", "pairs")
PLANS = ("companion-coda-depth", "cause-logged-listener", "silent-companion", "paired-effort")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def snapshot(root=None):
    """Read only the listed metadata. Never substitute the current branch."""
    files = {}
    for path, digest in HASHES.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-lazy-fetch", "--no-replace-objects",
                                            "cat-file", "blob", f"{REV}:{path}"])
        else:
            data = (root / path).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {path} from {REV}")
        files[path] = data.decode("utf-8")
    return files


def register(files):
    """Resolve source aliases to deployment days, checking the sensor filenames."""
    views = {source: set() for source in ("S01", "S19A", "S06")}
    dates, uses = {}, {}
    for row in csv.DictReader(files["tools/encounters.csv"].splitlines()):
        for token in row["views"].split():
            source, tag = token.split(":")
            if source not in views:
                continue
            key = tag[:3]
            require(row["encounter"] == "dm" + key and tag not in views[source], token)
            require(dates.setdefault(key, row["date"]) == row["date"], "Date conflict")
            uses[key] = row["uses"].split()
            views[source].add(tag)
    require(len(set(dates.values())) == len(dates), "Multiple keys on one date")
    sensors = {}
    for line in files["experiments/inputs.sha256"].splitlines():
        _, path = line.split()
        if path.startswith("S06/"):
            match = re.fullmatch(r"S06/sw(\d\d)_(\d{3}[a-z])prh\d+\.mat", path)
            require(match and match[2] not in sensors.values(), path)
            day = date.fromisoformat(dates[match[2][:3]])
            require(day.strftime("%y%j") == match[1] + match[2][:3], path)
            sensors[path] = match[2]
    require(views["S01"] < views["S19A"] < views["S06"] == set(sensors.values()), "View mismatch")
    return dates, uses, views, sensors


def tags(text):
    return set(re.findall(r"\bsw(\d{3}[a-z])\b", text))


def line_with(text, marker):
    lines = [line for line in text.splitlines() if marker in line]
    require(len(lines) == 1, f"Expected one metadata line for {marker}")
    return lines[0]


def wearers(files):
    line = line_with(files["SOURCES.md"], "](#s19a-retagged-deployment) wearers |")
    names = {name: tags(group) for name, group in re.findall(r"(\w+) \(\d+\) on ([^;.]+)", line)}
    require(len(names) == 5 and sum(map(len, names.values())) == len(set.union(*names.values())),
            "Check repeat-wearer list")
    require("sw103a is `UNID`" in line and all("103a" not in worn for worn in names.values()),
            "Check unknown identity")
    whale = files["experiments/w02-whale-plan.md"]
    require(tags(line_with(whale, "FORK wore")) == names["FORK"] ==
            tags(line_with(files["discoveries/dive.md"], "FORK wore")), "FORK mismatch")
    require(tags(line_with(whale, "include TBB")) == names["TBB"], "TBB mismatch")
    return names


def pair_roster(files, dates):
    """Extract each plan's primary roster without adding any post hoc pairs."""
    cover = {key: set(letters.split("/")) for key, letters in re.findall(
        r"^\| `sw(\d{3})([abc/]+)`,", files["tools/coda-pairs.md"], re.M)}
    rosters = []
    for slug in PLANS:
        plan = files[f"experiments/{slug}/plan.md"]
        if slug == "cause-logged-listener":
            rows = [(day, prefix + a, prefix + b)
                    for prefix, a, b, day in re.findall(
                        r"(sw\d\d_\d{3})([a-z])/([a-z]) (\d{4}-\d\d-\d\d)", plan)]
        else:
            rows = re.findall(r"^\| (\d{4}-\d\d-\d\d) \| (sw\w+) \| (sw\w+) \|", plan, re.M)
        roster = set()
        for day, a, b in rows:
            key = a[5:8]
            prefix = f"sw{day[2:4]}_{key}"
            require(day == dates[key] and a[:-1] == b[:-1] == prefix and a != b
                    and {a[-1], b[-1]} <= cover[key], f"Pair mismatch in {slug}")
            roster.add((a[5:], b[5:]))
        require(len(rows) == len(roster) == 4 and "S19A" in plan and "S06" in plan, slug)
        rosters.append(roster)
    require(all(r == rosters[0] for r in rosters), "Plans disagree")
    return rosters[0]


def inventory(files):
    dates, uses, views, sensors = register(files)
    names = wearers(files)
    dev = {sensors[p] for p in files["experiments/launch-files.txt"].splitlines() if p.startswith("S06/")}
    plan = files["experiments/w02-later-plan.md"]
    later = tags(line_with(plan, "for every later-date tag"))
    extra = tags(line_with(plan, "is in S19A but not in the S01 dialogue"))
    dev_days = {t[:3] for t in dev}
    require(dev_days == {key for key in uses if "W02" in uses[key]}, "Development roster")
    require({t[:3] for t in later} == {key for key in uses if "F04" in uses[key]}, "Later roster")
    require(extra == {"103a"} and dev | later <= views["S01"], "W02 source mismatch")
    reported = re.findall(r"^\| (\d{4}-\d\d-\d\d) \|", files["discoveries/dive-equal-date.md"], re.M)
    require(sorted(reported) == sorted(dates[k] for k in dev_days), "Development dates")
    pairs = {tag for pair in pair_roster(files, dates) for tag in pair}
    require(pairs | extra | set.union(*names.values()) <= views["S19A"], "Unregistered tag")
    scopes = dict(register=views["S06"], w02_development=dev, w02_planned=dev | later | extra, pairs=pairs)
    return dates, names, scopes


def sensitivity(days, dates, assignments):
    """Post hoc restrictions, each applied separately to the original assignments."""
    year = {d: date.fromisoformat(dates[d]).year for d in days}
    after, whole = [], []
    for side in assignments:
        # Both lists are sorted by recording date. Only a strict suffix qualifies.
        if side == days[-len(side):]:
            after.append(days[-len(side) - 1])
        right = {year[d] for d in side}
        if right.isdisjoint(year[d] for d in days if d not in side):
            whole.append(sorted(right))
    return dict(chronological=dict(possible=len(days) - 1, preserving=len(after),
                                   cut_after=sorted(after, key=dates.get)),
                whole_years=dict(possible=2**len(set(year.values())) - 2, preserving=len(whole),
                                 second_side_years=sorted(whole)))


def partitions(tags_in_scope, names, dates):
    """Merge dates through wearers, then check every assignment directly by tag."""
    days = sorted({tag[:3] for tag in tags_in_scope}, key=dates.__getitem__)
    blocks = [{key} for key in days]
    for worn in names.values():
        touched = {t[:3] for t in worn & tags_in_scope}
        if len(touched) > 1:
            linked = [block for block in blocks if block & touched]
            blocks = [block for block in blocks if not block & touched] + [set.union(*linked)]
    blocks = sorted((sorted(b, key=dates.get) for b in blocks), key=lambda b: dates[b[0]])
    assignments = []
    for size in range(1, len(days)):
        for held in combinations(days, size):
            right = {tag for tag in tags_in_scope if tag[:3] in held}
            left = tags_in_scope - right
            direct = not any(worn & right and worn & left for worn in names.values())
            intact = all(set(block).isdisjoint(held) or set(block).issubset(held) for block in blocks)
            require(direct == intact, "Direct wearer check disagrees with blocks")
            if direct:
                assignments.append(list(held))
    require(len(assignments) == 2**len(blocks) - 2, "Unexpected partition count")
    return dict(deployments=len(tags_in_scope), dates=len(days), blocks=blocks,
                possible=2**len(days)-2, preserving=len(assignments), second_sides=assignments,
                posthoc=sensitivity(days, dates, assignments))


def audit(files, listing=None):
    dates, names, scopes = inventory(files)
    result = dict(revision=REV, date_keys=dates, scopes={})
    for scope, included in scopes.items():
        group = partitions(included, names, dates)
        if scope != listing:
            group.pop("second_sides")
        result["scopes"][scope] = group
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory containing the pinned files instead of Git")
    parser.add_argument("--list", choices=SCOPE, help="Include every allowed second side for this scope")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(snapshot(args.snapshot), args.list), indent=2))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
