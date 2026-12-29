"""Index public credit and use-log mentions. No recording or network access."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote

REPO_PR = re.compile(r"https://github\.com/DenisSergeevitch/whales2human/pull/(\d+)\b")
SOURCE = re.compile(r"S(?:[A-Z0-9]+(?:-[A-Z0-9]+)*|-[A-Za-z0-9-]+)|PR14|GAL-[A-Z0-9-]+")
TOKEN = re.compile(r"(?<![\w-])(?:" + SOURCE.pattern + r")(?![\w-])")
LOCAL = re.compile(r"\]\((?:\.?/?SOURCES\.md)?#([^)]*)\)")
DOI = re.compile(r"\]\(https://doi\.org/(10\.[^\s)]+)\)")
EXTRA = re.compile(r"^(\d{4}-\d\d-\d\d) · (@[^·]+ · \[.*?\]\(.*?\)) · (.*)")
LEGACY = {"s28v-eastern-caribbean-codas": "S28V",
          "s-azores-echo-foraging-clicks-and-potential-prey-traces": "S-AZORES-ECHO"}
HEADER = "| Date | Owner and PR | Work | Sources and use |"


def catalog(lines):
    sources, anchors, sections = {}, {}, set()
    dois = defaultdict(lambda: defaultdict(list))
    section = active = None
    for n, line in enumerate(lines, 1):
        heading = re.fullmatch(r"(##|###) (.+)", line)
        item = section == "t-686-context-sources" and re.match(r"^- \*\*(GAL-[A-Z0-9-]+)\*\*", line)
        alias = re.fullmatch(r'<a id="([^"]+)"></a>', line)
        if alias:
            key = alias[1]
            if key not in LEGACY or key in anchors or key in sections:
                raise ValueError(f"unclassified or duplicate alias on line {n}")
            anchors[key] = LEGACY[key]
            continue
        if heading:
            depth, label = heading.groups()
            section = re.sub(r"[^\w -]", "", label.lower()).replace(" ", "-")
            if section in sections or section in anchors:
                raise ValueError(f"ambiguous heading on line {n}")
            sections.add(section)
            sid, _, title = label.partition(" ")
            if depth == "##":
                active = sid if SOURCE.fullmatch(sid) else None
                if not active and sid not in {"Use", "Which", "Adding", "T-686", "T-958"}:
                    raise ValueError(f"unclassified heading on line {n}")
            if not SOURCE.fullmatch(sid):
                if active:
                    anchors[section] = active
                continue
            anchors[section] = sid
            active = sid
        elif item:
            sid, title = item[1], "T-686 context sources"
            active = sid
        if active:
            for doi in DOI.findall(line):
                dois[doi][active].append(n)
        if not (heading or item):
            continue
        if sid in sources:
            if sid != "S28V" or section != "s28v-caribbean-codas":
                raise ValueError(f"duplicate ID on line {n}")
            continue
        sources[sid] = dict(source_id=sid, title=title or sid, anchor=section, line=n,
                            kind="heading" if heading else "item", aliases=[])
    for key, sid in anchors.items():
        if sid not in sources:
            raise ValueError(f"unresolved alias {key}")
        if key != sources[sid]["anchor"]:
            sources[sid]["aliases"].append(key)
    if not sources:
        raise ValueError("missing source credits")
    return sources, anchors, sections, dois


def rows(lines):
    start = lines.index("## Use log") + 1
    end = next((n for n, line in enumerate(lines, 1) if n > start and line.startswith("## ")),
               len(lines) + 1)
    if lines[start:end - 1].count(HEADER) != 1:
        raise ValueError("missing or changed use-log header")
    for n, line in enumerate(lines, 1):
        if start < n < end and line.startswith("|"):
            if line == HEADER or line.startswith("| ---"):
                continue
            cols = re.split(r"(?<!\\)\|", line)
            if len(cols) != 6 or cols[-1].strip():
                raise ValueError(f"invalid use log on line {n}")
            stamp, owner, work, use = (x.strip() for x in cols[1:-1])
            yield n, "table", stamp, owner, work, use
        elif match := EXTRA.match(line):
            stamp, owner, use = match.groups()
            yield n, "dated_note", stamp, owner, "", use
        elif start < n < end and REPO_PR.search(line):
            yield n, "supplement", None, line, "", line
        elif start < n < end and line.strip() and not line.startswith("For a new entry"):
            raise ValueError(f"unclassified use log text on line {n}")


def visible(cell):
    return re.sub(r"\]\([^)]*\)", "]", cell)


def inventory(raw):
    lines = raw.decode("utf-8").splitlines()
    sources, anchors, sections, dois = catalog(lines)
    uses, mentions = [], []
    by_id = defaultdict(set)
    for n, kind, stamp, owner, work, use in rows(lines):
        links = [int(x) for x in REPO_PR.findall(owner)]
        pr = links[0] if links else None
        flags = []
        if not pr:
            flags.append("no_pr")
        if len(links) > 1:
            flags.append("multiple_pr_links")
        text = visible(use)
        tokens = set(TOKEN.findall(text))
        refs = {unquote(key) for key in LOCAL.findall(use)}
        broken = sorted(refs - sections - anchors.keys())
        if broken:
            flags.append("unknown_anchor")
        evidence = {s: "text" for s in tokens & sources.keys()}
        # Only the explicit S01–Sxx launch ranges have a fixed numeric namespace.
        for last in re.findall(r"\bS01\]?–\[?S(0[2-9]|10)\b", text):
            for num in range(2, int(last)):
                sid = f"S{num:02}"
                if sid in sources:
                    evidence.setdefault(sid, "range")
        evidence.update((anchors[key], "anchor") for key in refs & anchors.keys())
        candidates = {}
        if not evidence:
            flags.append("no_id")
            candidates = {doi: dois.get(doi, {}) for doi in DOI.findall(use)}
        work_only = sorted((set(TOKEN.findall(visible(work))) & sources.keys()) - evidence.keys())
        if work_only:
            flags.append("work_only_id")
        cues = re.findall(r"\b(?:no external|no new data|synthetic only|metadata only)\b",
                          text.lower())
        day = date.fromisoformat(stamp[:10]).isoformat() if stamp else None
        key = dict(line=n, date=day, pr=pr)
        uses.append(dict(**key, kind=kind, date_field=stamp, work=work,
                         source_ids=sorted(evidence), doi_candidates=candidates,
                         flags=flags, extra_pr_links=links[1:], work_only_ids=work_only,
                         unknown_anchors=broken, unmatched_tokens=sorted(tokens - sources.keys()),
                         phrases=sorted(set(cues))))
        for sid, mode in sorted(evidence.items()):
            mentions.append(dict(**key, source_id=sid, evidence=mode))
            if pr:
                by_id[sid].add(pr)
    if not any(row["kind"] == "table" for row in uses):
        raise ValueError("empty table")
    for sid, source in sources.items():
        source["prs"] = sorted(by_id[sid])
    return dict(sources=list(sources.values()), uses=uses, mentions=mentions)


def summarize(raw, data):
    sources, uses, mentions = (data[k] for k in ("sources", "uses", "mentions"))
    prs = {r["pr"] for r in uses if r["pr"]}
    pairs = {(m["pr"], m["source_id"]) for m in mentions if m["pr"]}
    table = [r for r in uses if r["kind"] == "table"]
    return dict(sha256=hashlib.sha256(raw).hexdigest(), source_ids=len(sources),
                unlinked_ids=[s["source_id"] for s in sources if not s["prs"]],
                rows=Counter(r["kind"] for r in uses),
                table_flags=Counter(f for r in table for f in r["flags"]),
                table_no_id_with_phrase=sum(bool(r["phrases"]) for r in table if not r["source_ids"]),
                table_no_id_with_doi=sum(bool(r["doi_candidates"]) for r in table),
                table_prs=len({r["pr"] for r in table if r["pr"]}),
                prs=len(prs), prs_without_ids=sorted(prs - {p for p, s in pairs}),
                evidence=Counter(m["evidence"] for m in mentions),
                pairs=len(pairs), anchor_pairs=len({(m["pr"], m["source_id"]) for m in mentions
                                                    if m["pr"] and m["evidence"] == "anchor"}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("output", type=Path, help="new directory outside the checkout")
    parser.add_argument("--sha256")
    args = parser.parse_args()
    raw = args.ledger.read_bytes()
    if args.sha256 and hashlib.sha256(raw).hexdigest() != args.sha256:
        parser.error("wrong ledger SHA-256")
    data = inventory(raw)
    summary = json.dumps(summarize(raw, data), sort_keys=True, indent=2)
    args.output.mkdir()
    for name, records in data.items():
        with (args.output / (name + ".jsonl")).open("w", encoding="utf-8", newline="\n") as f:
            for row in records:
                print(json.dumps(row, sort_keys=True, ensure_ascii=False), file=f)
    (args.output / "summary.json").write_bytes((summary + "\n").encode())
    print(summary)


if __name__ == "__main__":
    main()
