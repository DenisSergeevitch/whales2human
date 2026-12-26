"""Where the quick five that speeds up is found. Needs openpyxl.
python3 count.py S28V.xlsx S02.csv S782M.csv S19A.csv   (public tables, see SOURCES.md; nothing is written)"""
import sys, csv, random, collections, statistics as st
random.seed(5)
def exact(g, r=.9): return .05 <= min(g) and max(g) <= .125 and st.pstdev(g) <= .25*sum(g)/4 and g[2]+g[3] <= r*(g[0]+g[1])
def badge(g): return sum(g) > .6 and g[2]+g[3] <= .75*(g[0]+g[1]) and abs(g[0]-g[1]) < .35*(g[0]+g[1])/2
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return 0.
def gaps(x): g = [num(x.get(f"ICI{i}")) for i in (1, 2, 3, 4)]; return g if min(g) > 0 else None
def read(p): return csv.DictReader(open(p, encoding="utf-8-sig", errors="replace"))
def chance(v, n=1000):
    k = sum(map(exact, v)); s = [sum(exact(random.sample(g, 4)) for g in v if max(g) <= .125) for _ in range(n)]; return sum(s)/n, (1+sum(q >= k for q in s))/(n+1)
def show(D):
    P = collections.defaultdict(list)
    for (p, d), v in D.items(): P[p].append(v)
    for p, w in sorted(P.items()):
        v = [g for x in w for g in x]; e = [g for g in v if exact(g)]; m, q = chance(v)
        print(f"{p:18s} fives {len(v):5d} days {len(w):3d} | exact {len(e):4d} on {sum(any(map(exact, x)) for x in w):2d} days, gaps shuffled {m:6.1f} p {q:.3f} | middle gaps ms {[round(1000*st.median(c)) for c in zip(*e)]}")
def main():
    import openpyxl
    wb = openpyxl.load_workbook(sys.argv[1], read_only=True)["FULL"].iter_rows(values_only=True); h = next(wb); C = collections.defaultdict(list); U = collections.defaultdict(list)
    for r in wb:
        x = dict(zip(h, r)); g = gaps(x)
        if num(x["NumClicks"]) != 5 or not g: continue
        p = str(x["LocName"] or "no place"); d = (int(num(x["Year"])), x["Month"], x["Day"]); C[p, d].append(g); u = str(x["FVUnit"] or "UNK"); U[(p, d) if u == "UNK" else u].append(g)
    print("Caribbean, S28V"); show(C)
    B = collections.Counter((sum(map(badge, v)) >= .2*len(v), sum(map(exact, v)) >= 3) for v in U.values() if len(v) >= 20)
    print("groups with 20 fives: with the 1+1+3 call", B[True, True]+B[True, False], "of these with 3 exact calls", B[True, True], "| without it", B[False, True]+B[False, False], "with 3 exact calls", B[False, True])
    for n, a, b in (("1981 to 1995", 0, 1996), ("2005 to 2020", 2005, 9999)):
        w = [v for (p, d), v in C.items() if a <= d[0] < b and len(v) >= 20 and sum(map(badge, v)) >= .2*len(v)]; k = [g for v in w for g in v if badge(g)]
        print(n, "days with the 1+1+3 call", len(w), "with 3 exact calls", sum(sum(map(exact, v)) >= 3 for v in w), "| exact", sum(exact(g) for v in w for g in v), "of", sum(map(len, w)), "| middle gaps of 1+1+3", [round(1000*st.median(c)) for c in zip(*k)])
    D = collections.defaultdict(list)
    for x in read(sys.argv[2]):
        if num(x["nclicks"]) == 5 and gaps(x) and x["date"] not in ("", "#N/A"): D["Pacific", (x["loc"], x["date"])].append(gaps(x)); D["  "+x["clan_name"].replace("#N/A", "no clan"), (x["loc"], x["date"])].append(gaps(x))
    for x in read(sys.argv[3]):
        if num(x["nclicks"]) == 5 and gaps(x): D["Mediterranean", (x["loc"], x["date"])].append(gaps(x))
    for x in read(sys.argv[4]):
        if num(x["nClicks"]) == 5 and num(x["Focal"]) == 1 and gaps(x): D["Dominica, wearers", x["Tag"]].append(gaps(x))
    print("Other tables"); show(D)
if __name__ == "__main__": main()
