"""Print a self-contained SVG of the four comparisons with H. No plotting packages."""
from pathlib import Path

here = Path(__file__).resolve().parent
models = {p[0]:list(map(float,p[2:6])) for line in (here/"diagnosis.txt").read_text().splitlines()
          if (p:=line.split())[0] in ("C","G","near","rest")}
ink, muted, teal, amber = "#192f40", "#4b5e6d", "#006e70", "#b54710"


def x(v):
    return round(385 + v*54000, 2)


def text(a,b,s,size=16,color=ink,bold=400,anchor="start"):
    print(f'<text x="{a}" y="{b}" font-size="{size}" fill="{color}"'
          f' font-weight="{bold}" text-anchor="{anchor}">{s}</text>')


def line(a,b,c,d,color,width=1,extra=""):
    print(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{color}"'
          f' stroke-width="{width}" {extra}/>')


def day(a,b):
    print(f'<path d="M {a} {b-6} l 6 6 -6 6 -6 -6 Z" fill="{amber}"/>')


def estimate(a,b):
    print(f'<circle cx="{a}" cy="{b}" r="6" fill="{teal}"/>')


print('<svg xmlns="http://www.w3.org/2000/svg" width="940" height="418" viewBox="0 0 940 418">')
print('<title>Brier gain compared with history and setting</title>')
print('<desc>The other track gives no gain. The per-decision gain for a peak near the focal '
      'direction changes sign with equal weight for each date.</desc>')
print('<rect width="940" height="418" rx="12" fill="#f8fafb"/><g font-family="Arial, sans-serif">')
text(26,35,"How much did a peak at the empty beat help?",24,ink,700)
text(26,62,"Reduction in Brier error × 1,000. Positive values improve the forecast.",17,muted)
line(27,92,63,92,teal,3)
estimate(45,92)
text(74,98,"Each decision equal, 95% interval by week",16)
day(450,92)
text(465,98,"Each date equal",16)
line(651,92,682,92,muted,2,'stroke-dasharray="4 4"')
text(692,98,"Planned target for the cue",16)
for tick in (-2,0,1,2,4,6,8):
    a = x(tick/1000)
    line(a,124,a,367,muted if tick in (0,1) else "#d7dfe4",1.5 if tick==0 else 1,
         'stroke-dasharray="5 5"' if tick==1 else "")
    text(a,391,str(tick).replace("-","−"),16,muted,400,"middle")
text(26,143,"PLANNED COMPARISONS",14,muted,700)
text(26,272,"AFTER SCORING",14,muted,700)
line(26,247,914,247,"#d7dfe4")
for k,label,b in (("C","Other track",174),("G","Any peak",218),
                  ("near","Peak within 6° of B",303),("rest","Peak outside 6°",347)):
    v,lo,hi,d = models[k]
    text(26,b+6,label,18,ink,600)
    line(x(lo),b-4,x(hi),b-4,teal,3)
    for r in (lo,hi):
        line(x(r),b-10,x(r),b+2,teal,2)
    estimate(x(v),b-4)
    day(x(d),b+10)
    text(911,b+6,f"{1000*v:+.3f}".replace("-","−"),17,teal,600,"end")
print("</g></svg>")
