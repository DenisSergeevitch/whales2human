"""T-789. Compare the four post hoc leads with one another and with other dates."""
from decimal import Decimal
from itertools import combinations
from math import ceil
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_order import candidates, catalogue, read, scan, SHA, wham
from quietjoin_outside import full, lengths, shared
from quietjoin_return import templates, scores, slide


FILES = (1368,1369,1392,1404)


def main(root,dominica,workbook):
    wav = root/"S07"
    retag = root/"S19A/retag.csv"
    calls,_,_ = catalogue(dominica,retag)
    rates,pairs = candidates(calls,wav)
    extended = full(workbook)
    numbered = {}
    for name,data,hits in [("S01",calls,pairs),("FULL",extended,lengths(extended,rates,wav))]:
        located = scan(data,rates,hits,1)|scan(data,rates,hits,-1)
        for i in FILES:
            (k,) = [k for j,k in located if i==j]
            print("ordered",name,i,k,data[k][0])
            if name=="S01":
                numbered[i] = k
    t,_ = templates(root)
    rows = read(retag,SHA)
    starts,waves,passing = {},{},{}
    for i in FILES:
        fs,x = wham.pcm(wav,i)
        assert fs==120000
        waves[i] = x
        z = scores(x,fs)
        passing[i] = {}
        for label,g in t.items():
            hits = slide(g,fs,*z)[3]
            if len(hits):
                passing[i][label] = set(hits)
                print("March 31",i,label,len(hits),min(hits),max(hits))
        matches = [(n,row) for n,row in enumerate(rows,2)
                   if int(row["codaNUM2018"])==numbered[i]]
        print("annotations",i,len(matches))
        for n,row in matches:
            tag,start = row["Tag"],Decimal(row["TsTo"])
            starts[i] = tag,start
            g = [Decimal(row[f"ICI{k}"]) for k in range(1,int(row["nClicks"]))]
            for order,sequence in [("forward",g),("reversed",g[::-1])]:
                _,best,anchor,hits = slide(sequence,fs,*z)
                offsets = np.rint(np.cumsum([0.,*map(float,sequence)])*fs).astype(int)
                fixed = min(z[0][fs//2-z[2]+offsets])
                print("catalogue",i,n,tag,start,len(g)+1,order,"fixed",fixed,
                      "best",best,"at",anchor,"positions",len(hits))

    groups = wham.components(wav)
    for i,j in combinations(FILES,2):
        links = set(shared(waves[i],waves[j],ceil(fs*.05)))
        group, = [g for g in groups.values() if i in g]
        print("pair",i,j,"links",sorted(links),"same component",j in group)
        for shift,length in sorted(links):
            assert j in group and shift==group[j]-group[i]
            if i in starts and j in starts and starts[i][0]==starts[j][0]:
                error = shift/fs-float(starts[j][1]-starts[i][1])
                print("lag",i,j,error,abs(error)<=.001)
            for label in sorted(passing[i].keys() & passing[j].keys()):
                common = passing[i][label].intersection(pos+shift for pos in passing[j][label])
                print("shared starts",i,j,label,len(common))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
