"""Check the T-2256 roster and count dependence of selection on its unit."""
from collections import Counter
from pathlib import Path
import csv
import json
import subprocess
import sys
from fractions import Fraction
import math

sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import load, send


def exact(weights):
    # Multiply the integer coefficient polynomials, dividing only at the end.
    coefficients = [1]
    for w in weights:
        nxt = [0]*(len(coefficients)+w)
        for j, a in enumerate(coefficients):
            nxt[j] += 4*a
            nxt[j+w] += a
        coefficients = nxt
    d = 5**len(weights)
    assert sum(coefficients) == d
    total = sum(weights)
    assert 5*sum(j*n for j,n in enumerate(coefficients)) == total*d
    targets = [1,20,39]
    q, cum = [], 0
    for j, n in enumerate(coefficients):
        cum += n
        while targets and cum*40 >= d*targets[0]:
            q.append(j)
            targets.pop(0)
    p = Fraction(sum(coefficients[:total//10+1]), d)
    return dict(sd=.4*math.sqrt(sum(w*w for w in weights)), quantiles=q,
                at_most_tenth=float(p), exact_tenth=str(p))


def core(cases):
    by_track = Counter((r["table"], r["track"]) for r in cases)
    weights = list(by_track.values())
    n = len(cases)
    outcomes = Counter(r["response"] for r in cases)
    return dict(cases=n, calls=len({r["row"] for r in cases}),
                tracks=len(weights), per_track=n/len(weights),
                most=max(weights), repeated=n-weights.count(1),
                effective=n**2/sum(w*w for w in weights),
                histogram=dict(sorted(Counter(weights).items())),
                pauses=outcomes["pause"], losses=outcomes["loss"])


def describe(cases):
    out = core(cases)
    groups = sorted({r["group"] for r in cases})
    assert len({(r["row"],r["track"]) for r in cases}) == len(cases)
    out["groups"] = {g:core([r for r in cases if r["group"]==g]) for g in groups}
    out["drop"] = {g:core([r for r in cases if r["group"]!=g]) for g in groups}
    out["by_case"] = exact([1]*len(cases))
    out["by_track"] = exact(list(Counter((r["table"], r["track"]) for r in cases).values()))
    return out


def run(root, program, destination):
    assert exact([2,1])["quantiles"] == [0,0,3]
    assert exact([2,1])["exact_tenth"] == "16/25"
    subprocess.run([program, "--test"], check=True)
    recordings, known = load(root)
    destination.mkdir(exist_ok=False, parents=True, mode=0o700)
    table = destination/"members.tsv"
    with table.open("xb") as output:
        with subprocess.Popen([program], stdin=subprocess.PIPE, stdout=output) as job:
            send(job.stdin, recordings)
            job.stdin.close()
            if job.wait():
                raise ValueError("track reconstruction stopped")
    with table.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    versions = {v:[r for r in rows if r["version"]==v] for v in ["original","cut","nine"]}
    count = Counter(int(r["row"]) for r in versions["original"])
    pause = Counter(int(r["row"]) for r in versions["original"] if r["response"]=="pause")
    diff = [i for i,x in known.items() if x != (count[i],pause[i])]
    if diff:
        raise ValueError(f"{len(diff)} published rows differ, first {diff[:5]}")
    for version, size, p, lost in (("original",451,71,61),("cut",448,70,60)):
        chosen = versions[version]
        have = Counter(r["response"] for r in chosen)
        assert (len(chosen), have["pause"], have["loss"]) == (size,p,lost), (version, have)
    print("All 844 coda rows and both totals match")
    result = {k:describe(v) for k,v in versions.items()}
    for name, row in result.items():
        print(name, *(f"{k}={row[k]}" for k in ("cases","tracks","per_track","pauses",
                                               "losses","effective","most","repeated")))
        for rule in ("by_case","by_track"):
            w = row[rule]
            print(rule, w["sd"], w["quantiles"], w["at_most_tenth"])
    (destination/"counts.json").write_text(json.dumps(result, indent=1)+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]).resolve(), Path(sys.argv[3]))
