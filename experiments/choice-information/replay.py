"""Repeat the finite designs, independent checks and optional empirical inventory."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

for name in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS","MKL_NUM_THREADS"):
    os.environ[name]="1"

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import numpy as np
import scipy
import adaptive
import attain
import blind
import check_audit
import formal
import gate
import horizon
import power
import renew
import timing
import tight
import upper
import windows
from windows import ensure


def dump(file,obj):
    file.write_text(json.dumps(obj,allow_nan=False,sort_keys=True,indent=2)+"\n")


def compile_core(tmp):
    cxx=shutil.which("clang++") or shutil.which("g++")
    ensure(cxx,"C++17 compiler with unsigned __int128 required")
    for stem in ("chord","attain","quarter"):
        subprocess.run([cxx,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(stem+".cpp")),
                        "-o",str(tmp/stem)],check=True,cwd=tmp,timeout=120)
    return subprocess.check_output([cxx,"--version"],text=True).splitlines()[0]


def binomial():
    out={}
    worst=0.
    for d in [F(1,40),F(1,20),F(1,10)]:
        n=power.first(d)
        data=[power.pack(i,d)for i in sorted({n-1,n,289,342,366,408,433,596,617,642})]
        for v in data:
            second=check_audit.bin_check(v['n'],float(d))
            worst=max(worst,abs(second-v['power']))
        out[str(d)]=dict(n_min=n,points=data)
    ensure(worst<1e-10,"Direct binomial tail mismatch")
    low=upper.tail(433,9,F(1,100))
    hit=upper.tail(433,9,F(6,100))
    ensure(low<F(1,20) and hit>F(4,5),"Absolute-shift counterexample")
    out["rare"]={"n":433,"cut":9,"size":float(low),"power":float(hit)}
    return out,worst


def odds(tmp,counts):
    bounds=tight.sandwich(tmp/"chord",k=768)
    span=tight.summary(bounds,counts)
    ensure((span["fails_through"],span["passes_by"])==(613,614),"Grid did not decide")
    for n,(lower,ceiling,j) in bounds.items():
        ensure(0<=lower<=ceiling<=1,"Invalid enclosure")
    for n in counts:
        if n in bounds:
            ensure(power.best(n)[2]<=bounds[n][1],"Binomial witness exceeds upper bound")
    outer=adaptive.report(tmp/"chord",counts,768)
    ensure(outer["excluded_through"]>=596,"Simpler outer grid")
    cert=upper.cap()
    ensure(cert["integer"]==712380379 and cert["increments"]==432073438 and
           cert["step_upper"]=="1122819/1073741824" and cert["t"]=="161051/59049" and
           cert["k"]==192 and cert["R"]==80 and F(cert["cap"])<F(4,5),"Lean inputs")
    simple=upper.witness()
    policy=attain.witness(tmp/"attain")
    ensure(F(policy["power_lower"])>F(4,5),"Failed policy")
    return {"gamma":"11/9","grid":span,"outer_check":outer,"price_certificate":cert,
            "binomial_witness":simple,"policy_witness":policy}


def missing(tmp):
    # The quarter checker computes lower masses on the whole lattice, with
    # any lost probability charged in the adverse direction.
    lines=subprocess.check_output([str(tmp/"quarter")],text=True,timeout=150).splitlines()
    quarter=[list(map(int,line.split())) for line in lines]
    ensure([r[:2] for r in quarter]==[[20,802],[22,802]],"Extrema count")
    ensure(quarter[0][2]<500000000 and quarter[1][4]>8000000000,"Quarter rule")
    half=[blind.endpoint(k) for k in (10,11)]
    data={"half":half,"quarter":quarter,"impossible":[blind.impossible(n) for n in (677,800)]}
    other={}
    for k in (677,800):
        v=check_audit.support_bound(k)
        u=data["impossible"][int(k==800)]
        loss=1-u["mass_counted"][0]/1e10
        ensure(v<=u['upper'][1]/1e10+1e-10 and
               v>=u['upper'][0]/1e10-loss-1e-10,"Weighted overlap control")
        other[str(k)]=v
    for n in (678,801):
        r0=check_audit.fourier(n,.50)
        r1=check_audit.fourier(n,.55)
        hi=half[0]["extreme"][1] if n==678 else quarter[0][2]
        lo=half[1]["extreme"][0] if n==678 else quarter[1][4]
        ensure(0 <= hi/1e10-r0['upper'] < 1e-8 and 0 <= r1['lower']-lo/1e10 < 1e-8,
               "Fourier agreement")
        ensure(r0['count']==r1['count']==n+1,"Endpoint count")
        other[str(n)]=[r0,r1]
    return data,other


def empirical(root):
    import recount
    import verify_schedule
    rows=list(windows.dominica(root))+list(windows.may(root))
    inv=windows.totals(rows)
    hor={mode:horizon.best(rows,mode,report) for mode,report in inv.items()}
    arm=renew.evaluate(rows,inv)
    clock=timing.run(rows,inv)
    verify=recount.verify(root,inv)
    verify.update(verify_schedule.check(root,hor,arm))
    return {"inventory":inv,"horizons":hor,"renewal":arm,"clock":clock},verify


EMPIRICAL_KEYS=("schedules","schedule_details","clocks","clock_omissions",
                "first_millis","earlier_end","renewal_details")


def receipt(report):
    a=report["audits"]
    o=report["odds"]
    out={"balanced":{d:v["n_min"] for d,v in report['binomial'].items() if "n_min" in v},
         "adaptive":[o["grid"]["fails_through"],o["grid"]["passes_by"]],
         "power_enclosures_1e10":o["grid"]["bounds"],
         "audit_half_1e10":[v["extreme"] for v in a["half"]],
         "audit_quarter_1e10":a["quarter"],
         "impossibility_1e10":[v["upper"] for v in a["impossible"]]}
    if 'empirical' in report:
        e=report["empirical"]
        out["schedules"]={}
        out["schedule_details"]={}
        for k,v in e["inventory"].items():
            t=v["total"]
            g=e['horizons'][k]
            out["schedules"][k]=[t['windows'],t['responding'],t['oracle'],
                v['without_largest']['oracle'],g['max_packed'],g['any_horizon_distinct']]
            out["schedule_details"][k]={
                "largest":v["largest"], "cues":t["cues"],
                "cues_without_largest":v["without_largest"]["cues"],
                "cues_by_day":{d:row["cues"] for d,row in v["days"].items()},
            }
        out["clocks"]={}
        out["clock_omissions"]={}
        for k,v in e["clock"].items():
            grid=v["grid"]
            out["clocks"][k]=[grid[ms]["n"] for ms in sorted(grid,key=int)]
            out["clock_omissions"][k]={ms:[z["largest"],z["without"]] for ms,z in grid.items()}
        out["first_millis"]={k:v["first_ms"] for k,v in e["clock"].items() if "first_ms" in v}
        out["earlier_end"]={}
        out["renewal_details"]={}
        for k,v in e["renewal"].items():
            keys=("fixed","best_fixed","distinct","onset","end","end1","restart")
            out["earlier_end"][k]=[v[what][j] for what in ("total","without_largest") for j in keys]
            detail={"largest_by_method":dict(v["largest_by_method"])}
            for scope in ("total","without_largest"):
                detail[scope]={j:n for j,n in v[scope].items()
                               if j=="cues" or j.endswith(("_issues","_stops"))}
            out["renewal_details"][k]=detail
    return out


def compute(tmp,root=None):
    meta={"compiler":compile_core(tmp),"python":platform.python_version(),
          "numpy":np.__version__,"scipy":scipy.__version__}
    data={}
    if root is not None:
        data["empirical"],meta["inventory"]=empirical(root)
    data["binomial"],meta["other_binomial_max_error"]=binomial()
    points=[1,2,153,236,238,272,289,342,350,353,363,366,405,408,429,433,452,500,533,574,
            577,596,611,612,613,614,615,616,617]
    data["odds"]=odds(tmp,points)
    data["audits"],meta["separate_recheck"]=missing(tmp)
    for k in (613,614,616,617,677,678,800,801):
        z=gate.screen(k)
        audits=z["independent_match_with_90_percent_readable"]
        for cell,n,status in ((z["adaptive_conditional_odds_11_over_9"],614,"rule_out"),
                              (z["independent_match_50_to_55_percent"],617,"rule_out"),
                              (audits["random_half_of_missing"],678,"no_uniform_guarantee"),
                              (audits["random_quarter_of_missing"],801,"no_uniform_guarantee")):
            ensure(cell["status"]==(status if k<n else "inconclusive"),"Count screen")
    return data,meta


def save_inventory(folder,e):
    with (folder/"schedules.csv").open("x",newline="")as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow("mode date rows triggers B_onsets fixed_windows fixed_positive_time hindsight_windows".split())
        for mode,v in e["inventory"].items():
            for day in [*v["days"],"total","without_largest"]:
                r=v[day]if day in v else v["days"][day]
                w.writerow([mode,day,*[r[k]for k in ("rows","cues","onsets","windows","responding","oracle")]])
    with (folder/"alternate.csv").open("x",newline="")as f:
        w=csv.writer(f,lineterminator="\n")
        keys=("fixed","best_fixed","distinct","onset","end","end1","restart")
        w.writerow(["grouping","donor","exclude","scope",*keys])
        for k,v in e["renewal"].items():
            for what in ("total","without_largest"):
                w.writerow([*k.split('/'),what,*[v[what][j] for j in keys]])


def main():
    if not __debug__:
        raise SystemExit("Use Python without -O")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path,help="new output directory")
    p.add_argument("--data",type=Path,help="external root containing S19A and S04")
    p.add_argument("--lean-bin",type=Path,help="directory containing Lean 4.33.1 and leanchecker")
    p.add_argument("--fresh",action="store_true",help="replay dependencies as well")
    args=p.parse_args()
    ensure(not args.out.exists(),"Use a new output directory")
    ensure(not args.fresh or args.lean_bin is not None,"--fresh requires --lean-bin")
    with TemporaryDirectory() as tmp:
        report,receipt_data=compute(Path(tmp),args.data)
    receipt_data["lean"]=formal.build(args.lean_bin,args.fresh) if args.lean_bin else "not requested"
    reduced=receipt(report)
    golden=json.loads((HERE/"expected.json").read_text())
    if args.data is None:
        for k in EMPIRICAL_KEYS:
            del golden[k]
    ensure(reduced==golden,"Unexpected numerical or count result")
    args.out.mkdir(parents=True)
    dump(args.out/"report.json",report)
    dump(args.out/"verification.json",receipt_data)
    dump(args.out/"summary.json",reduced)
    if args.data is not None:
        save_inventory(args.out,report["empirical"])
    pieces=sorted(args.out.iterdir())
    (args.out/"SHA256SUMS").write_text("".join(
        hashlib.sha256(f.read_bytes()).hexdigest()+"  "+f.name+"\n" for f in pieces))
    print("OK. Minimum counts",reduced["balanced"],"adaptive",reduced['adaptive'],
          "half-audit 678, quarter-audit 801.",
          "Schedules verified." if args.data else "No schedules requested.",
          "24 proof statements verified." if args.lean_bin else "No Lean check requested.")


if __name__=="__main__":
    main()
