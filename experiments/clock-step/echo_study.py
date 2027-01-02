"""Reproduce pilot, sample edits and new two-path challenges. No audio written."""
import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
import numpy as np
from detector import extract, detect, read_audio
from echo import review
from study import BASE, REFS, write

WARN = {"step", "step_with_echo"}


def clips(root):
    hashes = {n:h for h,n in (s.split() for s in (BASE/'audio.sha256').read_text().splitlines())}
    def load(name):
        p = root/name
        if sha256(p.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected version of {name}")
        return read_audio(p)
    for (i,j),lag in REFS.items():
        yield i, f"A{i}/B{j}", lag, load(f"sw140a_Coda_{i}.flac"), load(f"sw140b_Coda_{j}.flac")


def paths(x, delay, ratio):
    y = np.zeros_like(x)
    y[delay*60:] = x[:-delay*60]
    return (x+ratio*y)/(1+ratio), (ratio*x+y)/(1+ratio)


def switch(first, last, cut, seconds):
    k = 60*cut
    half = 30000*seconds
    w = np.arange(2*half, dtype=np.float32)/(2*half)
    zone = slice(k-half, k+half)
    out = first.copy()
    out[zone] = (1-w)*first[zone]+w*last[zone]
    out[zone.stop:] = last[zone.stop:]
    return out


def edit(x, cut, ms):
    k = 60*cut
    if ms > 0:
        return np.concatenate([x[:k], np.zeros(ms*60, dtype=x.dtype), x[k:]])
    return np.concatenate([x[:k], x[k-ms*60:]])


def cases(i, lag, a, b):
    lo, hi = max(0, -lag), min(len(b)//60, len(a)//60-lag)
    mid = (lo+hi)//2
    # kind, reference B time, echo delay, amplitude ratio, net path effect, B splice, A, B
    yield "original", mid, 0, 0, 0, 0, a, b
    for d in (40,120):
        for r in (.1,.3):
            u,v = paths(b,d,r)
            yield "pilot_steady", mid,d,r,0,0,a,u
            yield "pilot_steady", mid,d,r,0,0,a,v
            for sign in (1,-1):
                z = switch(u,v,mid,2) if sign==1 else switch(v,u,mid,2)
                yield "pilot_switch", mid,d,r,sign*d,0,a,z
    for pct in (30,50,70):
        cut = lo+(hi-lo)*pct//100
        for dur in (75,450):
            for size in (dur,-dur):
                yield "plain_step",cut,0,0,0,size,a,edit(b,cut,size)
            z = b.copy()
            z[cut*60:(cut+dur)*60] = 0
            yield "mute",cut,0,0,0,0,a,z
    noise = np.random.default_rng(5577+i).standard_normal(len(b), dtype=np.float32)
    noise *= .3*np.sqrt(np.mean(b*b))
    for d in (55,155):
        x,y = paths(a,d,.2)
        for sign in (1,-1):
            z = switch(x,y,mid+lag,2) if sign==1 else switch(y,x,mid+lag,2)
            yield "switch_A",mid,d,.2,-sign*d,0,z,b
        for r in (.15,.4):
            u,v = paths(b,d,r)
            for pct,sec in ((35,1),(65,4)):
                cut = lo+(hi-lo)*pct//100
                for sign in (1,-1):
                    z = switch(u,v,cut,sec) if sign==1 else switch(v,u,cut,sec)
                    yield "switch_B",cut,d,r,sign*d,0,a,z
                    yield "noise",cut,d,r,sign*d,0,a,z+noise
                    yield "combined",cut,d,r,sign*d,sign*250,a,edit(z,cut,sign*250)
                    yield "equal_step",cut,d,r,0,sign*d,a,edit(u,cut,sign*d)


def score(pair, kind, t, delay, ratio, net, size, base, result):
    row = dict(pair=pair, kind=kind, cut_a_ms=t, delay_ms=delay, ratio=ratio,
               net_path_ms=net, edit_ms=size, baseline=base['status'],
               apparent_ms=base.get('lag_change_b_ms'), status=result['status'],
               reason=result['reason'], step_ms=result.get('step_ms'),
               time_a_ms=result.get('time_a_ms'), echo_check=result['echo_check'],
               echo_effect_ms=result.get('echo_effect_ms'), residual_ms=result.get('residual_ms'))
    confirmed = False
    for side in ('a','b'):
        ch = result.get('echo_'+side, {})
        confirmed |= ch.get("state") in ("stable","switch")
        row[side+'_state'] = ch.get("state")
        if "track_samples" in ch:
            row[side+'_track_before'],row[side+'_track_after'] = ch["track_samples"]
        row[side+'_delay_samples'] = ch.get("candidate_samples")
        for field in ('test_corr','dominance'):
            for idx, label in enumerate(('before','after')):
                row[f"{side}_{field}_{label}"] = round(ch[field][idx],6) if field in ch else None
    row['discard_any_echo'] = int(base['status']=='step' and not confirmed)
    if size:
        for name, fit in [('old',base),('new',result)]:
            hit = fit["status"] in WARN and abs(fit["step_ms"]-size)<=12
            row[name+'_size'] = int(hit)
            row[name+'_point'] = int(hit and fit["time_a_ms"] is not None and abs(fit["time_a_ms"]-t)<=5000)
    return row


def evaluate(root, version="track"):
    for i,pair,lag,a,b in clips(root):
        ap,na = extract(a)
        for kind,cut,d,r,net,size,x,y in cases(i,lag,a,b):
            peaks,nx = (ap,na) if x is a else extract(x)
            other,ny = extract(y)
            base = detect(peaks,other,nx,ny)
            result = review(x,y,base,version)
            yield score(pair,kind,cut+lag,d,r,net,size,base,result)


def report(rows):
    for kind in sorted(set(r['kind'] for r in rows)):
        for pair in sorted(set(r['pair'] for r in rows)):
            sub = [r for r in rows if r['kind']==kind and r['pair']==pair]
            if not sub:
                continue
            flags = [r for r in sub if r['baseline']=='step']
            print(kind,pair,len(sub),"prior",len(flags),"new",dict(Counter(r['status'] for r in sub)),
                  "explained flags",sum(r['status']=='echo_switch' for r in flags),
                  "naive warnings",sum(r['discard_any_echo'] for r in sub))
            if sub[0]['edit_ms']:
                print("   size before/after, point before/after, prior size retained",
                      *(sum(r[key] for r in sub) for key in ('old_size','new_size','old_point','new_point')),
                      sum(r['old_size'] and r['new_size'] for r in sub))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('audio', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--version', choices=('fit','edges','track'),default='track')
    args = parser.parse_args()
    rows = list(evaluate(args.audio,args.version))
    write(rows,args.output)
    report(rows)
