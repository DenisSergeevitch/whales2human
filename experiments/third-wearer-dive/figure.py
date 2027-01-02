"""Plot measured pressure intervals and retrospective reference rates."""
import csv
from collections import defaultdict
from html import escape
import json
from pathlib import Path

here = Path(__file__).resolve().parent
event = json.loads((here / "pressure.json").read_text())["event"]
refs = json.loads((here / "recovery.json").read_text())
ink, muted, teal, amber = "#102f45", "#496576", "#08786c", "#a74408"
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="800" viewBox="0 0 1040 800">',
       '<title>One coda landmark, three pressure histories and nine comparison blocks</title>',
       '<g font-family="Helvetica,Arial,sans-serif">']


def rect(x, y, w, h, color):
    out.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>')


def label(x, y, s, size=16, color=ink, bold=400, align="start"):
    out.append(f'<text x="{x:.2f}" y="{y}" fill="{color}" font-size="{size}" '
               f'font-weight="{bold}" text-anchor="{align}">{escape(s)}</text>')


def x(sec):
    return 256 + sec * 0.6


rect(0,0,1040,800,"white")
label(38,40,"Two whales had started diving. A third was coming up.",28,ink,700)
label(39,70,"Dominica  /  31 March 2015     •     Deep dives span the 5 m crossings and reach at least 200 m.",16,muted)
rect(x(360),116,x(1080)-x(360),188,"#e3f3ea")
label(x(720),107,"6–18 minute window",16,teal,700,"middle")
label(x(0),107,"First marked click",16,amber,700,"middle")
for i in [-2,0,3,6,9,12,15,18,20]:
    rect(x(i*60),116,1,190,"#d4e0e5")
    label(x(i*60),326,str(i).replace("-","−"),14,muted,400,"middle")
for key, name, y in (("A","PINCHY",144),("B","FORK",200),("C_wide","Tag C",256)):
    e=event[key]
    label(38,y+19,name,17,ink,700)
    if key!="C_wide":
        near,far=e["since_start"]
        assert e["until_end"][0]>1200
        rect(x(-far),y,x(-near)-x(-far),26,"#84aabe")
        rect(x(-near),y,x(1200)-x(-near),26,ink)
        label(x(70),y+18,f"Began {near:.0f}–{far:.0f} s before the mark",15,"white")
    else:
        lo,hi=e["until_end"]
        a,b=e["until_next"]
        with (here.parent / "inputs" / "dives.csv").open(newline="") as src:
            nxt,=[r for r in csv.DictReader(src) if r["tag"]=="sw15_090c"
                  and int(r["start_s"])==e["next_start"]]
        assert a+int(nxt["end_s"])-e["next_start"]>1200 and int(nxt["max_depth_m"])>=200
        assert e["since_start"][0]>120
        rect(x(-120),y,x(lo)-x(-120),26,teal)
        rect(x(lo),y,x(hi)-x(lo),26,"#92c6b5")
        rect(x(a),y,x(b)-x(a),26,"#92c6b5")
        rect(x(b),y,x(1200)-x(b),26,teal)
        label(x(80),y+18,f"Previous dive ended +{lo:.0f}–{hi:.0f} s",15,teal,700)
        label(x(b)+14,y+18,"Next dive +11m31s to +11m53s",15,"white")
rect(x(0)-1,116,2,188,"#d76c25")
label(38,356,"Minutes from the mark on A and B. Pale edges show timing ranges. Sound arrival at C is unknown.",16,muted)
rect(38,380,964,1,"#d7e3e7")
label(38,416,"How often does this timing occur on other dates?",24,ink,700)
label(39,444,"Reference marks placed 30–52 s before each return to 5 m. No acoustic selection. Each row is a date block.",16,muted)
groups=defaultdict(list)
for r in refs["records"]:
    groups[r["block"]].append(r["robust"])
for i,(date,values) in enumerate(sorted(groups.items())):
    y=468+i*28
    label(38,y+13,date,15,muted)
    rect(184,y,638,15,"#edf3f5")
    rect(184,y,638*sum(values)/len(values),15,teal)
    label(905,y+13,f"{sum(values)} / {len(values)}",15,ink,700,"end")
    label(992,y+13,f"{sum(values)/len(values):.0%}",15,muted,400,"end")
s=refs["summary"]
label(38,748,f'{s["hits"]} of {s["episodes"]} reference intervals fit the window across all tested offsets.',19,ink,700)
label(38,777,"The return time is known retrospectively. This comparison cannot measure a signal effect.",16,muted)
out.append('</g></svg>')
(here / "timing.svg").write_text("\n".join(out)+"\n")
