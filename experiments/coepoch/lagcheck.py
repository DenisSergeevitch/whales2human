"""Audit click membership and coverage for mapped shared company pairs."""
from collections import defaultdict
import csv
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent


def audit(lag, folder):
    import duckdb
    db = duckdb.connect(config={"threads":2})
    groups = defaultdict(list)
    for (g,rec,i,j),kind,x,y in lag["sources"](folder):
        if kind!="context":
            groups[g].append((rec.split(".")[1],i,j,kind,x,y))
    totals, assigned, echoes, in_file = {}, defaultdict(list), defaultdict(int), defaultdict(int)
    echo_times = defaultdict(list)
    pairs = []
    for g, group in groups.items():
        name = lag["DEPLOY"][g]
        wanted = {r for r,*_ in group}
        for t in lag["transfer"].table(f"whales/{name}.csv.gz"):
            if t["recording"] in wanted:
                key = g,t["recording"],int(t["whale"])
                assert key not in totals
                totals[key] = int(t["clicks"])
        query = """select recording,whale,second,echo from read_parquet(?)
                   where recording in (select unnest(?)) order by second"""
        for r,i,t,echo in db.execute(query,[str(folder/(name+".parquet")),sorted(wanted)]).fetchall():
            if echo:
                in_file[g,r] += 1
                echo_times[g,r].append(round(t*1000000))
                echoes[g,r,i] += 1
            elif i>=0:
                assigned[g,r,i].append(round(t*1000000))
        for r,i,j,kind,x,y in group:
            ids = [(g,r,i),(g,r,j)]
            streams = [assigned[k] for k in ids]
            start,stop = max(s[0] for s in streams),min(s[-1] for s in streams)
            assert [x,y]==[[t for t in s if start<=t<=stop] for s in streams]
            counts = [[sum(2*t<start+stop for t in s),sum(2*t>=start+stop for t in s)]
                      for s in (x,y)]
            short = [sum(max(0,20-v) for v in c) for c in counts]
            lost = [totals[k]-len(assigned[k]) for k in ids]
            assert min(lost)>=0
            valid = stop-start>=60000000 and not any(short)
            assert valid == (lag["test"](x,y) is not None)
            if not valid:
                print("Excluded pair, sorted half counts",sorted(counts),
                      "total clicks missing",sum(lost),"deficit",sum(short))
                print("Post hoc, all file echoes inside early common half",
                      sum(start<=t and 2*t<start+stop for t in echo_times[g,r]))
            possible = stop-start>=60000000 and all(a<=b for a,b in zip(short,lost))
            pairs.append((g,kind,ids,valid,possible,len(x)+len(y)))
    db.close()
    for dev in (True,False):
        for subset in ("all","positive","excluded"):
            rows = [p for p in pairs if (p[0]=="2022")==dev and
                    (subset=="all" or subset==p[1] or (subset=="excluded" and not p[3]))]
            keys = {k for p in rows for k in p[2]}
            recs = {k[:2] for k in keys}
            yield dict(panel="development" if dev else "spent",subset=subset,
                       pairs=len(rows),eligible=sum(p[3] for p in rows),
                       optimistic_fixed=sum(p[4] for p in rows),
                       recordings=len(recs),tracks=len(keys),
                       summary=sum(totals[k] for k in keys),
                       assigned=sum(len(assigned[k])+echoes[k] for k in keys),
                       tracks_with_loss=sum(totals[k]>len(assigned[k])+echoes[k] for k in keys),
                       assigned_echo=sum(echoes[k] for k in keys),
                       recording_echo=sum(in_file[k] for k in recs),
                       pair_marks=sum(len(assigned[k]) for p in rows for k in p[2]),
                       pair_common=sum(p[5] for p in rows))


if __name__=="__main__":
    if len(sys.argv)>3:
        sys.path.insert(0,sys.argv[3])
    helper = Path(sys.argv[2]) if len(sys.argv)>2 else HERE
    results = list(audit(run_path(str(helper/"lag.py")),Path(sys.argv[1])))
    with (HERE/"lagcheck.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,results[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
