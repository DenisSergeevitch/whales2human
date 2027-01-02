"""Open the sealed key and score the two blind counts of the order-alignment clips.

Plan: experiments/w04-order-align-plan.md. Committed before either count was read.
  python3 -I w04_order_score.py KEY.json COUNTS_A.csv COUNTS_B.csv [OUT.csv]

A clip's last row counts, so a row marked `revised` replaces the earlier one. Standard library only.
"""
import csv
import json
import sys
from collections import Counter


def read(path):
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f, skipinitialspace=True):
            n = (r["N"] or "").strip()
            out[r["clip_id"].strip()] = (r["status"].strip().upper(), int(float(n)) if n else 0)
    return out


def verdict(a, b):
    """#63's verdict on 'a single caller made at least seven clicks'."""
    (sa, na), (sb, nb) = a, b
    if (na >= 7) != (nb >= 7) or (sa == "CLEAN") != (sb == "CLEAN") or "AMBIGUOUS" in (sa, sb):
        return "AMBIGUOUS"
    if na >= 7:
        return "CONFIRMED" if {sa, sb} <= {"CLEAN", "SPLIT"} else "AMBIGUOUS"
    return "NOT CONFIRMED" if {sa, sb} <= {"SPLIT", "ECHO", "NO CODA"} else "AMBIGUOUS"


def main():
    key = json.load(open(sys.argv[1]))["clips"]
    a, b = read(sys.argv[2]), read(sys.argv[3])
    ids = {k["clip"] for k in key}
    assert set(a) == ids and set(b) == ids, (len(a), len(b), len(ids))
    order = {"hit": 0, "non-hit": 1, "peer": 2}
    key.sort(key=lambda k: (order.get(k["role"], 3), k["role"], int(k["coda"])))
    rows = []
    for k in key:
        x, y = a[k["clip"]], b[k["clip"]]
        rows.append(dict(coda=k["coda"], tape=k["rec"], role=k["role"], annotated=k["annotated_clicks"],
                         status_a=x[0], n_a=x[1], status_b=y[0], n_b=y[1], verdict_7=verdict(x, y)))
    for r in rows:
        print("  {coda} {tape} {role}: annotated {annotated} | A {status_a} {n_a} | B {status_b} {n_b} | "
              "seven or more: {verdict_7}".format(**r))
    for name, test in (("frozen draw", lambda r: r["role"] == "ordinary short"),
                       ("with extension", lambda r: r["role"].startswith("ordinary short"))):
        s = [r for r in rows if test(r)]
        ok = sum(r["n_a"] == r["n_b"] == r["annotated"] for r in s)
        flag = "not measured, unreliable" if not s else "reliable" if ok >= 0.8 * len(s) else "UNRELIABLE (below 80 %)"
        print(f"Accuracy on ordinary short codas, {name}: both counters give the annotated count in {ok}/{len(s)}"
              f" (A {sum(r['n_a'] == r['annotated'] for r in s)}, B {sum(r['n_b'] == r['annotated'] for r in s)}): {flag}")
    lo = [r for r in rows if r["role"].startswith("ordinary long")]
    print(f"Ordinary long codas: {dict(Counter(r['verdict_7'] for r in lo))}; "
          f"status A {dict(Counter(r['status_a'] for r in lo))}, B {dict(Counter(r['status_b'] for r in lo))}; "
          f"both give the annotated count in {sum(r['n_a'] == r['n_b'] == r['annotated'] for r in lo)}/{len(lo)}")
    print(f"All clips: counters agree on N in {sum(r['n_a'] == r['n_b'] for r in rows)}/{len(rows)}, "
          f"on status in {sum(r['status_a'] == r['status_b'] for r in rows)}/{len(rows)}")
    if len(sys.argv) > 4:
        with open(sys.argv[4], "w", newline="") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    main()
