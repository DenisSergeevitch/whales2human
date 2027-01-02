"""Joint changes consistent with published one-line deletion counts."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

N = 20
PIN = "d8a47a49d983c20bbc315873984601a6864e3befa29fafc453af271f49b25525"


def load(signs):
    path = Path(__file__).resolve().parents[1]/"mediterranean-repeats"/"fair.csv"
    raw = path.read_bytes()
    if sha256(raw).hexdigest()!=PIN:
        raise ValueError("unexpected audit table")
    table = defaultdict(list)
    data = list(csv.DictReader(raw.decode().splitlines()))
    for r in data:
        assert int(r["draws"])==N
        if r["mark"]=="sign" or (not signs and r["mark"].startswith("p at ")):
            table[r["program"]].append(int(r["same_mark"]))
    print("lines",len(data),"retained",sum(map(len,table.values())),"programs",len(table))
    return table


def witness(lines,counts,h,k):
    # Fill first h draws and the remaining N-h separately, least full first.
    loads = [0]*N
    for items,amount in zip(lines,counts):
        chosen = []
        for start,end,want in [(0,h,min(amount,h)),(h,N,max(0,amount-h))]:
            chosen.extend(sorted(range(start,end),key=loads.__getitem__)[:want])
        assert len(chosen)==amount
        # Lay the individual lines end-to-end around the chosen union.
        used = set()
        cursor = 0
        for n in items:
            selected = {chosen[(cursor+j)%amount] for j in range(n)}
            assert len(selected)==n
            used |= selected
            cursor += n
        assert used==set(chosen)
        for j in used:
            loads[j] += 1
    assert sum(v>=k for v in loads)==h
    return loads


def independent(counts,k):
    ways = [1]
    for n in counts:
        z = [0]*(len(ways)+1)
        for j,w in enumerate(ways):
            z[j] += w*(N-n)
            z[j+1] += w*n
        ways = z
    return round(N*sum(ways[k:])/N**len(counts),4)


def bound(lines,k,show=False):
    least = [max(v) for v in lines]
    most = [min(sum(v),N) for v in lines]
    low = min(h for h in range(N+1) if sum(max(0,c-h) for c in least)<=(N-h)*(k-1))
    high = max(h for h in range(N+1) if sum(min(c,h) for c in most)>=h*k)
    a,b = witness(lines,least,low,k),witness(lines,most,high,k)
    if show:
        print("example loads at minimum",a)
        print("example loads at maximum",b)
    return low,high,independent(least,k),independent(most,k)


for signs in [False,True]:
    print("signs alone" if signs else "signs and p")
    groups = load(signs)
    rows = list(groups.values())
    print("threshold, min, max, independent low and high expected counts")
    for k in range(1,len(rows)+1):
        print(k,*bound(rows,k,k==5))
    for program,z in groups.items():
        reduced = [a for p,a in groups.items() if p!=program]
        for k in range(1,len(reduced)+1):
            bound(reduced,k)  # verify every threshold on each reduced panel
        print("omit",program,"line counts",z,"threshold 5",*bound(reduced,5))
