"""Trace report citations. Separately compare two published AEON file lists."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

REV = "3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9"
LEDGER = "2134354c31f25b585e643df83ad977f4ab574323baad5f2a0c988e6bd59ac993"
INDEX = "2b5f759a5d00ba0a561afe183384e8219b93e6e813e12059f237fba990cb0bb8"
PAGES = "7752d824da42cb3c92851ff5039051348f125ea0464e6fd97e22f18b8f49bc27"
TABLES = "c36b54c4f1140c56d109ece7bd2da5bd2daad250284469ae41f83448672864e6"
SEASONS = (2022, 2023, 2024)
LISTS = {
    "slow-listeners": "4647af2fae44f05e04865f53831bd24008cd661a8fb8f6930593e328e3438468",
    "who": "f399f96954c86d62d7f71728cea728dd48584ae3e920355c3d2fdf554c542662",
}
ID = r"(?:S[A-Z0-9][A-Z0-9-]*|S-[A-Za-z0-9-]+|PR14|GAL-[A-Z0-9-]+)"
PAGE = re.compile(r"\]\((?:\./)?(discoveries/[\w-]+\.md)(?:#[^)]*)?\)")
PR = re.compile(r"https://github\.com/DenisSergeevitch/whales2human/pull/(\d+)\b")
CREDIT = re.compile(r"\]\((?:\.\./)?SOURCES\.md#([^\s)]+)\)")
LOCAL = re.compile(r"\]\((?:\.?/?SOURCES\.md)?#([^)]*)\)")
TOKEN = re.compile(r"(?<![\w-])" + ID + r"(?![\w-])")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def snapshot(root=None):
    def read(path, expected=None):
        if root is None:
            raw = subprocess.check_output(["git", "--no-lazy-fetch", "--no-replace-objects",
                                           "cat-file", "blob", f"{REV}:{path}"])
        else:
            raw = (root / path).read_bytes()
        if expected:
            require(sha256(raw).hexdigest() == expected, f"Check {path} at {REV}")
        return raw

    index = read("README.md", INDEX).decode("utf-8")
    table = index.split("## Discoveries so far")[1].split("## How to join")[0]
    paths = [PAGE.search(line)[1] for line in table.splitlines() if line.startswith("| [")]
    require(len(paths) == len(set(paths)) == 48, "Discovery list changed")
    pages = {path: read(path) for path in paths}
    manifest = "".join(sha256(raw).hexdigest() + "  " + path + "\n" for path, raw in pages.items())
    require(sha256(manifest.encode()).hexdigest() == PAGES, "Changed report bytes or page order")
    ledger = read("SOURCES.md", LEDGER).decode("utf-8").splitlines()
    lists = [read(f"experiments/{name}/sha256.csv", pin).decode("utf-8") for name, pin in LISTS.items()]
    tables = {}
    for year in SEASONS:
        for kind in ("bouts", "listeners", "peaks"):
            sub = "who" if kind == "peaks" else "slow-listeners"
            path = f"experiments/{sub}/{year}-{kind}.csv"
            tables[path] = read(path)
    pins = "".join(sha256(tables[p]).hexdigest() + "  " + p + "\n" for p in sorted(tables))
    require(sha256(pins.encode()).hexdigest() == TABLES, "Changed AEON table")
    return {p: data.decode("utf-8") for p, data in pages.items()}, ledger, lists, tables


def catalogue(lines):
    # All anchors reached by these reports and their Work rows are primary headings.
    anchors, ids = {}, set()
    for line in lines:
        m = re.match(r"^#{2,3} (" + ID + r")(?: |$)", line)
        if m:
            slug = re.sub(r"[^\w -]", "", line.lstrip("# ").lower()).replace(" ", "-")
            anchors[slug] = m[1]
            ids.add(m[1])
        elif (item := re.match(r"^- \*\*(GAL-[A-Z0-9-]+)\*\*", line)):
            ids.add(item[1])
    return anchors, ids


def references(pages, ledger):
    anchors, ids = catalogue(ledger)
    reports = {}
    for path, page in pages.items():
        direct = defaultdict(list)
        for line, text in enumerate(page.splitlines(), 1):
            for target in set(CREDIT.findall(text)):
                direct[anchors[unquote(target)]].append(line)
        reports[path] = dict(direct_lines=direct, work=[])
    first = ledger.index("## Use log") + 1
    for i, line in enumerate(ledger[first:], first + 1):
        if line.startswith("## "):
            break
        if not line.startswith("| "):
            continue
        _, _, owner, work, use, _ = re.split(r"(?<!\\)\|", line)
        paths = set(PAGE.findall(work)) & reports.keys()
        if not paths:
            continue
        pr = PR.search(owner)
        linked = {anchors[unquote(t)] for t in LOCAL.findall(use)}
        visible = re.sub(r"\]\([^)]*\)", "]", use)
        words = (set(TOKEN.findall(visible)) & ids) - linked
        for path in paths:
            reports[path]["work"].append(dict(line=i, pr=int(pr[1]) if pr else None,
                                               links=sorted(linked), tokens=sorted(words)))
    return reports


def project(reports, mode):
    by_id = defaultdict(set)
    for path, report in reports.items():
        ids = set(report["direct_lines"])
        for row in report["work"]:
            if mode in ("linked", "broad"):
                ids.update(row["links"])
            if mode == "broad":
                ids.update(row["tokens"])
        for sid in ids:
            by_id[sid].add(path)
    common = defaultdict(list)
    for sid, paths in sorted(by_id.items()):
        for pair in combinations(sorted(paths), 2):
            common[pair].append(sid)
    return dict(report_ids=sum(map(len, by_id.values())), ids=len(by_id),
                covered_reports=len(set().union(*by_id.values())), pairs=len(common),
                shared=[dict(reports=list(k), ids=v) for k, v in sorted(common.items())])


def manifest(text):
    rows, paths, digests = {}, set(), set()
    reader = csv.DictReader(StringIO(text))
    require(reader.fieldnames == ["recording", "file", "bytes", "sha256"], "Manifest columns")
    for line, row in enumerate(reader, 2):
        key, path, size, digest = (row[k] for k in reader.fieldnames)
        require(None not in row and all((key, path, size, digest)), "Incomplete row")
        require(key not in rows and path not in paths and digest not in digests, "Duplicate input")
        require(re.fullmatch(r"[a-f0-9]{64}", digest) and int(size) > 0, "Invalid size or SHA-256")
        require(Path(path).stem == key, "Path and recording disagree")
        unit, stamp = key.split(".")
        day = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").date().isoformat()
        rows[key] = dict(line=line, day=day, recorder=unit, fields=(path, size, digest))
        paths.add(path)
        digests.add(digest)
    return rows


def compare(a, b):
    common = a.keys() & b.keys()
    left_hashes = {r["fields"][-1] for r in a.values()}
    right_hashes = {r["fields"][-1] for r in b.values()}
    require({a[k]["fields"][-1] for k in common} == left_hashes & right_hashes,
            "Digest match under another name or conflicting metadata")
    require(all(a[k]["fields"] == b[k]["fields"] for k in common), "Conflicting shared rows")
    x, y = [{r["day"] for r in data.values()} for data in (a, b)]
    by_day = Counter(a[k]["day"] for k in common)
    return dict(files=[len(a), len(b)], days=[len(x), len(y)], common_days=len(x & y),
                common_files=len(common), union_files=len(a) + len(b) - len(common),
                days_with_common_files=len(by_day), shared_by_recorder=Counter(a[k]["recorder"] for k in common),
                matches_by_day=Counter(by_day.values()),
                manifest_lines=sorted([a[k]["line"], b[k]["line"]] for k in common))


def key_check(tables, first, second):
    # One key per recording regardless of how many times it appears within a table.
    def keys(path, listener=False):
        rows = csv.DictReader(StringIO(tables["experiments/" + path].decode("utf-8")))
        return {row["recording"] for row in rows if not listener or row["who"] == "listener"}

    bouts, peaks, listeners = set(), set(), set()
    counts = {}
    for year in SEASONS:
        b = keys(f"slow-listeners/{year}-bouts.csv")
        p = keys(f"who/{year}-peaks.csv")
        l = keys(f"slow-listeners/{year}-listeners.csv", True)
        require(l <= b and b.isdisjoint(bouts) and p.isdisjoint(peaks), "Check seasons and labels")
        bouts.update(b)
        peaks.update(p)
        listeners.update(l)
        counts[year] = dict(bouts=len(b), peaks=len(p), common=len(b & p),
                            with_listener_label=len(l & p), in_both_lists=len(b & p & second.keys()))
    require(bouts == first.keys() and second.keys() <= peaks, "List coverage changed")
    matched = bouts & peaks
    require(sum(d["common"] for d in counts.values()) == len(matched), "Season mismatch")
    return dict(by_season=counts, bout_keys=len(bouts), peak_keys=len(peaks), common_keys=len(matched),
                with_listener_label=len(matched & listeners),
                with_listener_label_in_both_lists=len(listeners & first.keys() & second.keys()),
                outside_second_list=len(matched - second.keys()))


def audit(root, details):
    pages, ledger, lists, tables = snapshot(root)
    reports = references(pages, ledger)
    modes = {k: project(reports, k) for k in ("direct", "linked", "broad")}
    a, b = map(manifest, lists)
    result = dict(revision=REV, reports=len(pages), possible_pairs=len(pages)*(len(pages)-1)//2,
                  views=modes, aeon=compare(a, b), table_keys=key_check(tables, a, b))
    if details:
        result["evidence"] = reports
    else:
        for row in modes.values():
            row.pop("shared")
        result["aeon"].pop("manifest_lines")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Pinned directory instead of local Git history")
    parser.add_argument("--details", action="store_true", help="Include shared IDs and evidence lines")
    opts = parser.parse_args()
    try:
        print(json.dumps(audit(opts.snapshot, opts.details), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
