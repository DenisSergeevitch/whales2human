"""After review: the season 2018-2019, whose directions @abarsegov published in #2325. score.py's functions, unchanged.

python3 -I experiments/one-echo/third_season.py DIR       DIR holds third-minutes.csv.gz and third-pairs.csv.gz
"""
import collections, csv, gzip, hashlib, importlib.util, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(HERE, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
SHA = {"third-minutes.csv.gz": "a68371e7faf3fcf5d350319bb06152d40f227b32bed4065f406dc3ab344bfd2b",
       "third-pairs.csv.gz": "e9d3063ad62f34a02620fa115f1fcd8b788e5540e8adc0dec9c3ab06da9e5379"}
inside = S.table


def table(name):
    if name not in SHA:
        return inside(name)
    raw = open(os.path.join(sys.argv[1], name), "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        sys.exit("unexpected input: " + name)
    return csv.DictReader(io.StringIO(gzip.decompress(raw).decode()))


S.table = table
S.SEASONS["2018-2019"] = ("third-minutes.csv.gz", "third-pairs.csv.gz")
rows = S.load()
wide = [r for r in rows if r["angle"] >= 20]
third = [r for r in wide if r["season"] == "2018-2019"]
S.show("2018-2019 alone, 20 degrees and more", third)
for day, n in collections.Counter(r["day"] for r in third).most_common(1):
    S.show(f"  without its heaviest day, {day} ({n})", [r for r in third if r["day"] != day])
S.show("all three seasons, 20 degrees and more", wide)
S.show("  without 15 June 2020", [r for r in wide if r["day"] != S.HEAVY])
S.show("  without 10 September 2018", [r for r in wide if r["day"] != "ble20180910"])
S.show("  45 degrees and more", [r for r in wide if r["angle"] >= 45])
S.show("all three seasons, below 10 degrees", [r for r in rows if r["angle"] < 10])
print("delays within 2% of each other in 2018-2019, real pairs and strangers:")
for a, b in S.STEPS:
    s = [r for r in rows if r["season"] == "2018-2019" and a <= r["angle"] < b]
    p = [r["peak"] for r in s if r["peak"] == r["peak"]]
    print(f"  {a} to {min(b, 180)} degrees: {sum(r['gap'] <= .02 for r in s)} of {len(s)}, {S.st.mean(r['gap'] <= .02 for r in s):.1%}, {S.st.mean(p):.1%}; "
          f"on {len({r['day'] for r in s if r['gap'] <= .02})} days")
