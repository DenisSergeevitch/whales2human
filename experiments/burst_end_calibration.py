"""External Kogia timing calibration. Never infer Physeter or listener identity."""
import argparse
import ast
import csv
import hashlib
import random
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, mean

PINS = {
    "coda_analogue_bursts.csv": "77c9dac8fb7034312f999f95be8c7ca59d36a1f4fcabfe45f98cb550caba5da0",
    "burst_response_pairs.csv": "8d8b4d44e2842d838635d9a916411c12caa136e8e22fbf6d08f7f5e0b0a7026d",
    "encounters_social_timing.csv": "3a8e89a12d141b1c86225a67d35a7e8e7d827e91fffd21288ac7b54e1f8dc542",
    "all_bursts_revised.csv": "1b7170fd862d064c76580b9f64d7bc001ba83ccaa1635c6b576aef34bda90b1e",
}

def read(folder, name):
    path = folder / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == PINS[name]
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

def parse(rows):
    for i, r in enumerate(rows):
        r.update(idx=i, start=float(r["t_start_s"]), end=float(r["t_end_s"]),
                 track=int(r["source_track"]), burst=int(r["burst_id"]))
        assert r["start"] <= r["end"]
    return rows

def groups(rows):
    out = defaultdict(list)
    for r in rows:
        out[r["encounter_id"]].append(r)
    return out

def rebuild(rows):
    pairs, ties = [], []
    for enc, grp in groups(rows).items():
        for a in grp:
            cand = [b for b in grp if b["track"] != a["track"] and
                    0 <= b["start"]-a["end"] <= 3]
            if not cand:
                continue
            earliest = min(b["start"] for b in cand)
            first = [b for b in cand if b["start"] == earliest]
            if len(first) != 1:
                ties.append((a, first))
            else:
                pairs.append((a, first[0]))
    return pairs, ties

def third(b):
    # Original, unfiltered intervals (not the filtered coda-analogue features).
    try:
        ici = ast.literal_eval(b["ici_ms"])
        assert len(ici) == int(b["n_clicks"])-1 and len(ici)>=2
        assert all(0 <= x <= 2000.000001 for x in ici)
        assert abs(sum(ici)/1000 - (b["end"]-b["start"])) <= .001
        return b["start"] + (ici[0]+ici[1])/1000
    except (ValueError, SyntaxError, AssertionError, TypeError):
        return None

def assess(a, b, grp):
    latency = b["start"]-a["end"]
    end = a["end"]
    assert 0 <= latency <= 3
    # Candidate must be a different track with its own end confirmable before issue.
    prior = [r for r in grp if r["track"] != a["track"] and end-3 <= r["end"] < end]
    nominated = None
    status = "not_late"
    if latency>2:
        if prior:
            last = max(r["end"] for r in prior)
            labels = {r["track"] for r in prior if r["end"]==last}
            if len(labels)==1:
                nominated = next(iter(labels))
                status = "right" if nominated==b["track"] else "wrong"
            else:
                status = "tie"
        else:
            status = "no_history"
    else:
        prior = []
    t3 = third(b)
    return dict(enc=a["encounter_id"], a=a["burst"], b=b["burst"], ai=a["idx"], bi=b["idx"],
                atrack=a["track"], btrack=b["track"], latency=latency, margin=latency-2,
                nomination=status, nominated="" if nominated is None else nominated,
                target_candidate=any(r["track"]==b["track"] for r in prior),
                third_within="" if t3 is None else t3<=end+3,
                third_at_issue="" if t3 is None else t3<=end+2,
                third_latency="" if t3 is None else t3-end)

def metrics(details, label):
    late=[r for r in details if r["margin"]>0]
    c=Counter(r["nomination"] for r in late)
    g=Counter(r["enc"] for r in details)
    largest=max(g,key=lambda e:(g[e],e))
    omit=[r for r in details if r["enc"]!=largest]
    print(label,"pairs",len(details),"recordings",len(g),"late",len(late),
          "early/equal",len(details)-len(late),"margin>0.1s",sum(r["margin"]>.1 for r in details),
          "median_latency",median(r["latency"] for r in details),
          "late_share",len(late)/len(details),"omit",largest,len(omit),sum(r["margin"]>0 for r in omit),
          "nomination",dict(c),"target in candidates",sum(r["target_candidate"] for r in late),
          "third missing",sum(r["third_within"]=="" for r in late),
          "third within",sum(r["third_within"] is True for r in late),
          "third already by issue",sum(r["third_at_issue"] is True for r in details),
          "third after horizon",sum(r["third_within"] is False for r in late),
          "verdict", "passes coverage" if len(late)/len(details)>=.8 else "FAILED coverage")
    # Descriptive file-block resampling only; animals/dates may recur.
    v=[(sum(r["margin"]>0 for r in details if r["enc"]==enc), g[enc]) for enc in sorted(g)]
    rng=random.Random(1313)
    samples=[]
    for _ in range(10000):
        draw=rng.choices(v,k=len(v))
        samples.append(sum(x for x,n in draw)/sum(n for x,n in draw))
    samples.sort()
    print("file sensitivity",label,"unweighted mean",mean(x/n for x,n in v),
          "range",min(x/n for x,n in v),max(x/n for x,n in v),
          "file-block resample 2.5/97.5%",samples[249],samples[9749])
    for enc in sorted(g):
        rr=[r for r in details if r["enc"]==enc]
        print("recording",label,enc,len(rr),sum(r["margin"]>0 for r in rr),
              sum(r["margin"]>.1 for r in rr),sum(r["nomination"]=="right" for r in rr))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path);p.add_argument("--details",type=Path,required=True)
    arg=p.parse_args()
    filtered=parse(read(arg.folder,"coda_analogue_bursts.csv"))
    raw=parse(read(arg.folder,"all_bursts_revised.csv"))
    export=read(arg.folder,"burst_response_pairs.csv")
    meta=read(arg.folder,"encounters_social_timing.csv")
    good={r["encounter_id"] for r in meta if r["time_warning"]=="used_wav_duration"}
    def rawkey(r): return r["encounter_id"], r["track"], r["burst"]
    rawby={rawkey(r):r for r in raw}
    assert len(rawby)==len(raw)
    for r in filtered:
        assert all(r[k]==rawby[rawkey(r)][k] for k in ("ici_ms","n_clicks","t_start_s","t_end_s"))
    print("raw interval matches",len(filtered))
    fg=groups(filtered); rg=groups(raw)
    print("input rows",len(filtered),len(raw),len(export),"metadata",len(meta),"duration-screen",len(good))
    pairs,ties=rebuild(filtered)
    expected={(a["idx"],b["idx"]) for a,b in pairs}
    ties_map={a["idx"]:{b["idx"] for b in bs} for a,bs in ties}
    seen=set()
    details=[]
    for r in export:
        a,b=(filtered[int(r[k])] for k in ("antecedent_index","response_index"))
        key=(a["idx"],b["idx"])
        assert key not in seen; seen.add(key)
        assert a["encounter_id"]==b["encounter_id"]==r["encounter_id"]
        for obj,side in ((a,"antecedent"),(b,"response")):
            assert obj["track"]==int(r[side+"_track"]) and obj["burst"]==int(r[side+"_burst_id"])
        assert abs(b["start"]-a["end"]-float(r["latency_s"]))<1e-8
        assert key in expected or b["idx"] in ties_map.get(a["idx"],set())
        z=assess(a,b,fg[a["encounter_id"]])
        details.append(z)
    assert expected <= seen
    print("filter reconstruction",len(pairs),"ties",len(ties),"export",len(details))
    assert len({r["ai"] for r in details})==len(details)
    metrics(details,"FILTERED ALL")
    good_rows=[r for r in details if r["enc"] in good]
    if len(good)==26 and len(good_rows)==293:
        metrics(good_rows,"FILTERED DURATION-SCREEN")
    else:
        print("Duration-screen did not reproduce 26/293; no primary exact subset inferred",len(good_rows))
    rp,rt=rebuild(raw)
    print("raw reconstruction",len(rp),"ties",len(rt))
    raw_details=[assess(a,b,rg[a["encounter_id"]]) for a,b in rp]
    metrics(raw_details,"RAW ALL")
    raw_good=[r for r in raw_details if r["enc"] in good]
    metrics(raw_good,"RAW DURATION-SCREEN")
    for status in ("early","late","right","wrong"):
        pool=[r for r in details if (r["margin"]<=0 if status=="early" else r["margin"]>0 if status=="late" else r["nomination"]==status)]
        if pool: print("example",status,min(pool,key=lambda r:r["latency"]) if status=="early" else max(pool,key=lambda r:r["latency"]))
    # The per-pair detailed output remains external; only aggregate evidence is public.
    with arg.details.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(details[0]))
        w.writeheader();w.writerows(details)

if __name__=="__main__":
    main()
