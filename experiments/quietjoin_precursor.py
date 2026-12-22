"""T-789. Test the preceding call and alternatives to a March 31 reading."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quietjoin_spectra as ref
from quietjoin_return import wham, scores, slide, templates


def gaps(row):
    return [Decimal(row[f"ICI{i}"]) for i in range(1,5)]


def overlap(wav, links, n, fs, hits, before, after):
    # Fixed tag-clock difference. Round the net distance just once.
    delta = Decimal(after["TsTo"])-Decimal(before["TsTo"])
    t = [int(((z-delta)*fs).to_integral_value(ROUND_HALF_DOWN))
         for z in accumulate(gaps(before),initial=Decimal(0))]
    assert max(t)<0
    times = hits[:,None]+np.array(t)
    seen = np.zeros_like(times,dtype=bool)
    found = seen.copy()
    group = links[n]
    for j in [n]+sorted(set(group)-{n}):
        rate,x = wham.pcm(wav,j)
        assert rate==fs and x.shape[1]==2
        data = scores(x,fs)
        assert data is not None
        strength,_,radius = data
        local = times+group[n]-group[j]-radius
        visible = (local>=0)&(local<len(strength))
        seen |= visible
        found[visible] |= strength[local[visible]]>=100
        if j==n:
            print("clip",n,len(hits),"visible",seen.sum(0),"passing",found.sum(0))
    print("group",sorted(group),"visible",seen.sum(0),"passing",found.sum(0),
          "all visible",seen.all(1).sum(),"all pass",found.all(1).sum(),
          "latest requested centre from first frame",int(times.max()+group[n]-min(group.values())))


def spectrum(root,n,key,row,anchors,library):
    fs,x = ref.channel(root,n)
    assert fs in (48000,ref.RATE)
    codes,labels,raw = library
    assert key in codes and key in labels
    runs = [library,(codes,labels,raw[:,::-1])]
    passed = [0,0]
    complete = 0
    for j in anchors:
        try:
            ref.windows(x,fs,int(j),row)
        except ValueError as e:
            if str(e)!="Incomplete window":
                raise
            continue
        complete+=1
        for k,cat in enumerate(runs):
            passed[k]+=all(ref.evaluate(n,fs,x,int(j),row,key,cat))
    print("spectrum",n,key,len(anchors),complete,*passed)
    return passed


def main(root):
    for path,pin in ref.HASHES.items():
        if sha256((root/path).read_bytes()).hexdigest()!=pin:
            raise ValueError(path)
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))
    returns,_ = templates(root)
    wav = root/"S07"
    wham.check(wav)
    catalogue = ref.library(root)
    assert not set([7256,6980,7270,5131]).intersection(catalogue[0])
    fixed = [(1258,56,4985),(1260,58,4987),(1368,187,5095),
             (1369,188,5096),(1392,190,5119)]
    for n,line,key in fixed:
        row = rows[line]
        assert row["Tag"]=="sw061b" and int(row["codaNUM2018"])==key
        fs,_ = ref.channel(root,n)
        spectrum(root,n,key,row,[fs//2],catalogue)
    leads = {"a":2032,"b":2317}
    for label,line in leads.items():
        assert rows[line]["Tag"]==rows[line+1]["Tag"]=="sw090"+label
        assert rows[line]["nClicks"]=="5"
    groups = wham.components(wav)
    links = {i:g for g in groups.values() for i in g}
    assert len(links)==1501
    counts = Counter()
    tests = defaultdict(list)
    spectra = [set(),set()]
    for n in range(1,1502):
        fs,x = wham.pcm(wav,n)
        if x.shape[1]!=2:
            counts["mono"]+=1
            continue
        data = scores(x,fs)
        if data is None:
            counts["zero"]+=1
            continue
        for label,line in leads.items():
            row = rows[line]
            seq = gaps(row)
            for k,g in enumerate([seq,seq[::-1]]+[seq[z:]+seq[:z] for z in range(1,4)]):
                result = slide(g,fs,*data)
                if result is None:
                    counts[label+" short"]+=1
                    break
                total,best,anchor,hits = result
                tests[label,k].append((best,n,anchor,total,len(hits)))
                if len(hits):
                    print("precursor",label,k,n,fs,len(hits),best,anchor)
                    if label=="a" and k==0:
                        passed = spectrum(root,n,6970,row,hits,catalogue)
                        for bucket,count in zip(spectra,passed):
                            if count:
                                bucket.add(min(links[n]))
        for case,seq in returns.items():
            result = slide(seq,fs,*data)
            if result is not None and len(result[-1]):
                line = leads[case[0]]
                print("return",case,n,fs)
                overlap(wav,links,n,fs,result[-1],rows[line],rows[line+1])
                counts[case]+=len(result[-1])
    print(counts)
    for test,stats in sorted(tests.items()):
        print(test,"eligible",len(stats),sum(z[3] for z in stats),
              "passing",sum(z[4]>0 for z in stats),sum(z[4] for z in stats),
              "best power/file/sample",*max(stats)[:3])
    print("components",spectra,"specific",len(spectra[0])==1 and not spectra[1])


if __name__=="__main__":
    main(Path(sys.argv[1]))
