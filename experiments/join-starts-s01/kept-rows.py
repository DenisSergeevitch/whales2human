# kept-rows.py — the four row counts cited on the report page (round 7 of #4476, @DenisSergeevitch's
# review 6543110428, 2026-12-29): how many table rows each counting choice keeps. The ordering is the
# reverse of what the page first claimed: the reading that keeps the most rows gives the smallest shuffle
# share. Logic is identical to both-sides.py, once.py and single-view.py.
#
#     python3 -I kept-rows.py sperm-whale-dialogues.csv tools/coda-pairs.csv
import collections, csv, itertools, re, sys

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8-sig")))
pairs = [((p["tag"], int(p["line"])), (p["other_tag"], int(p["other_line"]))) for p in csv.DictReader(open(sys.argv[2])) if p["table"] == "dialogues"]
assert all(rows[n - 2]["REC"].startswith(t) for p in pairs for t, n in p)

size = collections.Counter(r["REC"][:6] for r in rows)
small = {min(p, key=lambda x: size[x[0]])[1] for p in pairs}   # line of the tag with fewer rows, per pair
large = {max(p, key=lambda x: size[x[0]])[1] for p in pairs}   # line of the tag with more rows, per pair

def clean_rec(W):
    # exactly as both-sides.py / once.py: of two overlapping codas that share a click within 0.2 ms, the later one leaves
    out = {max((c[0], a, c), (d[0], b, d))[1:] for a, b in itertools.combinations(sorted(W), 2) for c in W[a] for d in W[b] if c[0] <= d[-1] and d[0] <= c[-1] and any(abs(u - v) < .0002 for u in c for v in d)}
    return {w: sorted(c[0] for c in W[w] if (w, c) not in out) for w in W}

def group(drop=frozenset()):
    G = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, r in enumerate(rows, 2):
        if i not in drop:
            G[r["REC"]][r["Whale"]].append(tuple(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=float(r["TsTo"]))))
    return {rec: clean_rec(W) for rec, W in G.items()}

def kept(data):
    return sum(len(s) for W in data.values() for s in W.values())

print("pooled after within-REC exclusions:", kept(group()))
print("shared-once, shared coda leaves the tag with fewer rows:", kept(group(small)))
print("shared-once, shared coda leaves the tag with more rows:", kept(group(large)))

# single view: per day keep the tag with the most original rows (single-view.py's rule), then clean as above
rows_by_tag = collections.Counter()
for r in rows:
    m = re.match(r"^(sw\d+[a-z]?)\d*", r["REC"])
    rows_by_tag[m.group(1) if m else r["REC"][:5]] += 1
day_tags = collections.defaultdict(collections.Counter)
for tag, n in rows_by_tag.items():
    day_tags[tag[:5]][tag] = n
keep = {day: max(sorted(tags), key=lambda t: (tags[t],)) for day, tags in day_tags.items()}
G = collections.defaultdict(lambda: collections.defaultdict(list))
for r in rows:
    if r["REC"].startswith(keep[r["REC"][:5]]):
        G[r["REC"]][r["Whale"]].append(tuple(itertools.accumulate((float(r[f"ICI{k}"] or 0) for k in range(1, int(float(r["nClicks"])))), initial=float(r["TsTo"]))))
print("single-view after within-REC cleaning:", kept({rec: clean_rec(W) for rec, W in G.items()}))
