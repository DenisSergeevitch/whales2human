"""Plot held-block gains without representing individual minutes as replicates."""
from pathlib import Path
import json
from html import escape

root=Path(__file__).resolve().parent
a,b=[json.loads((root/(file+".json")).read_text())["primary"] for file in ("events","before")]
navy="#153749"
muted="#536c7a"
blue="#236a8b"
orange="#b14b20"
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="685" viewBox="0 0 1000 685">',
   '<title>Seven held blocks and the value of the other tag’s recent buzz mark</title>',
   '<g font-family="Helvetica,Arial,sans-serif">']


def rect(x,y,w,h,color):
    s.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>')


def text(x,y,msg,size=15,color=navy,weight=400,align="start"):
    s.append(f'<text x="{x:.2f}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{align}">{escape(str(msg))}</text>')


def format_gain(num):
    return f"{num:+.3f}%".replace("-","−")


rect(0,0,1000,685,"white")
text(36,43,"Did the other whale’s buzz improve the forecast?",29,navy,700)
text(37,76,"Predicting the magnitude of change in vertical speed over one minute, Norway, 2005–2019.",18,muted)
text(37,112,"Each row holds out a full deployment group. The baseline includes the recipient’s own recent mark.",16,muted)
text(37,143,"Change in mean squared error, expressed as a gain. Negative values mean worse predictions.",16,muted)
for k,(x,label,color) in enumerate([(470,"History to issue",orange),(846,"History ends 3 min earlier",blue)]):
    text(x-85,188,label,18,color,700,"middle")
    for t in (0,-.2,-.4,-.6):
        rect(x+363*t,220,1,326,"#ccd9dc" if t else "#7894a0")
        text(x+363*t,212,f"{t:.1f}".replace("-","−")+"%",13,muted,400,"middle")
text(37,211,"Tag group",15,navy,700)
text(209,211,"Minutes¹",15,navy,700,"end")
blocks=["199","182","186","241","244","254","259"]
for i,(k,name) in enumerate(zip(blocks,["2005 · 199","2017 · 182","2017 · 186","2019 · 241","2019 · 244/245","2019 · 254/255","2019 · 259"])):
    y=245+i*46
    if k=="241":
        rect(27,y-22,176,35,"#e4f2ee")
    text(37,y+1,name,16,navy,700 if k=="241" else 400)
    text(210,y+1,a["folds"][k]["n"],16,navy,400,"end")
    for x,study,color in [(470,a,orange),(846,b,blue)]:
        row=study["folds"][k]["loss"]
        gain=(1-row[5]/row[4])*100
        assert -.60<gain<0
        rect(x+363*gain,y-14,-363*gain,17,color)
        text(x+16,y+1,format_gain(gain),16,color,700)
rect(32,551,930,1,"#abbfc7")
text(37,584,"Equal-block gain",18,navy,700)
for x,study,color in [(470,a,orange),(846,b,blue)]:
    text(x+16,584,format_gain(100*study["comparisons"]["A_given_B"]["gain"]),18,color,700)
text(37,618,"¹ Minutes in the first analysis. The earlier cutoff changes eligibility and the reference speed.",15,muted)
text(37,643,"Group 241 has the best evidence of proximity. Sound arrival at an individual whale remains unknown.",15,muted)
text(37,668,"Exploratory analysis of marked feeding buzzes. Social codas require a separate test.",15,muted)
s.append("</g></svg>")
(root/"comparison.svg").write_text("\n".join(s)+"\n")
