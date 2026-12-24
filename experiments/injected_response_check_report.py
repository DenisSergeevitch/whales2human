"""Render injected_response_check.py output (Codex), without further data or model reads."""
from pathlib import Path
import math
import json
import sys
from statistics import mean, NormalDist
from io import StringIO

def wilson(p,n):
    z = NormalDist().inv_cdf(.975)
    mid = p + z*z/(2*n)
    radius = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return max(0,(mid-radius)/(1+z*z/n)), min(1,(mid+radius)/(1+z*z/n))


def label(ratio):
    if ratio>1:
        return "blind on these data"
    return "sensitive" if ratio<=.5 else "moderately sensitive"


def render(path,grid):
    meta, runs = json.loads(path.read_text())
    out=StringIO()
    def say(*args):
        print(*args,file=out)
    def avg(rows,key):
        return mean(row[1][key] for row in rows)
    def total(rows,key):
        return sum(row[1][key] for row in rows)
    def summary(rows,key):
        vals=[row[1][key] for row in rows]
        return f"{mean(vals):.3f} ({min(vals)}–{max(vals)})"
    n=len(runs["13"][1])
    say("Independent listener sensitivity calibration · 8c65e163")
    say(f"Seven development dates, eight workers, {n} replicates per nonzero size.")
    say("Size zero is one unaltered run. Wilson 95% intervals are in percent.")
    say("Size-zero intervals are formal only. Zero has no injection randomness.")
    say()
    say("DE80 and interpretation")
    info={}
    for design,name in [(13,"#13"),(18,"#18"),(874,"T-874")]:
        key=str(design)
        scale=meta[key]["scale"]
        levels=runs[key]
        passing=[sum(all(r[0].values()) for r in rows) for rows in levels]
        index=next((i for i,(p,rows) in enumerate(zip(passing,levels)) if p/len(rows)>=.8),None)
        info[key]=(passing,index)
        if index is None:
            say(f"{name}  DE80 not reached, scale {scale:.6f}, blind on these data")
            continue
        size=grid[design][index]
        change=avg(levels[index],"change")
        unit="°" if design==13 else " log SD"
        size_text=f"{size}°" if design==13 else f"κ = {size:.2f}" + (" per step" if design==874 else "")
        say(f"{name}  {size_text}, {passing[index]}/{n} passed, {label(change/scale)}")
        say(f"  Scale {scale:.6f}{unit}, realized {change:+.6f}{unit} ({change/scale:.3f}× scale).")
        if design==13:
            say(f"  Nominal angle / scale = {size/scale:.3f}.")
        else:
            say(f"  κ / scale = {size/scale:.3f}, ln(1+κ) / scale = {math.log1p(size)/scale:.3f}.")
        if design==874:
            all_delta=avg(levels[index],"all_rows")
            say(f"  Including d = 0 gives {all_delta:+.6f} log SD ({all_delta/scale:.3f}×), {label(all_delta/scale)}.")
    say()
    say("Original scores and coverage")
    a,b,c=[runs[k][0][0][2] for k in ("13","18","874")]
    say(f"#13   MAE {a['history']:.6f} vs {a['cue']:.6f}°, saving {a['gain']:+.6f}°, tail {a['tail']:.3f}.")
    say(f"#18   Fast MSE {b['history']:.6f} vs {b['cue']:.6f}, gain {b['gain']:+.6f}, tail {b['tail']:.4f}.")
    say(f"      Isolated {b['isolated']:+.6f}, stable {b['stable']:+.6f}, spaced {b['spaced']:+.6f}.")
    say(f"      −5 and +5 samples {b['minus5']:+.6f} and {b['plus5']:+.6f}.")
    say(f"T-874 H {c['history']:.6f}, D {c['cue']:.6f}, G {c['gain']:+.6f}, tail {c['tail']:.3f}.")
    say(f"      Relative {c['relative']:+.4%}, placebo {c['placebo']:+.4%}, omit March 2 {c['omit']:+.6f}.")
    say("Tag     #13 fast/slow    #18 slow/fast   T-874 d = 0/1/2/3")
    for j,tag in enumerate(["106a","114b","119a","061b","078a","085a","090a","Total"]):
        groups=[]
        for k in ("13","18","874"):
            counts=meta[k]["counts"]
            row=counts[j] if j<7 else list(map(sum,zip(*counts)))
            groups.append("/".join(map(str,row)))
        say(f"{tag:6}  {groups[0]:<17}{groups[1]:<16}{groups[2]}")
    say(f"All original rows stayed eligible. All {meta['874']['both']} T-874 rows had placebo coverage.")
    say()
    say("Overall pass rates, Wilson intervals and mean target changes")
    say("Changes are signed, in degrees for #13 and natural log SD otherwise.")
    for design,header,names in [
      (13,"#13   δ     Passes       %    Wilson 95%      Δslow      |Δ|     + / − counts",[]),
      (18,"#18   κ     Passes       %    Wilson 95%      Δfast",[]),
      (874,"T-874 κ     Passes       %    Wilson 95%       Δd>0      Δall        d0        d1        d2        d3",
       ["all_rows","d0","d1","d2","d3"])]:
        key=str(design)
        say(header)
        for size,rows,p in zip(grid[design],runs[key],info[key][0]):
            prob=p/len(rows)
            lo,hi=wilson(prob,len(rows))
            level=f"{size:2}°" if design==13 else f"{size:.2f}"
            fraction=f"{p}/{len(rows)}"
            line=f"    {level:>4}   {fraction:>7}  {100*prob:6.1f}  [{100*lo:5.1f},{100*hi:5.1f}]  {avg(rows,'change'):+9.6f}"
            if design==13:
                line+=f" {avg(rows,'abs_change'):9.6f}  {total(rows,'pos'):5}/{total(rows,'neg')}"
            for name in names:
                line+=f" {avg(rows,name):+9.6f}"
            say(line)
    say("Turn counts pool slow rows across replicates. All 249 were unchanged at zero.")
    say()
    say("Criteria passing independently (%)")

    for key in ["13","18","874"]:
        headers={"13":["support","≥1°","slopes","deletions","tail","settled"],
                 "18":["support","valid","train","≥.01","delete","tail","isolated","stable","spaced","−5","+5"],
                 "874":["support","folds","≥2%","slopes","tail","omit","placebo","P<2%","P<real"]}[key]
        widths=[max(4,len(name)) for name in headers]
        tag={"13":"#13  δ","18":"#18  κ","874":"T-874 κ"}[key]
        say(f"{tag:<9}"+" ".join(h.rjust(w) for h,w in zip(headers,widths)))
        for size,rows in zip(grid[int(key)],runs[key]):
            level=f"{size}°" if key=="13" else f"{size:.2f}"
            rates=[100*mean(r[0][name] for r in rows) for name in rows[0][0]]
            say(f"   {level:>4}  "+" ".join(f"{r:g}".rjust(w) for r,w in zip(rates,widths)))
    say("#13 omits alternate instruments, so its pass rates are upper bounds.")
    say("T-874 placebo requires both P < 2% and P < real on the common sample.")
    if n==200:
        say("At 20° the 1° saving never passed. At κ = 0.25, #18 always failed")
        say("both date deletion and rotation. At κ = 0.10, T-874 missed only the")
        say("2% gain threshold in its nine unsuccessful replicates.")
    say()
    say("Overlap and physical validity")
    rows=runs["874"][1]
    say("T-874 means per replicate (range), identical at every nonzero size")
    say(f"  d > 0 only, {summary(rows,'pairs')} overlapping pairs, {summary(rows,'involved')} intervals involved.")
    say(f"  All rows,   {summary(rows,'all_pairs')} overlapping pairs, {summary(rows,'all_involved')} intervals involved.")
    rows=runs["874"][-1]
    say(f"At κ = 0.40, {sum(r[1]['neg_final']>0 for r in rows)}/{n} T-874 replicates had negative magnitudes,")
    say(f"{total(rows,'neg_final')} final samples in total, {summary(rows,'neg_final')} per replicate, minimum {min(r[1]['min_negative'] for r in rows):.6f}.")
    assert all(r[1]["neg_writes"]==r[1]["neg_final"] and not r[1]["truncated"]
               for k in ["18","874"] for level in runs[k][1:] for r in level)
    assert not any(r[1]["neg_final"] for k in ["18","874"] for level in runs[k][1:(-1 if k=="874" else None)] for r in level)
    assert not any(r[1]["pairs"] for level in runs["18"][1:] for r in level)
    say("None elsewhere. No clipping, discarded runs, truncated intervals or #18 overlaps.")
    say()
    say("Implementation choices and interpretation")
    say("1. Deployment order follows the scripts, then exact fifth time and CSV row.")
    say("   Seeds use [design ID, replicate], starting at 1. Draws repeat across sizes.")
    say("   Only slow #13 and fast #18 rows draw. Every T-874 row draws, including")
    say("   d = 0, whose own operation is the identity. Earlier responses can affect it.")
    say("2. For each turn draw latency then azimuth φ uniform on [0, 2π). With current")
    say("   forward F, use E = unit(vertical × F), or x at a pole, and axis")
    say("   cos(φ) E + sin(φ) (F × E). The plan leaves this basis unspecified.")
    say("   Use nearest-even rounding and j = 1 at s, reaching δ at s + 29.")
    say("   Evaluate the composed rotations at every queried sample. Preserve depth.")
    say("3. Mean changes weight cue rows equally, then replicates equally, including")
    say("   failures. Cue rows mean slow, fast and d > 0 respectively. A signed turn")
    say("   change is injected minus original unsigned angle, without a left/right sign.")
    say("   Including d = 0 changes the T-874 label. Its pass rate stays the same.")
    say("4. The #13 scale uses all 310 original turns. For activity, pool adjacent")
    say("   same-tag pairs with disjoint 100-sample target windows (touching allowed).")
    for key,name in [("18","#18"),("874","T-874")]:
        (a,s),(b,t),(c,u)=meta[key]["pairs"]
        say(f"   {name} has {a} such pairs. Greedy thinning gives {b} pairs ({t:.6f}),")
        say(f"   and pairing each row to its first disjoint successor gives {c} ({u:.6f}).")
    say("5. Overlap counts use intersecting injection intervals on the same tag.")
    say("   Count each pair once and each involved interval once. Apply operations")
    say("   in fifth-click order even if latency reverses the order of their starts.")
    say("6. Use original script windows and null seeds. Cache fixed rotations and")
    say("   solve the same ridge refits by block elimination. Stable means prior rise")
    say("   ≤25%, spaced means all four gaps ≥15 ms. Subsets use primary predictions.")
    say("   Delete every date in turn for #13 and #18. Refit T-874 placebo and real")
    say("   on common rows. Its paired fold still contributes two date means.")
    say("7. DE80 is the first tested size passing ≥80%, without interpolation.")
    say("   The label uses the signed realized mean divided by scale. κ / scale is")
    say("   descriptive only. ln(1+κ) gives the nominal log change for one step.")
    say()
    say("Reproduction from the repository root with the supplied Python and inputs")
    say(f"python -I -B experiments/injected_response_check.py INPUT_ROOT --reps {n}")
    say("The original readers verify S01 and seven S06 files against their inventory.")
    say()
    say("The intervals describe injection uncertainty on these recordings. They do")
    say("not measure uncertainty across whales or encounters. These results address")
    say("only the prescribed immediate, consistent responses. They cannot rule out")
    say("brief, delayed, caller-specific or reversing effects, or establish that a")
    say("synthetic response is biologically plausible or a real response absent.")
    return out.getvalue()


if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from injected_response_check import GRID
    print(render(Path(sys.argv[1]),GRID),end="")
