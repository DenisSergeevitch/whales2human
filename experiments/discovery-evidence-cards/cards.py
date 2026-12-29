"""Review selected inputs versus whole-page citations in 48 discovery reports."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote

REV = "ce236fe4c1e452fd3934dddae167800487ef63b4"
INDEX = "2b5f759a5d00ba0a561afe183384e8219b93e6e813e12059f237fba990cb0bb8"
LEDGER = "715ccad85e0183be892ee0d82d287872624b1b97dae8b9cae47ebbcbd298c2ed"
REPORTS = "62a935b59778c99f0c11d47a09febef91e37cff5e4f48342ff64d4627279e133"
URL = f"https://github.com/DenisSergeevitch/whales2human/blob/{REV}/"
PAGE = re.compile(r"\]\((discoveries/[\w-]+\.md)(?:#[^)]*)?\)")
HEADING = re.compile(r"^#{2,3} (S[A-Z0-9-]+)(?: |$)")
REF = re.compile(r"\]\((?:\.\./)?SOURCES\.md#([^\s)]+)\)")
CARDS = Path(__file__).with_name("cards.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def snapshot(root):
    def read(path, expected=None):
        if root is not None:
            raw = (root / path).read_bytes()
        else:
            raw = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                           "cat-file", "blob", f"{REV}:{path}"])
        if expected:
            require(sha256(raw).hexdigest() == expected, f"Wrong version of {path}")
        return raw

    index = read("README.md", INDEX).decode().splitlines()
    start = index.index("## Discoveries so far") + 1
    stop = next(i for i in range(start, len(index)) if index[i].startswith("## How to join"))
    paths = [(i + 1, PAGE.search(index[i])[1]) for i in range(start, stop) if index[i].startswith("| [")]
    require(len(paths) == len(set(p for _, p in paths)) == 48, "Leading reports changed")
    reports = {p: read(p) for _, p in paths}
    manifest = "".join(sha256(b).hexdigest() + "  " + p + "\n" for p, b in reports.items())
    require(sha256(manifest.encode()).hexdigest() == REPORTS, "Page order or content mismatch")
    return paths, read("SOURCES.md", LEDGER).decode().splitlines(), {p: b.decode() for p, b in reports.items()}


def source_links(ledger):
    # Only headings reached here. Stop on unknown or ambiguous links in this snapshot.
    slugs = {}
    for line in ledger:
        m = HEADING.match(line)
        if m:
            slug = re.sub(r"[^\w -]", "", line.lstrip("# ").lower()).replace(" ", "-")
            slugs[slug] = None if slug in slugs else m[1]
    return slugs


def checked_cards(content, paths, ledger, reports, *, post_review=False):
    slugs = source_links(ledger)
    blocks = content.split("\n## ")[1:]
    require(len(blocks) == len(paths), "Missing or extra card")
    out = {}
    for i, (block, (line, path)) in enumerate(zip(blocks, paths, strict=True), 1):
        key = f"D{i:02}"
        lines = [s for s in block.splitlines() if s.strip()]
        require(len(lines) == 6 and lines[0].startswith(key + " · [")
                and lines[0].endswith(f"](../../{path})"), f"Wrong report for {key}")
        fields = {}
        for label, s in zip(("Inputs", "Grouping", "Caution", "Next check"), lines[2:], strict=True):
            prefix = f"- **{label}** "
            require(s.startswith(prefix) and s[len(prefix):].strip(), f"Missing {label} for {key}")
            fields[label] = s[len(prefix):]
        inputs = fields["Inputs"].split(" · ")
        if inputs[-1].startswith("[Use log]"):
            link = re.fullmatch(r"\[Use log\]\(" + re.escape(URL) + r"SOURCES.md#L(\d+)\)", inputs.pop())
            require(link and 0 < int(link[1]) <= len(ledger), f"Bad log URL for {key}")
            work = ledger[int(link[1])-1].split("|")
            require(len(work) >= 6 and path in work[3], f"Wrong work field for {key}")
        else:
            work = None
        require(inputs and inputs.pop() == f"[Summary]({URL}README.md#L{line})", f"Bad index for {key}")
        selected = set()
        for link in inputs:
            m = re.fullmatch(r"\[(S[A-Z0-9-]+)\]\(" + re.escape(URL) + r"SOURCES.md#L(\d+)\)", link)
            require(m and 0 < int(m[2]) <= len(ledger), f"Source link for {key}")
            heading = HEADING.match(ledger[int(m[2])-1])
            require(heading and heading[1] == m[1] and m[1] not in selected, f"Input mismatch for {key}")
            selected.add(m[1])
        require(selected, f"No selected data for {key}")
        linked = {slugs.get(unquote(x)) for x in REF.findall(reports[path])}
        require(None not in linked, f"Unresolved source anchor for {key}")
        if key == "D47":
            # The report identifies D46's ships. Only D46's use row names the ID.
            require(path == "discoveries/gulf-water.md"
                    and out["D46"]["report"] == "discoveries/whales-with-the-tide.md"
                    and "S3356A" in out["D46"]["selected"] and "S3356A" in selected
                    and work and "Three norths from passing ships" in work[4]
                    and "The ships are the same in both" in reports[path]
                    and "/pull/3356)" in reports[path], "Missing D47 ship evidence")
            # Apply the original same-page rule to every other input in both runs.
            selected.remove("S3356A")
        for source in selected - linked:
            require(work and f"[{source}]" in work[4], f"Missing use-log evidence for {key} {source}")
        if key == "D47" and post_review:
            selected.add("S3356A")
        out[key] = dict(report=path, claim=lines[1], grouping=fields["Grouping"],
                        caution=fields["Caution"], next_check=fields["Next check"],
                        selected=sorted(selected), linked=sorted(linked))
    return out


def compare(cards, drop=None):
    counts = Counter()
    pairs = []
    for a, b in combinations(cards, 2):
        hits = [sorted((set(cards[a][k]) & set(cards[b][k])) - {drop})
                for k in ("linked", "selected")]
        left, right = hits
        category = ("both" if right else "links_only") if left else ("selected_only" if right else "neither")
        counts[category] += 1
        if left or right:
            pairs.append(dict(a=a, b=b, linked=left, selected=right, category=category))
    return dict(counts=dict(counts), pairs=pairs)


def audit(cards):
    metrics = {}
    for key in ("linked", "selected"):
        freq = Counter(v for c in cards.values() for v in c[key])
        metrics[key] = dict(rows=sum(bool(c[key]) for c in cards.values()),
                            distinct=len(freq), assignments=sum(freq.values()), counts=freq)
    base = compare(cards)
    top, = [s for s, n in metrics["selected"]["counts"].items()
            if n == max(metrics["selected"]["counts"].values())]
    return dict(revision=REV, cards=len(cards), metrics=metrics, pairs=base["counts"],
                omitted_id=top, without_dominant_id=compare(cards, top)["counts"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory containing the pinned versions instead of Git")
    parser.add_argument("--show", choices=["summary", "cards", "pairs"], default="summary")
    parser.add_argument("--post-review", action="store_true",
                        help="Include the ship calibration S3356A for D47, added after review")
    args = parser.parse_args()
    try:
        cards = checked_cards(CARDS.read_text(encoding="utf-8"), *snapshot(args.snapshot),
                              post_review=args.post_review)
        result = {"cards": lambda: cards, "summary": lambda: audit(cards),
                  "pairs": lambda: compare(cards)["pairs"]}[args.show]()
        if args.show == "summary":
            result["input_rule"] = "D47 ship calibration included" if args.post_review else "original"
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
