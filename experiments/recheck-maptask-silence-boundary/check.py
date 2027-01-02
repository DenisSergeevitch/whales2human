"""Independent DOM and rational-clock recount of the Map Task handoff audit."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from xml.dom import minidom
from zipfile import ZipFile

PIN = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
QS = ("check", "query_w", "query_yn")
RS = ("reply_n", "reply_w", "reply_y")
WAIT = 2500


def parse_xml(z, suffix):
    return minidom.parseString(z.read("maptaskv2-2/Data/" + suffix + ".xml"))


def elements(node):
    return [n for n in node.childNodes if n.nodeType == n.ELEMENT_NODE]


def endpoint(text):
    value = Fraction(text) * 10000
    if value.denominator != 1:
        raise ValueError("non-grid time")
    return value.numerator


def subrange(files, parent):
    for child in elements(parent):
        if child.namespaceURI != "http://nite.sourceforge.net/" or child.localName != "child":
            continue
        file, raw = child.getAttribute("href").split("#")
        expressions = raw.split("..")
        if not 1 <= len(expressions) <= 2 or not all(e.startswith("id(") and e.endswith(")") for e in expressions):
            raise ValueError("malformed reference")
        records, offsets = files[file]
        start, stop = (offsets[expressions[i][3:-1]] for i in (0, -1))
        if stop < start:
            raise ValueError("reversed reference")
        for n in records[start:stop + 1]:
            yield n


def tables(z, sources, leaf):
    out = {}
    for key in sources:
        records = elements(parse_xml(z, leaf + "/" + key).documentElement)
        offsets = {n.getAttribute("id"): i for i, n in enumerate(records)}
        if len(offsets) != len(records):
            raise ValueError("duplicate ID")
        out[key + ".xml"] = records, offsets
    return out


def membership(z):
    graph, roster = defaultdict(set), {}
    for node in elements(parse_xml(z, "corpus-resources/maptask-corpus").documentElement):
        refs = {p.getAttribute("role"): p.getAttribute("href") for p in elements(node)}
        sides = {refs["g"], refs["f"]}
        for party in sides:
            graph[party] |= sides
        roster[node.getAttribute("id")] = refs["g"]
    group_numbers = {}
    remaining = set(graph)
    group = 0
    while remaining:
        group += 1
        expanded = {min(remaining)}
        while True:
            union = set.union(*(graph[x] for x in expanded))
            if union == expanded:
                break
            expanded = union
        group_numbers.update(dict.fromkeys(expanded, group))
        remaining -= expanded
    return {dialogue: group_numbers[person] for dialogue, person in roster.items()}


def covers(intervals, start, stop):
    frontier = None
    for left, right in intervals:
        if frontier is None:
            if left > start:
                return False
            frontier = right
        elif left <= frontier + 1000:
            frontier = max(frontier, right)
        elif left <= start:
            frontier = right
        else:
            return False
        if frontier >= stop:
            return True
    return False


def active(speech, t):
    return any(left <= t < right for left, right in speech)


def boundary(speech, t):
    if not any(right == t for _, right in speech) or active(speech, t):
        return "no_anchor"
    if any(t < left <= t+WAIT for left, _ in speech):
        return "renewal"
    return "retained"


def archive_rows(z, key, quartet):
    words = tables(z, [key+".g.timed-units", key+".f.timed-units"], "timed-units")
    turn_files = tables(z, [key+".g.moves", key+".f.moves"], "moves")
    word_spans, word_roles = {}, {}
    observed, spoken = defaultdict(list), defaultdict(list)
    for filename, (sequence, _) in words.items():
        role = filename.split(".")[1]
        for item in sequence:
            kind = item.tagName
            if kind not in ("tu", "sil", "noi"):
                continue
            try:
                span = (endpoint(item.getAttribute("start")), endpoint(item.getAttribute("end")))
                if not 0 <= span[0] <= span[1]:
                    raise ValueError("unordered span")
            except (ValueError, ArithmeticError):
                if kind == "tu":
                    raise
                continue
            if span[0] < span[1]:
                observed[role].append(span)
                if kind == "tu":
                    spoken[role].append(span)
            if kind == "tu":
                word_key = item.getAttribute("id")
                if word_key in word_spans:
                    raise ValueError("duplicate timed-unit ID")
                word_spans[word_key] = span
                word_roles[word_key] = role
        observed[role].sort()
    claimed, sequence, labels, abandoned = set(), [], {}, {}
    for fname, (nodes, _) in turn_files.items():
        for node in nodes:
            node_id = node.getAttribute("id")
            move = node.tagName == "move"
            if move:
                labels[node_id] = node.getAttribute("label")
                abandoned[node_id] = node.getAttribute("aban") == "true_aban"
            spans = []
            for n in subrange(words, node):
                if n.tagName == "tu":
                    ref = n.getAttribute("id")
                    claimed.add(ref)
                    spans.append(word_spans[ref])
            if spans:
                sequence.append((min(a for a, _ in spans), max(b for _, b in spans),
                                 fname.split(".")[1], node_id if move else ""))
    for ref in word_spans.keys() - claimed:
        sequence.append((*word_spans[ref], word_roles[ref], ""))
    sequence.sort()
    clocks = Counter(x[0] for x in sequence)
    game_for, route_for = defaultdict(set), defaultdict(set)
    game_kind, game_has, route_kind = {}, {}, {}
    for g in parse_xml(z, "games/"+key+".games").getElementsByTagName("game"):
        ident = g.getAttribute("id")
        members = {m.getAttribute("id") for m in subrange(turn_files, g) if m.tagName == "move"}
        game_kind[ident] = g.getAttribute("type"), g.getAttribute("aban")
        game_has[ident] = Counter(labels[m] for m in members)
        for m in members:
            game_for[m].add(ident)
    for tx in parse_xml(z, "transactions/"+key+".transactions").getElementsByTagName("transaction"):
        txid = tx.getAttribute("id")
        route_kind[txid] = tx.getAttribute("type")
        for m in subrange(turn_files, tx):
            if m.tagName == "move":
                route_for[m.getAttribute("id")].add(txid)
    for left, right in zip(sequence, sequence[1:]):
        begin, end, a, m = left
        s, _, b, n = right
        if (not m or not n or a == b or clocks[begin] > 1 or clocks[s] > 1
                or not 0 < s-begin <= 300000):
            continue
        label = "other cue"
        if labels[m] in QS and not abandoned[m]:
            label = "game"
            if len(game_for[m]) == len(game_for[n]) == 1:
                label = "transaction"
                if len(route_for[m]) == 1 and route_for[m] == route_for[n] and route_kind[tuple(route_for[m])[0]] == "normal":
                    label = "question"
                    g = tuple(game_for[m])[0]
                    kind, aban = game_kind[g]
                    if kind == labels[m] and aban != "true_aban" and sum(game_has[g][q] for q in QS) == 1:
                        if game_for[m] != game_for[n]:
                            label = "switch"
                        elif labels[n] in RS and not abandoned[n] and sum(game_has[g][r] for r in RS) == 1:
                            label = "answer"
                        else:
                            label = "reply"
        traffic = s > end and any(x < s and y > end for x, y in word_spans.values())
        missing = []
        limit = end + WAIT
        if s < end:
            result = "overlap"
        elif s == end:
            result = "touch"
        else:
            missing = [r for r in ("f", "g") if not covers(observed[r], end, min(s, limit))]
            if missing:
                result = "coverage"
            elif active(spoken[b], end):
                result = "busy_marked"
            elif s <= limit:
                result = "too_early"
            elif active(spoken[b], limit):
                result = "busy_delayed"
            else:
                result = boundary(spoken[a], end)
        yield dict(dialogue=key, quartet=quartet, role=a, question=("wh" if labels[m]=="query_w" else "yn"),
                   source=m, target=n, begin=begin, end=end, start=s, label=label, traffic=traffic,
                   result=result, missing=missing, duration=min((end-begin)//10000, 2),
                   pace=int(sum(bool(p) and begin-100000 <= x < begin for x, _, _, p in sequence) >= 5))


def average(numbers):
    return sum(numbers) / len(numbers)


def compare(rows):
    table = defaultdict(lambda: {"answer": [], "switch": []})
    parent = defaultdict(set)
    clean = Counter()
    for r in rows:
        label = r["label"]
        if label not in ("answer", "switch") or r["traffic"] or r["start"] <= r["end"]:
            continue
        k = r["quartet"], r["dialogue"], r["role"], r["question"]
        clean[label] += 1
        parent[k].add(label)
        if r["result"] not in ("coverage", "busy_marked"):
            table[k][label].append(r["result"])
    counts, outcomes = Counter(), Counter()
    quartet = defaultdict(lambda: defaultdict(list))
    for (q, d, _, _), classes in table.items():
        ans, sw = classes["answer"], classes["switch"]
        if ans and sw:
            n, m = len(ans), len(sw)
            na, ns = n-ans.count("retained"), m-sw.count("retained")
            counts.update({"answer": n, "switch": m})
            outcomes.update({"answer": na, "switch": ns})
            quartet[q][d].append(Fraction(na, n) - Fraction(ns, m))
    estimates = [average([average(d) for d in quartet[q].values()]) for q in sorted(quartet)]
    primary = float(average(estimates)) if estimates else None
    ci = None
    if estimates:
        sampler = Random(20261226)
        draws = sorted(average([sampler.choice(estimates) for _ in estimates]) for _ in range(10000))
        ci = [float(draws[249]), float(draws[9749])]
    print("INDEPENDENT_REFERENCE", dict(clean), sum(len(x)==2 for x in parent.values()))
    print("INDEPENDENT_BROAD", len(rows), dict(Counter(row["result"] for row in rows)))
    print("INDEPENDENT_MAIN", dict(counts), dict(outcomes), len(estimates), primary, ci)
    return counts, outcomes, primary, ci


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("private_cases", type=Path, nargs="?")
    cli.add_argument("--cases", type=Path)
    args = cli.parse_args()
    path = args.cases or args.private_cases
    if args.cases and args.private_cases:
        cli.error("choose one private cases path")
    if sha256(args.archive.read_bytes()).hexdigest() != PIN:
        raise ValueError("input digest mismatch")
    with ZipFile(args.archive) as z:
        groups = membership(z)
        if len(groups) != 128 or len(set(groups.values())) != 16:
            raise ValueError("unexpected grouping")
        rows = [row for d, q in sorted(groups.items()) for row in archive_rows(z, d, q)]
    counts, outcomes, primary, ci = compare(rows)
    if path:
        expected = json.loads(path.read_text(encoding="utf-8"))
        k = lambda row: (row["dialogue"], row["source"], row["target"])
        if sorted(rows, key=k) != sorted(expected["rows"], key=k):
            raise AssertionError("independent case reconstruction differs")
        scoring = expected["primary"]
        if any(counts[x] != scoring["count"][x] or outcomes[x] != scoring["observed_losses"].get(x, {}).get("pause", 0)
               for x in ("answer", "switch")):
            raise AssertionError("independent primary counts differ")
        if primary is not None and (abs(primary-scoring["contrast"]) > 1e-12 or
                                    any(abs(a-b)>1e-12 for a,b in zip(ci,scoring["interval"]))):
            raise AssertionError("independent contrast or interval differs")
        print("All independent case and primary comparisons agree.")


if __name__ == "__main__":
    main()
