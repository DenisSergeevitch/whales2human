"""Audit repeated digest strings and DOI links in one public SOURCES.md.

Python 3.9+, offline, read only. Pass the historical ledger, not the edited use log.
Use --details for shared values and the line numbers of their mentions.
No external file is opened to verify the digest printed in the ledger.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import unquote

LEDGER = "2134354c31f25b585e643df83ad977f4ab574323baad5f2a0c988e6bd59ac993"
HEADING = re.compile(r"^(##|###) (\S+)")
ID = re.compile(r"S[A-Z0-9][A-Z0-9-]*|S-[A-Za-z0-9-]+|PR14|GAL-[A-Z0-9-]+")
ITEM = re.compile(r"^- \*\*(GAL-[A-Z0-9-]+)\*\*")
HEX = re.compile(r"(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])", re.I)
SHA = re.compile(r"\bSHA[ -]?256\b", re.I)
# Include balanced parentheses in article DOIs. The pinned links have at
# most one level inside the suffix. Exclude bare DOI text and other hosts.
DOI = re.compile(r"\]\(https://doi\.org/(10\.\d{4,9}/(?:[^()\s]|\([^()\s]+\))+)\)")
GROUPS = {
    "retagged": ("17b37605e56a", "S19A SP1"),
    "depth": ("6189e85a2c33", "S1514G S-GOC"),
    "clicks": ("266067769bb2", "S429C S1010C S300T S472P S610C S687C"),
    "manifest": ("d261f8e68e5d", "S600Z S601Z S622Z S682D S744C S704C S699R"),
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"Expected pinned SHA-256 {expected} for {path}")
    return raw.decode("utf-8").splitlines()


def catalogue(lines):
    """Reconstruct the section boundaries independently of the export."""
    starts, owners, repeats = {}, {}, []
    active = parent = None
    for n, text in enumerate(lines, 1):
        h, item = HEADING.match(text), ITEM.match(text)
        if h:
            level, code = h.groups()
            if level == "##":
                active, parent = None, code
            if ID.fullmatch(code):
                if code in starts:
                    repeats.append((code, n))
                else:
                    starts[code] = (n, "heading")
                active = code
            elif level == "##":
                require(code in {"Use", "Which", "Adding", "T-686", "T-958"}, n)
        if item and parent == "T-686":
            code = item[1]
            require(code not in starts and not active, n)
            starts[code] = (n, "item")
            owners[n] = code
        elif active:
            owners[n] = active
    require(repeats == [("S28V", 7090)], repeats)
    require(len(starts) == 621 and starts.keys() == set(owners.values()), "Incomplete register")
    return starts, owners, repeats


def extract(lines, owners):
    digests, labelled, nearby, doi, literal = [defaultdict(lambda: defaultdict(list)) for _ in range(5)]
    excluded = Counter()
    header = None
    for n, text in enumerate(lines, 1):
        if not text.startswith("|"):
            header = None
        elif header is None:
            header = text.split("|")
        hashes, links = HEX.findall(text), DOI.findall(text)
        if n not in owners:
            excluded["hex64"] += len(hashes)
            excluded["doi_links"] += len(links)
            continue
        sid = owners[n]
        require(len(links) == text.count("](https://doi.org/10."), f"Unparsed DOI at {n}")
        context = text
        if owners.get(n - 1) == sid:
            context = lines[n - 2] + " " + text
        for token in hashes:
            digests[token.lower()][sid].append(n)
            if SHA.search(text):
                labelled[token.lower()][sid].append(n)
            table = header and any(SHA.search(label) and token in cell
                                   for label, cell in zip(header, text.split("|")))
            if table or SHA.search(context):
                nearby[token.lower()][sid].append(n)
        for target in links:
            literal[target][sid].append(n)
            doi[unquote(target).casefold()][sid].append(n)
    return digests, labelled, nearby, doi, literal, excluded


def pairs(index):
    return {p for ids in index.values() for p in combinations(sorted(ids), 2)}


def shared(index):
    return {key: ids for key, ids in index.items() if len(ids) > 1}


def describe(index):
    return dict(occurrences=sum(len(rows) for ids in index.values() for rows in ids.values()),
                distinct_values=len(index), ids=len({s for ids in index.values() for s in ids}),
                shared_values=len(shared(index)), ids_sharing=len({s for p in pairs(index) for s in p}),
                distinct_pairs=len(pairs(index)))


def examples(hashes, links):
    result = {}
    for name, (prefix, expected) in GROUPS.items():
        token, = [v for v in hashes if v.startswith(prefix)]
        ids = hashes[token]
        require(set(ids) == set(expected.split()), name)
        cases = {v for v, block in links.items() if ids.keys() <= block.keys()}
        row = dict(digest=token, lines=ids, common_doi=sorted(cases),
                   pairs_with_common_doi=len(pairs(links) & pairs({token: ids})))
        result[name] = row
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    try:
        lines = load(args.ledger, LEDGER)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    starts, owners, repeats = catalogue(lines)
    h, strict, nearby, d, literal, excluded = extract(lines, owners)
    require(pairs(nearby) == pairs(h) and shared(nearby).keys() == shared(h).keys(),
            "Shared digest without a nearby SHA-256 label")
    hp, dp = pairs(nearby), pairs(d)
    results = dict(ids=len(starts), types=Counter(k for _, k in starts.values()),
                   repeated_headings=repeats,
                   outside_source_blocks=excluded, hex64=describe(h),
                   hex64_sha256_on_same_line=describe(strict),
                   hex64_sha256_nearby_or_in_column=describe(nearby),
                   doi_links=describe(d), literal_doi_links=describe(literal),
                   pair_partition=dict(both=len(hp & dp), hex_only=len(hp - dp),
                                       doi_only=len(dp - hp), either=len(hp | dp)),
                   examples=examples(nearby, d))
    # A known shared deployment can survive without either textual signal.
    deployment = ("S06", "S19A")
    results["sw103a_sources"] = dict(pair=deployment, hex64=deployment in hp,
                                     doi_link=deployment in dp)
    if args.details:
        results.update(shared_sha256=shared(nearby), shared_doi_links=shared(d))
    print(json.dumps(results, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
