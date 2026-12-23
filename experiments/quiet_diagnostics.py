"""Supplementary checks after the frozen comparison. See quiet-audit-plan.md."""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import signal, ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quiet_compare import build, copies, evidence, match, sheets, trains
from quiet_detect import FILTER, FS, audio, files


def local_snr(y, times):
    # Reconstruct A's rolling background for both detectors, in the same blocks.
    ticks = np.rint(times*FS).astype(int)
    out = np.zeros(len(ticks))
    for start in range(0, len(y), 6*FS):
        pick = (ticks>=start)&(ticks<start+6*FS)
        if not pick.any():
            continue
        lo = max(0, start-FS//10)
        z = signal.sosfiltfilt(FILTER, y[lo:start+6*FS+FS//10])
        rms = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(z*z, 32)))
        n = len(rms)//9600
        bg = np.median(rms[:n*9600].reshape(n,9600), axis=1)
        bg = np.maximum(1, ndimage.median_filter(bg, size=5, mode="nearest"))
        k = ticks[pick]-lo
        out[pick] = 20*np.log10(rms[k]/bg[np.minimum(k//9600,n-1)])
    return out


def delayed(y, times):
    """Flag trains with repeated, louder precursors at a nearly fixed offset."""
    offsets = []
    for k in np.rint(times*FS).astype(int):
        left = max(0, k-4800)
        z = signal.sosfiltfilt(FILTER, y[left:k+1200])
        rms = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(z*z, 32)))
        peaks = signal.find_peaks(rms, height=2*rms[k-left], distance=192)[0]
        offsets.extend(d for d in k-left-peaks if 192<d<2400)
    lags = np.sort(offsets)
    n = max(3, int(np.ceil(.6*len(times))))
    return bool(np.any(lags[n-1:]-lags[:1-n]<=144))


def resolve(a, b, root):
    for path in files(root, ".WAV"):
        rows = a.get(path.stem, []) + b.get(path.stem, [])
        if not rows:
            continue
        y = audio(path)
        snr = local_snr(y, np.concatenate([r["t"] for r in rows]))
        i = 0
        for r in rows:
            v = np.median(snr[i:i+len(r["t"])])
            assert np.isnan(r["snr"]) or abs(v-r["snr"])<1e-5
            r["snr"] = v
            r["delayed"] = delayed(y, r["t"])
            i += len(r["t"])


def agreement(t, s):
    return (abs(t[:,None]-s).min(axis=1)<=.001).sum()>=.75*max(len(t),len(s))


def flags(r, rows, other):
    t = r["t"]
    def overlap(s):
        return s["t"][0]<t[-1] and s["t"][-1]>t[0]
    def extension(s):
        gap = max(s["t"][0]-t[-1], t[0]-s["t"][-1])
        return (0<gap<=.45 and abs(r["ipi"]-s["ipi"])<=.15 and abs(r["db"]-s["db"])<=9)
    rivals = [s for s in rows if s is not r and overlap(s)]
    strict = all(abs(t[:,None]-s["t"]).min()>.010 and not copies(t,s["t"],.012)
                 and abs(r["ipi"]-s["ipi"])>.15 for s in rivals)
    partner = max(rivals, key=lambda s:s["db"], default=None)
    ok = False
    for alt in other:
        if not agreement(t, alt["t"]):
            continue
        peers = [s for s in other if s is not alt and s["t"][0]<alt["t"][-1]
                 and s["t"][-1]>alt["t"][0]]
        if partner is None:
            ok = not peers
        else:
            ok = any(s["db"]-alt["db"]>=6 and agreement(partner["t"], s["t"]) for s in peers)
        if ok:
            break
    ici = np.diff(t)
    return dict(strict=strict, stable=ok, delayed=r["delayed"], regular=np.std(ici)/np.mean(ici)<=.08,
                adjacent=any(extension(s) for s in rows if s is not r))


def audit(name, a, b, xls):
    print(name)
    df = build(a,b,xls)
    tags = pd.DataFrame([flags(r,a[k],b.get(k,[])) for k in xls for r in a.get(k,[])])
    df = pd.concat([df,tags],axis=1)
    q, c = df.delta>=6, df.solo
    p = match(df,q,c)
    print("delayed",p.test_delayed.sum(),p.base_delayed.sum())
    print("no delays original pairs",evidence(p[~p.test_delayed&~p.base_delayed],detail=True))
    # Connected time spans put all members of multi-train overlaps in one episode.
    ordered = df.sort_values(["rec","start"])
    ends = ordered.groupby("rec").end.cummax()
    onset = (ordered.rec!=ordered.rec.shift())|(ordered.start>=ends.shift())
    episodes = pd.Series(onset.cumsum().values, index=pd.MultiIndex.from_frame(ordered[["rec","start"]]))
    p["episode"] = episodes.loc[list(zip(p.test_rec,p.test_start))].to_numpy()
    p["delta"] = p.test_missing-p.base_missing
    for key in ["test_partner","episode"]:
        grouped = p.groupby(["test_rec",key]).delta.mean()
        print(key, len(grouped), "file mean", grouped.groupby(level=0).mean().mean())
    print("partial/full", p.test_partial.sum(),p.base_partial.sum(),p.test_full.sum(),p.base_full.sum())
    print("snr",p.test_snr.median(),p.base_snr.median(),
          "abs p95",(p.test_snr-p.base_snr).abs().quantile(.95))
    print(p.groupby(["test_agree","base_agree"]).agg(n=("test_n","size"),
          over=("test_missing","sum"),solo=("base_missing","sum")).to_string())
    print("same support", evidence(p[p.test_agree==p.base_agree]))
    print("same SNR", evidence(match(df,q,c,snr=2),detail=True))
    clean = ~df.regular&~df.adjacent
    for desc, left, right in [
            ("near",q,c&(df.neighbour>=6)),
            ("all rivals clean",q&df.strict,c),
            ("irregular and detached",q&clean,c&clean),
            ("irregular detached no delays",q&clean&~df.delayed,c&clean&~df.delayed),
            ("sole loud rival",q&(df.rivals==1),c),
            ("strict agreement",q&df.stable,c&df.stable)]:
        m = match(df,left,right)
        print(desc, evidence(m,detail=True))
    show = m[m.test_missing!=m.base_missing]
    print(show[["test_rec","test_start","test_db","test_n","test_hit","test_partner",
                "test_delta","base_start","base_db","base_n","base_hit"]].round(4).to_string(index=False))
    # One target per strongest rival, preferring longest shared span.
    uq = df[q].sort_values(["span","start"],ascending=[False,True]).drop_duplicates(["rec","partner"])
    hi = df.set_index(["rec","start"]).loc[list(zip(uq.rec,uq.partner))].reset_index()
    print("quiet vs strongest, one per rival")
    print(pd.crosstab(uq.missing.to_numpy(), hi.missing.to_numpy()).to_string())
    print("unmatched populations by level, True means at or below median")
    print(df.groupby(["below","kind"]).missing.agg(["size","mean"]).round(3).to_string())
    print("original examples")
    use = (((df.rec=="CETI22-027")&(abs(df.start-107.592)<.1))|
           ((df.rec=="CETI23-223")&((abs(df.start-27.854)<.1)|(abs(df.start-35.264)<.1))))
    print(df[use][["rec","start","n","db","hit","delta","kind","stable"]].round(4).to_string(index=False))


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ("root","a","b"):
        cli.add_argument(field,type=Path)
    opt = cli.parse_args()
    a,b = trains(opt.a),trains(opt.b)
    resolve(a,b,opt.root)
    xls = sheets(opt.root)
    audit("A",a,b,xls)
    audit("B",b,a,xls)
