"""Feature timing and stream separation checks against a direct history scan."""
import argparse
from pathlib import Path
from runpy import run_path

api = run_path(str(Path(__file__).with_name("check.py")))
Q, S = api["TICK"], api["SECOND"]


def history(rows, t):
    # Censor ongoing calls. They cannot provide a duration or a kind yet.
    seen = []
    for start,i,end,kind in rows:
        if start > t:
            break
        if end > t:
            end,kind = t+Q,"unavailable"
        seen.append((start,i,end,kind))
    return seen


def direct(a, b, tick, shift):
    t, u = tick*Q, (tick+shift)*Q
    A, B = history(a,t), history(b,u)
    if not A or t-A[-1][0] >= 15*Q:
        return None
    if any(row[2]>t-Q for row in A) or any(row[2]>u-Q for row in B):
        return None

    def age(rows, now):
        if not rows:
            return 8
        delta = now-max(row[2] for row in rows)
        return sum(delta >= Q*bound for bound in (2,4,8,16,32,64,128,256))

    x,i,y,kind = A[-1]
    values = dict(tick=tick, a=t-x, d=y-x, a10=(t-x)//Q, d20=(y-x)//(Q//2),
                  kindA=kind, kindB=B[-1][3] if B else "<missing>",
                  ageA=age(A[:-1],t), ageB=age(B,u))
    for who,rows,now in (("A",A,t),("B",B,u)):
        for width,cap in ((10,5),(30,10)):
            values[who+str(width)] = min(cap, sum(z[0] > now-width*S for z in rows))
    for name, at2 in (("mid",x+y), ("end",2*y), ("late",3*y-x)):
        values[name] = int(at2+2*Q <= 2*t < at2+10*Q)
    return values


def compare(a,b,tick,shift,A,B):
    q = tick+shift
    expected = direct(a,b,tick,shift)
    ix = (A["tick"]==tick).nonzero()[0]
    if len(ix)>1:
        raise ValueError("duplicate landmark")
    if not len(ix) or not B["eligible"][q]:
        assert expected is None
        return False
    observed = {k:int(v[ix[0]]) if k!="kindA" else v[ix[0]] for k,v in A.items()}
    for k in ("ageB","kindB","B10","B30"):
        observed[k] = B[k][q]
    assert observed == expected
    assert B["y"][q] == any(q*Q < r[0] <= (q+1)*Q for r in b)
    # Remove future calls and censor ongoing calls, while holding coverage fixed.
    past_a = api["candidates"](history(a,tick*Q),tick,tick)
    past_b = api["target_states"](history(b,q*Q),q,first=q)
    back = api["frame"](past_a,past_b,-tick)
    assert len(back["tick"])==1
    for k,v in expected.items():
        assert back[k][0]==v
    return True


def synthetic():
    a = sorted([(6*Q,1,8*Q,"first"), (6*Q,2,7*Q,"tie"),
                (11*Q+1,3,12*Q,"after"), (13*Q,4,26*Q,"long"),
                (14*Q,5,15*Q,"inner"), (35*Q,6,35*Q,"zero"),
                (100*Q,7,101*Q,"old"),(200*Q,8,201*Q,"old2"),
                (395*Q,9,396*Q,"start"),(395*Q,10,397*Q,"latest")])
    b = sorted([(10*Q+1,11,11*Q,"hit"), (11*Q,12,11*Q,"second"),
                (20*Q,13,23*Q+1,"overlap"), (22*Q,14,23*Q,"short"),
                (300*Q,15,301*Q,"on_boundary"), (401*Q,16,401*Q,"last")])
    A, B = api["candidates"](a,0,410), api["target_states"](b,460)
    for tick in range(411):
        for shift in (-50,0,50):
            if tick+shift>=0:
                compare(a,b,tick,shift,A,B)
    frame = api["frame"](A,B)
    assert direct(a,b,9,0)["kindA"] == "tie"
    assert direct(a,b,10,0)["ageA"] == 1
    assert direct(a,b,11,0) is None
    assert direct(a,b,16,0) is None
    assert direct(a,b,398,0)["kindA"] == "latest"
    assert frame["y"][frame["tick"]==10].tolist() == [True]
    assert frame["y"][frame["tick"]==400].tolist() == [True]
    assert direct(a,b,400,0)["B10"] == 0
    assert direct(a,b,400,0)["A30"] == 3
    assert api["coverage"]([(Q+1,0,0,"a")],[(901*Q-1,0,0,"b")]) == (452,750)
    print("ties, overlaps, multiple hits, exact cuts and censoring agree")


def split_checks(tracks):
    """Post hoc fingerprints across all pair-disjoint, cross-setting folds."""
    ids, intervals, shapes = {}, {}, {}
    for key, seq in tracks.items():
        ids[key] = {row[1] for row in seq}
        intervals[key] = {(row[0],row[2]) for row in seq}
        shapes[key] = {tuple((x-part[0][0],y-x) for x,_,y,_ in part)
                       for i in range(len(seq)-2) for part in [seq[i:i+3]]}
    overlaps = [0,0]
    for direction in ("together","out"):
        for held in api["PAIRS"]:
            train = [k for k in tracks if k[0]!=held and api["arm"](k[1])!=direction]
            test = [k for k in tracks if k[0]==held and api["arm"](k[1])==direction]
            assert len(train) == (36 if direction=="together" else 18)
            assert len(test) == (2 if direction=="together" else 4)
            left = set.union(*(ids[k] for k in train))
            right = set.union(*(ids[k] for k in test))
            assert not left.intersection(right)
            for j, signatures in enumerate((intervals,shapes)):
                source = set.union(*(signatures[k] for k in train))
                target = set.union(*(signatures[k] for k in test))
                overlaps[j] += len(source.intersection(target))
    print("20 pair and setting splits, shared source lines 0")
    print("post hoc exact time and three-call shape overlaps across folds",*overlaps)


def real_test(source):
    tracks = api["read_calls"](source)
    split_checks(tracks)
    total, offered, eligible = 0, 0, 0
    for key,b in sorted(tracks.items()):
        p,setting,target = key
        a = tracks[p,setting,3-target]
        A,B = api["build"](a,b)
        # One tick for each scored return within a target and displacement.
        event_ticks = [api["first_tick"](r[0])-1 for r in b]
        events = set(event_ticks)
        for delta in api["SHIFTS"]:
            take, q = api["select"](A,B,delta)
            assert len(set(q))==len(q)
            assert set(q[B["y"][q]]) == set(q).intersection(events)
            total += len(q)
        for delta in (-145,0,145):
            take,q = api["select"](A,B,delta)
            indexes = set()
            for group in (A["tick"][take], A["tick"][~take]):
                if len(group):
                    indexes.update((int(group[0]),int(group[len(group)//2]),int(group[-1])))
            for t in sorted(indexes):
                offered += 1
                eligible += int(compare(a,b,t,delta,A,B))
    print("landmarks with unique target query within their stream and shift",total)
    print("direct history scans",offered,"eligible truncated feature checks",eligible)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=api["INPUT"])
    args = p.parse_args()
    synthetic()
    real_test(args.input)
