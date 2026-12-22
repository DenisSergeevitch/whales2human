"""Independently reconstruct scored clocks with decimal CSV and refit via lstsq."""
import ast,csv,hashlib,math,sys
from decimal import Decimal
from pathlib import Path
import numpy as np

def main():
    data=Path(sys.argv[1])
    assert hashlib.sha256(data.read_bytes()).hexdigest()=="1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    with data.open(newline="",encoding="utf-8-sig") as stream:
        records=dict(enumerate(csv.DictReader(stream),2))
    blocks={}; current=None
    for line in Path(sys.argv[2]).read_text().splitlines():
        if line.startswith("lead "):
            current=int(line.split()[1]); blocks[current]=[]
        if line.startswith("DETAIL "):
            blocks[current].append(ast.literal_eval(line[7:]))
    for lead,rows in blocks.items():
        xs=[]; ys=[]; dates=[]; seen=set()
        for date,rec,role,bi,ai,zi,history,cue,target in rows:
            b,a,z=(records[i] for i in (bi,ai,zi))
            assert {b["REC"],a["REC"],z["REC"]}=={rec}
            assert int(b["Whale"])==int(z["Whale"])==1 and int(a["Whale"])==role>1
            assert zi not in seen; seen.add(zi)
            start=lambda r:Decimal(r["TsTo"])
            gaps=lambda r:[Decimal(r["ICI"+str(i)]) for i in range(1,int(r["nClicks"]))]
            elapsed=Decimal(0); observed=[]
            for g in gaps(a):
                elapsed+=g
                if elapsed>1: break
                observed.append(g)
            assert len(observed)>=3 and start(b)+sum(gaps(b))<start(a)
            assert Decimal(lead)/1000<start(z)-start(a)-1<=8
            num=math.log(float(observed[-1]/observed[-2]))
            result=math.log(float(gaps(z)[1]/gaps(z)[0]))
            assert abs(num-cue)<2e-5 and abs(result-target)<2e-5
            reconstructed=[math.log(float(gaps(b)[1]/gaps(b)[0])),
                           math.log(float(gaps(a)[1]/gaps(a)[0])),
                           float(start(a)-start(b)),history[3],len(observed)+1]
            assert np.allclose(reconstructed,history,atol=2e-5)
            xs.append(history+[cue]);ys.append(target);dates.append(date)
        X=np.array(xs);Y=np.array(ys);D=np.array(dates)
        def cv(cols):
            losses=[]
            for d in sorted(set(D)):
                train=D!=d; test=~train
                a=X[train,:cols]; mean=a.mean(0); scale=a.std(0);scale[scale==0]=1
                a=(a-mean)/scale
                design=np.column_stack([np.ones(len(a)),a])
                penalty=np.column_stack([np.zeros(cols),np.sqrt(10)*np.eye(cols)])
                w=np.linalg.lstsq(np.vstack([design,penalty]),np.r_[Y[train],np.zeros(cols)],rcond=None)[0]
                predicted=w[0]+(X[test,:cols]-mean)/scale@w[1:]
                losses.append(np.mean(abs(predicted-Y[test])))
            return np.mean(losses)
        replay=(cv(5),cv(6))
        expected={250:(.09351435,.09230521),500:(.09785274,.09721716)}[lead]
        assert np.allclose(replay,expected,atol=1e-8),replay
        print(f"{lead} ms: {len(rows)} unique rows; baseline {replay[0]:.8f}; augmented {replay[1]:.8f}")
if __name__=="__main__": main()
