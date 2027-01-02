"""One weak peak removed from each otherwise frozen selection."""
from pathlib import Path
import sys
import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent/"weaker-arrivals"
sys.path[:0] = [str(SOURCE),str(HERE.parent/"adeon")]
import held
import lander
import score


def pack(starts):
    n = 0
    free = 0
    for s in sorted(starts):
        if s >= free:
            free = s+6
            n += 1
    # Independent include/skip recursion on occupied mark indices.
    end = int(max(starts,default=0))+6
    dp = [0]*(end+1)
    occupied = set(starts)
    for t in range(1,end+1):
        dp[t] = max(dp[t-1],1+dp[t-6] if t-6 in occupied else 0)
    assert dp[-1] == n
    return n


def mixture(rows, meta, tables, audio, db, refcounts):
    cal = score.calibration(lander,meta[rows[0]["station"]])
    x,y = [score.read(r,audio) for r in rows]
    a,b = [score.hear(lander,v,cal) for v in (x,y)]
    gain = np.sqrt(a[1]/b[1])
    mix = ((x.astype(float)+gain*y.astype(float))/(1+gain)).astype("f4")
    strong = score.hear(lander,mix,cal)[0]
    pool = score.candidates(strong,score.hear(lander,mix,cal,True)[0])
    guard = score.separate(strong,pool)
    recent = guard & score.recent(strong,pool)
    level = score.loudest(np.where(guard,pool.level,-np.inf),recent.sum())
    refs = [score.anchors(db,tables,r,v[0]) for r,v in zip(rows,(a,b))]
    assert sum(len(idx) for _,idx in refs)==int(refcounts["histories"])

    def evaluate(peaks):
        flags = [score.sets(r,idx,peaks)[1] for r,idx in refs]
        return np.array([pack(idx[f,0]) for (_,idx),f in zip(refs,flags)]),flags

    baseline, clean = evaluate(strong)
    assert sum(f.sum() for f in clean)==int(refcounts["clean"])
    results = {}
    for method,mask in [("recent_past",recent),("loud_past",level)]:
        full, flags = evaluate(score.add(strong,pool,mask))
        assert mask.sum()==int(refcounts[method+"_n"])
        for attr,counts in [("restored",sum((f & ~c).sum() for f,c in zip(flags,clean))),
                            ("spoiled",sum((~f & c).sum() for f,c in zip(flags,clean)))]:
            assert counts==int(refcounts[method+"_"+attr])
        changes = {}
        for j in np.flatnonzero(mask):
            keep = mask.copy()
            keep[j] = False
            reduced,_ = evaluate(score.add(strong,pool,keep))
            changes[j] = full-reduced
        results[method] = full,changes
    return baseline,results


def main(tables,audio):
    test = held.held(tables,audio)
    meta = {r["recorder"]:r for r in score.rows(HERE.parent/"whale-minutes/recorders.csv")}
    published = score.rows(SOURCE/"held-results.csv")
    expected = {}
    for line in (HERE/"pack.txt").read_text().splitlines():
        if line.startswith("method"):
            break
        if line[0].isdigit():
            i,name,a,b,*_ = line.split()
            expected[int(i),name] = [int(a),int(b)]
    print("pair method selected clean_A clean_B help_A harm_A help_B harm_B critical max_loss max_recovery net_min_vs_base net_max_vs_base")
    print("pair shared selected_both critical_both distinct_critical min_recent_minus_level max_recent_minus_level")
    with duckdb.connect(config={"threads":1}) as db:
        for i,r in enumerate(published,1):
            base,methods = mixture(test[2*i-2:2*i],meta,tables,audio,db,r)
            assert list(base)==expected[i,"base"]
            critical = []
            for name,(full,changes) in zip(("recent","level"),methods.values()):
                assert list(full)==expected[i,name]
                critical.append({k for k,d in changes.items() if d.any()})
                delta = np.stack(list(changes.values()))
                effects = delta.sum(axis=1)
                net = full.sum()-base.sum()-effects
                print(i,name,len(changes),*full,
                      *(n for d in delta.T for n in ((d>0).sum(),(d<0).sum())),
                      len(critical[-1]),max(0,effects.max()),max(0,-effects.min()),net.min(),net.max())
            (x,u),(y,v) = methods.values()
            differences = [(x-y-u.get(j,0)+v.get(j,0)).sum() for j in u.keys()|v.keys()]
            print(i,"shared",len(u.keys()&v.keys()),len(set.intersection(*critical)),
                  len(set.union(*critical)),min(differences),max(differences))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
