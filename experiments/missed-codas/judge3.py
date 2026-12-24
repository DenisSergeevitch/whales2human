"""The third judge against the first two, from the counts in judge-3.csv. Standard library only."""
import csv, os

ROWS = [r for r in csv.DictReader(open(os.path.dirname(os.path.abspath(__file__)) + "/judge-3.csv")) for _ in range(int(r["items"]))]
FINDS, LISTED = [r for r in ROWS if r["kind"] == "find"], 818
yes = lambda r, judge: r[judge] in ("y", "p")

print("third judge: items, yes or probable, yes; accepted by the numerical rule")
for k in ("listed", "find", "clean reversed find", "empty"):
    L = [r for r in ROWS if r["kind"] == k]
    print(f"  {k:20s}{len(L):4d} {sum(yes(r, 'third_judge') for r in L):4d} {sum(r['third_judge'] == 'y' for r in L):4d}; {sum(r['numerical_rule'] == 'y' for r in L)}")
print("finds counted as missing (not on a listed coda) and share")
new = [r for r in FINDS if r["on_listed_coda"] == "0"]
for name, ok in (("second judge", lambda r: yes(r, "second_judge")), ("second judge, only yes", lambda r: r["second_judge"] == "y"),
                 ("third judge", lambda r: yes(r, "third_judge")), ("third judge, only yes", lambda r: r["third_judge"] == "y"),
                 ("second and third", lambda r: yes(r, "second_judge") and yes(r, "third_judge"))):
    n = sum(map(ok, new))
    print(f"  {name:24s}{n:4d} {100 * n / (n + LISTED):.1f}%")
print("agreement on the finds")
for a, b in (("third_judge", "first_judge"), ("third_judge", "second_judge"), ("numerical_rule", "second_judge")):
    P = [(yes(r, a), yes(r, b)) for r in FINDS if r[a] and r[b]]
    o, x, y = (sum(v) / len(P) for v in ([p == q for p, q in P], [p for p, _ in P], [q for _, q in P]))
    e = x * y + (1 - x) * (1 - y)
    print(f"  {a} and {b}: {len(P)} items, {sum(p == q for p, q in P)} the same, kappa {(o - e) / (1 - e):.2f}")
print("by rhythm: items, accepted by the second judge (finds only), by the third")
for k in ("find", "listed", "clean reversed find"):
    for name, of in (("1+1+3", lambda r: r["rhythm"] == "1+1+3"), ("others", lambda r: r["rhythm"] != "1+1+3")):
        L = [r for r in ROWS if r["kind"] == k and of(r)]
        print(f"  {k:20s}{name:7s}{len(L):4d} {sum(yes(r, 'second_judge') for r in L) if k == 'find' else '-':>4} {sum(yes(r, 'third_judge') for r in L):4d}")
loud = [r for r in new if r["loudness_db"] in ("40-55", "over 55") and yes(r, "second_judge")]
print(f"finds at 40 dB or louder for a person: {sum(r['rhythm'] == '1+1+3' for r in loud)} with 1+1+3, {sum(r['rhythm'] != '1+1+3' for r in loud)} others")
